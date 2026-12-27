# Architecture

## Deployed components

1. React/TypeScript/Vite frontend on Render Static Sites.
2. Neon Managed Better Auth for email/password registration, verification OTP, password-reset OTP and sessions.
3. FastAPI service on Render.
4. Neon PostgreSQL for workspaces, memberships, invitations and shared workspace state.
5. Browser localStorage partitioned by authenticated user ID as a local cache.

## Identity and sessions

The frontend uses the Neon Auth React SDK. Managed Better Auth handles password storage, verification and session lifecycle. The frontend calls the Auth SDK for sign-up, sign-in, verification, reset and sign-out; it does not store passwords.

For API calls, the frontend obtains a short-lived access token from Neon Auth and sends it as a Bearer token. FastAPI verifies the EdDSA signature against the configured JWKS and checks the issuer origin. It derives the user ID from the verified `sub` claim; user identity is never accepted from request JSON.

## Workspace isolation

Every workspace is Personal or Family. The server derives identity from the verified token and checks membership on every workspace read and write. A client-supplied workspace ID is only a selector, never proof of permission.

Personal workspace membership is restricted to its owner. Family membership is explicit. All family transactions are visible to family members. Personal records are never implicitly copied to Family.

The workspace owner is the only member-management administrator. Owner-only API routes create invitations, list members/invitations, revoke pending invitations and remove members. Invitations are bound to an email address, expire after a configured period (default 72 hours), and can only be accepted by a signed-in, email-verified account matching that address.

## Current database tables

- `finnest_workspaces`: workspace identity, type, owner and base currency.
- `finnest_memberships`: workspace/user membership and role.
- `finnest_workspace_state`: versioned JSONB snapshot of the workspace's current finance state.
- `finnest_invitations`: email-bound invitation token hash, expiry, acceptance and revocation metadata.

The API uses parameterised SQL and checks membership inside the database transaction before state access. State updates use optimistic version checks and return HTTP 409 on concurrent modification.

## API surface

- `GET /health`: process health.
- `GET /ready`: database readiness.
- `GET /api/v1/me`: verified account identity.
- `GET/POST /api/v1/workspaces`: list/create workspaces.
- `GET/PUT /api/v1/workspaces/{id}/state`: read/save versioned workspace state.
- `GET /api/v1/workspaces/{id}/members`: owner-only member and pending invitation list.
- `POST /api/v1/workspaces/{id}/invitations`: owner-only email-bound invitation creation.
- `POST /api/v1/invitations/accept`: accept a matching verified invitation.
- `DELETE /api/v1/workspaces/{id}/invitations/{invite_id}`: revoke a pending invite.
- `DELETE /api/v1/workspaces/{id}/members/{user_id}`: remove a member.

## Transaction semantics

Income, expense, transfer, savings contribution, investment contribution, loan disbursement, loan repayment and adjustment are explicit types. Internal transfers must not inflate income or expenses. Money values are currently stored in the JSONB workspace payload; a future normalised ledger should use decimal-safe numeric columns and preserve original currency/rate snapshots.

## Offline model

The current browser cache is partitioned by authenticated user ID, but there is not yet a durable offline operation queue or robust IndexedDB sync. Online sign-in, verification, password recovery and family invitation acceptance require internet.

The next offline milestone should implement:
- IndexedDB cache for only the current user's authorised workspaces.
- Durable operation queue with client-generated idempotency IDs.
- Conflict resolution for concurrent edits and transaction additions.
- Membership revocation that stops sync and clears inaccessible family cache.

## Security and release limitations

Implemented: managed password authentication, email verification/reset, JWT verification, membership-scoped API access, owner-only member controls, parameterised SQL, exact CORS allowlist and HTTPS hosting.

Still required before broad production use:
- Dedicated production email provider and delivery monitoring.
- Automated cross-tenant authorization tests and end-to-end browser tests.
- Audit logs, rate limiting/abuse monitoring and session-revocation checks for high-risk operations.
- Automated database backups and a tested restore/disaster-recovery procedure.
- Full invitation delivery workflow and invite-management UI polish.
- A conflict-resolution interface and durable offline sync.
- Privacy notice describing hosting, email and storage providers.

Do not treat a successful static build or service deployment as a substitute for an end-to-end security test.
