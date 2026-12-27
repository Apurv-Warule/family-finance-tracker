# Architecture

## Components
1. React/TypeScript client
2. FastAPI backend
3. PostgreSQL online database (planned)
4. IndexedDB local cache and pending queue (planned)
5. Exchange-rate provider adapter (planned)
6. Export and backup service (planned)

## Workspace isolation
Every financial record belongs to exactly one workspace. A workspace is Personal or Family. The server derives identity from the authenticated session and verifies membership/ownership on every request. A client-supplied workspace ID is only a selector, never proof of permission.

Personal workspace membership is restricted to its owner. Family membership is explicit. All family transactions are visible to family members. Personal records are never implicitly copied to Family.

## Planned entities
User, Session, Workspace, WorkspaceMembership, Invitation, Account, Category, Transaction, Budget, RecurrenceRule, ExchangeRateSnapshot, SyncOperation, BackupJob.

Use decimal-safe money representations, not binary floating point. Preserve original amounts and rate snapshots.

## Transaction semantics
Income, expense, transfer, savings contribution, investment contribution, loan disbursement, loan repayment and adjustment are explicit types. Internal transfers must not inflate income or expenses.

## Offline model
IndexedDB holds only data synchronised for the current user and authorised workspaces. Offline writes enter a durable queue with client-generated operation IDs. Server endpoints must be idempotent and revalidate permissions.

Conflicts must not silently overwrite data:
- Independent new transactions: merge using operation IDs.
- Concurrent edits: detect version mismatch and request a decision.
- Deletions: retain tombstones until devices reconcile.
- Revoked membership: stop sync and clear inaccessible workspace cache.

## Security
Authentication and backend authorisation are required before finance endpoints. Scope every query to server-verified membership. Use environment/secret manager for credentials. Production requires HTTPS, secure session settings, CSRF strategy, rate limiting, backups and audit logs.

## Current implementation
Foundation only: FastAPI health/meta endpoints and React landing page. No authentication, database, finance endpoints, offline storage or production deployment yet.
