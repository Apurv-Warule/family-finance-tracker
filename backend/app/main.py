"""FinNest API: authenticated workspace and family membership service."""
from __future__ import annotations
import hashlib
import secrets
from datetime import datetime, timedelta, timezone
from typing import Any
from uuid import UUID
import jwt
import psycopg
from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, EmailStr, Field
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb
from jwt import PyJWKClient
from app.settings import settings

app = FastAPI(title="FinNest API", version="0.2.0", description="Authenticated personal and family finance workspace API.")
app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origins, allow_credentials=True,
                   allow_methods=["GET","POST","PUT","PATCH","DELETE","OPTIONS"],
                   allow_headers=["Authorization","Content-Type","If-Match"])
bearer = HTTPBearer(auto_error=False)
_jwks = PyJWKClient(settings.neon_auth_jwks_url) if settings.neon_auth_jwks_url else None

def db():
    if not settings.database_url:
        raise HTTPException(status_code=503, detail="Database is not configured")
    return psycopg.connect(settings.database_url, row_factory=dict_row)

def current_user(credentials: HTTPAuthorizationCredentials | None = Depends(bearer)) -> dict[str, Any]:
    if not credentials or credentials.scheme.lower() != "bearer" or not _jwks:
        raise HTTPException(status_code=401, detail="Sign in required")
    try:
        key = _jwks.get_signing_key_from_jwt(credentials.credentials)
        claims = jwt.decode(credentials.credentials, key.key, algorithms=["EdDSA"],
                            issuer=__import__("urllib.parse", fromlist=["urlparse"]).urlparse(settings.neon_auth_base_url).scheme + "://" + __import__("urllib.parse", fromlist=["urlparse"]).urlparse(settings.neon_auth_base_url).netloc, options={"verify_aud": False})
        if not claims.get("sub"):
            raise ValueError("Missing subject")
        return {"id": str(claims["sub"]), "email": str(claims.get("email") or "").lower(),
                "email_verified": claims.get("email_verified", claims.get("emailVerified")) is True}
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid or expired session") from None

def require_member(conn, workspace_id: UUID, user_id: str):
    row = conn.execute("""SELECT w.id,w.name,w.kind,w.owner_user_id,w.currency,m.role
        FROM finnest_workspaces w JOIN finnest_memberships m ON m.workspace_id=w.id
        WHERE w.id=%s AND m.user_id=%s""", (workspace_id,user_id)).fetchone()
    if not row: raise HTTPException(status_code=404, detail="Workspace not found")
    return row

def require_owner(conn, workspace_id: UUID, user_id: str):
    row = require_member(conn,workspace_id,user_id)
    if row["role"] != "owner": raise HTTPException(status_code=403, detail="Only the workspace owner can manage members")
    return row

class WorkspaceCreate(BaseModel):
    name: str = Field(min_length=1,max_length=100)
    kind: str = Field(pattern="^(Personal|Family)$")
    currency: str = Field(default="INR",pattern="^[A-Z]{3}$")
    allow_duplicate_personal: bool = False
class WorkspaceState(BaseModel):
    expected_version: int = Field(ge=0)
    payload: dict[str,Any]
class InviteCreate(BaseModel):
    email: EmailStr
    expires_in_hours: int = Field(default=72,ge=1,le=720)
class InviteAccept(BaseModel):
    token: str = Field(min_length=24,max_length=256)

@app.get("/health")
def health_check():
    return {"status":"ok","service":"finnest-api"}


@app.get("/api/v1/meta")
def api_metadata():
    """Return public API metadata for diagnostics and client compatibility."""
    return {"version": app.version, "service": "finnest-api"}

@app.get("/ready")
def readiness_check():
    try:
        with db() as conn:
            conn.execute("SELECT 1")
        return {"status":"ready","database":"ok"}
    except Exception:
        raise HTTPException(status_code=503,detail="Database unavailable") from None

@app.get("/api/v1/me")
def me(user=Depends(current_user)):
    return {"id":user["id"],"email":user["email"],"email_verified":user["email_verified"]}

