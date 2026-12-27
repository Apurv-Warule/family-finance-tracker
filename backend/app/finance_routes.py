"""Normalized finance APIs and portable workspace backup/restore."""
from __future__ import annotations
from datetime import date
import json
import json
from decimal import Decimal
from typing import Any, Callable
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from psycopg.types.json import Jsonb

class TransactionIn(BaseModel):
    transaction_type: str = Field(pattern="^(expense|income|transfer|loan_given|loan_received|loan_repayment|savings|investment)$")
    amount: Decimal = Field(gt=0, max_digits=18, decimal_places=2)
    currency: str = Field(default="INR", pattern="^[A-Z]{3}$")
    description: str = Field(min_length=1, max_length=240)
    category: str | None = Field(default=None, max_length=80)
    occurred_on: date
    paid_by: str | None = None
    member_for: str | None = None
    payment_method: str | None = None
    notes: str | None = Field(default=None, max_length=2000)

class BudgetIn(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    category: str | None = None
    member_id: str | None = None
    amount: Decimal = Field(gt=0, max_digits=18, decimal_places=2)
    currency: str = Field(default="INR", pattern="^[A-Z]{3}$")
    period: str = Field(default="monthly", pattern="^(weekly|monthly|yearly)$")
    starts_on: date
    ends_on: date | None = None

class BillIn(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    amount: Decimal = Field(gt=0, max_digits=18, decimal_places=2)
    currency: str = Field(default="INR", pattern="^[A-Z]{3}$")
    due_on: date
    frequency: str = Field(default="once", pattern="^(once|weekly|monthly|yearly)$")
    category: str | None = None
    reminder_days: int = Field(default=3, ge=0, le=60)

class RestoreIn(BaseModel):
    backup_id: UUID | None = None
    snapshot: dict[str, Any] | None = None
    confirm: bool = False

def build_finance_router(db: Callable, current_user: Callable, require_member: Callable, require_owner: Callable) -> APIRouter:
    router = APIRouter(prefix="/api/v1/workspaces/{workspace_id}", tags=["finance"])

    def member(conn, wid, user):
        require_member(conn, wid, user["id"])

    @router.get("/transactions")
    def list_transactions(workspace_id: UUID, user=Depends(current_user), limit: int=Query(100, ge=1, le=500), offset: int=Query(0, ge=0), transaction_type: str | None=None, from_date: date | None=None, to_date: date | None=None):
        with db() as conn:
            member(conn, workspace_id, user)
            rows=conn.execute("""SELECT * FROM finnest_transactions WHERE workspace_id=%s AND deleted_at IS NULL
                AND (%s IS NULL OR transaction_type=%s) AND (%s IS NULL OR occurred_on >= %s)
                AND (%s IS NULL OR occurred_on <= %s) ORDER BY occurred_on DESC,created_at DESC LIMIT %s OFFSET %s""",
                (workspace_id,transaction_type,transaction_type,from_date,from_date,to_date,to_date,limit,offset)).fetchall()
        return {"items":rows,"limit":limit,"offset":offset}

    @router.post("/transactions", status_code=201)
    def create_transaction(workspace_id: UUID, body: TransactionIn, user=Depends(current_user)):
        with db() as conn:
            member(conn,workspace_id,user)
            row=conn.execute("""INSERT INTO finnest_transactions(workspace_id,created_by,transaction_type,amount,currency,description,category,occurred_on,paid_by,member_for,payment_method,notes)
                VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s) RETURNING *""",
                (workspace_id,user["id"],body.transaction_type,body.amount,body.currency,body.description.strip(),body.category,body.occurred_on,body.paid_by,body.member_for,body.payment_method,body.notes)).fetchone()
        return row

    @router.patch("/transactions/{transaction_id}")
    def update_transaction(workspace_id: UUID, transaction_id: UUID, body: TransactionIn, user=Depends(current_user)):
        with db() as conn:
            member(conn,workspace_id,user)
            row=conn.execute("""UPDATE finnest_transactions SET transaction_type=%s,amount=%s,currency=%s,description=%s,category=%s,occurred_on=%s,paid_by=%s,member_for=%s,payment_method=%s,notes=%s,updated_at=now()
                WHERE id=%s AND workspace_id=%s AND deleted_at IS NULL RETURNING *""",
                (body.transaction_type,body.amount,body.currency,body.description.strip(),body.category,body.occurred_on,body.paid_by,body.member_for,body.payment_method,body.notes,transaction_id,workspace_id)).fetchone()
            if not row: raise HTTPException(404,"Transaction not found")
        return row

    @router.delete("/transactions/{transaction_id}", status_code=204)
    def delete_transaction(workspace_id: UUID, transaction_id: UUID, user=Depends(current_user)):
        with db() as conn:
            member(conn,workspace_id,user)
            row=conn.execute("UPDATE finnest_transactions SET deleted_at=now(),updated_at=now() WHERE id=%s AND workspace_id=%s AND deleted_at IS NULL RETURNING id",(transaction_id,workspace_id)).fetchone()
            if not row: raise HTTPException(404,"Transaction not found")
        return None

    @router.get("/budgets")
    def list_budgets(workspace_id: UUID, user=Depends(current_user)):
        with db() as conn:
            member(conn,workspace_id,user)
            rows=conn.execute("SELECT * FROM finnest_budgets WHERE workspace_id=%s ORDER BY starts_on DESC",(workspace_id,)).fetchall()
        return {"items":rows}

    @router.post("/budgets", status_code=201)
    def create_budget(workspace_id: UUID, body: BudgetIn, user=Depends(current_user)):
        with db() as conn:
            member(conn,workspace_id,user)
            row=conn.execute("""INSERT INTO finnest_budgets(workspace_id,name,category,member_id,amount,currency,period,starts_on,ends_on,created_by)
                VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s) RETURNING *""",
                (workspace_id,body.name,body.category,body.member_id,body.amount,body.currency,body.period,body.starts_on,body.ends_on,user["id"])).fetchone()
        return row

    @router.get("/bills")
    def list_bills(workspace_id: UUID, user=Depends(current_user), upcoming_only: bool=False):
        with db() as conn:
            member(conn,workspace_id,user)
            rows=conn.execute("SELECT * FROM finnest_bills WHERE workspace_id=%s AND (%s=false OR (paid=false AND due_on>=CURRENT_DATE)) ORDER BY due_on",(workspace_id,upcoming_only)).fetchall()
        return {"items":rows}

    @router.post("/bills", status_code=201)
    def create_bill(workspace_id: UUID, body: BillIn, user=Depends(current_user)):
        with db() as conn:
            member(conn,workspace_id,user)
            row=conn.execute("""INSERT INTO finnest_bills(workspace_id,name,amount,currency,due_on,frequency,category,reminder_days,created_by)
                VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s) RETURNING *""",
                (workspace_id,body.name,body.amount,body.currency,body.due_on,body.frequency,body.category,body.reminder_days,user["id"])).fetchone()
        return row

    @router.post("/bills/{bill_id}/mark-paid")
    def mark_bill_paid(workspace_id: UUID, bill_id: UUID, user=Depends(current_user)):
        with db() as conn:
            member(conn,workspace_id,user)
            with conn.transaction():
                row=conn.execute("UPDATE finnest_bills SET paid=true,updated_at=now() WHERE id=%s AND workspace_id=%s AND paid=false RETURNING id",(bill_id,workspace_id)).fetchone()
                if not row: raise HTTPException(404,"Unpaid bill not found")
        return {"paid":True,"bill_id":str(bill_id)}

    @router.post("/backups", status_code=201)
    def create_backup(workspace_id: UUID, label: str | None=None, user=Depends(current_user)):
        with db() as conn:
            require_owner(conn,workspace_id,user["id"])
            workspace=conn.execute("SELECT id,name,kind,currency FROM finnest_workspaces WHERE id=%s",(workspace_id,)).fetchone()
            transactions=conn.execute("SELECT * FROM finnest_transactions WHERE workspace_id=%s AND deleted_at IS NULL",(workspace_id,)).fetchall()
            budgets=conn.execute("SELECT * FROM finnest_budgets WHERE workspace_id=%s",(workspace_id,)).fetchall()
            bills=conn.execute("SELECT * FROM finnest_bills WHERE workspace_id=%s",(workspace_id,)).fetchall()
            state=conn.execute("SELECT version,payload FROM finnest_workspace_state WHERE workspace_id=%s",(workspace_id,)).fetchone()
            snapshot={"format_version":1,"workspace":workspace,"transactions":transactions,"budgets":budgets,"bills":bills,"state":state}
            snapshot=json.loads(json.dumps(snapshot, default=str))
            saved=conn.execute("INSERT INTO finnest_backups(workspace_id,created_by,snapshot,label) VALUES(%s,%s,%s,%s) RETURNING id,created_at,label,format_version",(workspace_id,user["id"],Jsonb(snapshot),label)).fetchone()
        return {"backup":saved,"contents":{"transactions":len(transactions),"budgets":len(budgets),"bills":len(bills)}}

    @router.get("/backups")
    def list_backups(workspace_id: UUID, user=Depends(current_user)):
        with db() as conn:
            require_owner(conn,workspace_id,user["id"])
            rows=conn.execute("SELECT id,label,format_version,created_at FROM finnest_backups WHERE workspace_id=%s ORDER BY created_at DESC",(workspace_id,)).fetchall()
        return {"items":rows}

    @router.get("/backups/{backup_id}/download")
    def download_backup(workspace_id: UUID, backup_id: UUID, user=Depends(current_user)):
        with db() as conn:
            require_owner(conn,workspace_id,user["id"])
            row=conn.execute("SELECT snapshot FROM finnest_backups WHERE id=%s AND workspace_id=%s",(backup_id,workspace_id)).fetchone()
            if not row: raise HTTPException(404,"Backup not found")
        return {"format":"finnest-workspace-backup","format_version":1,"snapshot":row["snapshot"]}

    @router.get("/backups/{backup_id}/download")
    def download_backup(workspace_id: UUID, backup_id: UUID, user=Depends(current_user)):
        with db() as conn:
            require_owner(conn,workspace_id,user["id"])
            row=conn.execute("SELECT snapshot FROM finnest_backups WHERE id=%s AND workspace_id=%s",(backup_id,workspace_id)).fetchone()
            if not row: raise HTTPException(404,"Backup not found")
        return {"format":"finnest-workspace-backup","format_version":1,"snapshot":row["snapshot"]}

    @router.get("/backups/{backup_id}/preview")
    def preview_backup(workspace_id: UUID, backup_id: UUID, user=Depends(current_user)):
        with db() as conn:
            require_owner(conn,workspace_id,user["id"])
            row=conn.execute("SELECT id,label,format_version,created_at,snapshot FROM finnest_backups WHERE id=%s AND workspace_id=%s",(backup_id,workspace_id)).fetchone()
            if not row: raise HTTPException(404,"Backup not found")
        snap=row["snapshot"]
        return {"backup":{"id":row["id"],"label":row["label"],"created_at":row["created_at"],"format_version":row["format_version"]},
                "counts":{k:len(snap.get(k,[])) for k in ("transactions","budgets","bills")},"workspace":snap.get("workspace")}

    @router.post("/backups/restore")
    def restore_backup(workspace_id: UUID, body: RestoreIn, user=Depends(current_user)):
        if not body.confirm: raise HTTPException(400,"Explicit confirm=true is required to restore")
        with db() as conn:
            require_owner(conn,workspace_id,user["id"])
            if body.backup_id:
                record=conn.execute("SELECT snapshot FROM finnest_backups WHERE id=%s AND workspace_id=%s",(body.backup_id,workspace_id)).fetchone()
                if not record: raise HTTPException(404,"Backup not found")
                snap=record["snapshot"]
            elif body.snapshot:
                snap=body.snapshot
            else: raise HTTPException(422,"Provide backup_id or snapshot")
            if not isinstance(snap,dict) or snap.get("format_version",1) not in (1,):
                raise HTTPException(422,"Unsupported backup format")
            if str(snap.get("workspace",{}).get("id",workspace_id)) != str(workspace_id):
                raise HTTPException(400,"Backup belongs to a different workspace")
            with conn.transaction():
                # Replace only financial domain records; preserve workspace identity and memberships.
                conn.execute("DELETE FROM finnest_transactions WHERE workspace_id=%s",(workspace_id,))
                conn.execute("DELETE FROM finnest_budgets WHERE workspace_id=%s",(workspace_id,))
                conn.execute("DELETE FROM finnest_bills WHERE workspace_id=%s",(workspace_id,))
                for item in snap.get("transactions",[]):
                    conn.execute("""INSERT INTO finnest_transactions(id,workspace_id,created_by,transaction_type,amount,currency,description,category,occurred_on,paid_by,member_for,payment_method,notes,created_at,updated_at)
                        VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,COALESCE(%s,now()),COALESCE(%s,now()))""",
                        (item["id"],workspace_id,item.get("created_by",user["id"]),item["transaction_type"],item["amount"],item["currency"],item["description"],item.get("category"),item["occurred_on"],item.get("paid_by"),item.get("member_for"),item.get("payment_method"),item.get("notes"),item.get("created_at"),item.get("updated_at")))
                for item in snap.get("budgets",[]):
                    conn.execute("""INSERT INTO finnest_budgets(id,workspace_id,name,category,member_id,amount,currency,period,starts_on,ends_on,created_by)
                        VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                        (item["id"],workspace_id,item["name"],item.get("category"),item.get("member_id"),item["amount"],item["currency"],item["period"],item["starts_on"],item.get("ends_on"),item.get("created_by",user["id"])))
                for item in snap.get("bills",[]):
                    conn.execute("""INSERT INTO finnest_bills(id,workspace_id,name,amount,currency,due_on,frequency,category,paid,reminder_days,created_by)
                        VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                        (item["id"],workspace_id,item["name"],item["amount"],item["currency"],item["due_on"],item["frequency"],item.get("category"),item.get("paid",False),item.get("reminder_days",3),item.get("created_by",user["id"])))
                if snap.get("state"):
                    conn.execute("UPDATE finnest_workspace_state SET payload=%s,version=version+1,updated_by=%s,updated_at=now() WHERE workspace_id=%s",
                        (Jsonb(snap["state"]["payload"]),user["id"],workspace_id))
        return {"restored":True,"counts":{k:len(snap.get(k,[])) for k in ("transactions","budgets","bills")}}

    return router