@app.get("/api/v1/workspaces")
def list_workspaces(user=Depends(current_user)):
    with db() as conn:
        rows=conn.execute("""SELECT w.id,w.name,w.kind,w.currency,w.owner_user_id,m.role,
            COALESCE(s.version,0) AS version,COALESCE(s.payload,'{}'::jsonb) AS payload
            FROM finnest_workspaces w JOIN finnest_memberships m ON m.workspace_id=w.id
            LEFT JOIN finnest_workspace_state s ON s.workspace_id=w.id
            WHERE m.user_id=%s ORDER BY w.created_at""",(user["id"],)).fetchall()
    return {"workspaces":rows}

@app.post("/api/v1/workspaces",status_code=201)
def create_workspace(body:WorkspaceCreate,user=Depends(current_user)):
    name=body.name.strip()
    if not name: raise HTTPException(status_code=422,detail="Workspace name is required")
    with db() as conn:
        if body.kind=="Personal" and not body.allow_duplicate_personal:
            existing=conn.execute("""SELECT w.id,w.name,w.kind,w.currency,m.role
                FROM finnest_workspaces w JOIN finnest_memberships m ON m.workspace_id=w.id
                WHERE w.owner_user_id=%s AND w.kind='Personal' AND m.user_id=%s LIMIT 1""",
                (user["id"],user["id"])).fetchone()
            if existing: return existing
        with conn.transaction():
            row=conn.execute("""INSERT INTO finnest_workspaces(name,kind,owner_user_id,currency)
                VALUES(%s,%s,%s,%s) RETURNING id,name,kind,currency,owner_user_id""",
                (name,body.kind,user["id"],body.currency)).fetchone()
            conn.execute("INSERT INTO finnest_memberships(workspace_id,user_id,role) VALUES(%s,%s,'owner')",(row["id"],user["id"]))
            conn.execute("INSERT INTO finnest_workspace_state(workspace_id,payload,updated_by) VALUES(%s,%s,%s)",
                         (row["id"],Jsonb({}),user["id"]))
    return {**row,"role":"owner","version":1,"payload":{}}

@app.get("/api/v1/workspaces/{workspace_id}/state")
def get_workspace_state(workspace_id:UUID,user=Depends(current_user)):
    with db() as conn:
        require_member(conn,workspace_id,user["id"])
        row=conn.execute("SELECT version,payload,updated_at FROM finnest_workspace_state WHERE workspace_id=%s",(workspace_id,)).fetchone()
    return row or {"version":0,"payload":{},"updated_at":None}

@app.put("/api/v1/workspaces/{workspace_id}/state")
def put_workspace_state(workspace_id:UUID,body:WorkspaceState,user=Depends(current_user)):
    with db() as conn:
        with conn.transaction():
            require_member(conn,workspace_id,user["id"])
            if body.expected_version==0:
                row=conn.execute("""INSERT INTO finnest_workspace_state(workspace_id,version,payload,updated_by)
                    VALUES(%s,1,%s,%s) ON CONFLICT(workspace_id) DO NOTHING RETURNING version""",
                    (workspace_id,Jsonb(body.payload),user["id"])).fetchone()
                if row: return {"version":row["version"]}
            row=conn.execute("""UPDATE finnest_workspace_state SET version=version+1,payload=%s,
                updated_by=%s,updated_at=now() WHERE workspace_id=%s AND version=%s RETURNING version""",
                (Jsonb(body.payload),user["id"],workspace_id,body.expected_version)).fetchone()
            if not row: raise HTTPException(status_code=409,detail="Workspace changed elsewhere. Refresh before saving.")
    return {"version":row["version"]}

@app.get("/api/v1/workspaces/{workspace_id}/members")
def list_members(workspace_id:UUID,user=Depends(current_user)):
    with db() as conn:
        require_owner(conn,workspace_id,user["id"])
        members=conn.execute("SELECT user_id,role,created_at FROM finnest_memberships WHERE workspace_id=%s ORDER BY created_at",(workspace_id,)).fetchall()
        invites=conn.execute("""SELECT id,email,expires_at,created_at FROM finnest_invitations
            WHERE workspace_id=%s AND accepted_at IS NULL AND revoked_at IS NULL AND expires_at>now()
            ORDER BY created_at DESC""",(workspace_id,)).fetchall()
    return {"members":members,"invitations":invites}

@app.post("/api/v1/workspaces/{workspace_id}/invitations",status_code=201)
def create_invitation(workspace_id:UUID,body:InviteCreate,user=Depends(current_user)):
    token=secrets.token_urlsafe(32); token_hash=hashlib.sha256(token.encode()).hexdigest()
    with db() as conn:
        workspace=require_owner(conn,workspace_id,user["id"])
        if workspace["kind"]!="Family": raise HTTPException(status_code=400,detail="Only family workspaces can invite members")
        with conn.transaction():
            conn.execute("""INSERT INTO finnest_invitations(workspace_id,email,token_hash,invited_by,expires_at)
                VALUES(%s,%s,%s,%s,%s)""",(workspace_id,str(body.email).lower(),token_hash,user["id"],
                datetime.now(timezone.utc)+timedelta(hours=body.expires_in_hours)))
    return {"token":token,"expires_in_hours":body.expires_in_hours,"workspace":workspace["name"]}

@app.post("/api/v1/invitations/accept")
def accept_invitation(body:InviteAccept,user=Depends(current_user)):
    if not user["email_verified"]: raise HTTPException(status_code=403,detail="Verify your email before accepting a family invitation")
    token_hash=hashlib.sha256(body.token.encode()).hexdigest()
    with db() as conn:
        with conn.transaction():
            invitation=conn.execute("""SELECT i.id,i.workspace_id,i.email,i.expires_at,w.kind FROM finnest_invitations i
                JOIN finnest_workspaces w ON w.id=i.workspace_id WHERE i.token_hash=%s AND i.accepted_at IS NULL
                AND i.revoked_at IS NULL AND i.expires_at>now() FOR UPDATE""",(token_hash,)).fetchone()
            if not invitation or invitation["email"].lower()!=user["email"]:
                raise HTTPException(status_code=404,detail="Invitation is invalid, expired, or addressed to another account")
            if invitation["kind"]!="Family": raise HTTPException(status_code=400,detail="Only family workspaces support membership")
            conn.execute("""INSERT INTO finnest_memberships(workspace_id,user_id,role) VALUES(%s,%s,'member')
                ON CONFLICT(workspace_id,user_id) DO NOTHING""",(invitation["workspace_id"],user["id"]))
            conn.execute("UPDATE finnest_invitations SET accepted_at=now() WHERE id=%s",(invitation["id"],))
    return {"accepted":True,"workspace_id":str(invitation["workspace_id"])}

@app.delete("/api/v1/workspaces/{workspace_id}/invitations/{invitation_id}")
def revoke_invitation(workspace_id:UUID,invitation_id:UUID,user=Depends(current_user)):
    with db() as conn:
        with conn.transaction():
            require_owner(conn,workspace_id,user["id"])
            result=conn.execute("""UPDATE finnest_invitations SET revoked_at=now() WHERE id=%s AND workspace_id=%s
                AND accepted_at IS NULL AND revoked_at IS NULL""",(invitation_id,workspace_id))
            if result.rowcount==0: raise HTTPException(status_code=404,detail="Invitation not found")
    return {"revoked":True}

@app.delete("/api/v1/workspaces/{workspace_id}/members/{member_id}")
def remove_member(workspace_id:UUID,member_id:str,user=Depends(current_user)):
    with db() as conn:
        with conn.transaction():
            require_owner(conn,workspace_id,user["id"])
            if member_id==user["id"]: raise HTTPException(status_code=400,detail="The owner cannot remove themselves")
            result=conn.execute("DELETE FROM finnest_memberships WHERE workspace_id=%s AND user_id=%s AND role='member'",(workspace_id,member_id))
            if result.rowcount==0: raise HTTPException(status_code=404,detail="Member not found")
    return {"removed":True}
