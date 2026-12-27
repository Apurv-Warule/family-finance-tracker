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
The deployed React client is a local-browser prototype. It stores profile/workspace data in localStorage and currently includes transaction CRUD, custom categories, overall/category/member budget limits, manual savings/investment assets, manual loan/debt records, bill reminders, CSV export and light/dark themes.

The FastAPI backend remains a health/meta skeleton. There is no authentication, production database, financial API, server-side authorisation, online family sharing, multi-device sync, or IndexedDB offline queue. Local storage is not encrypted. The current deployment must not be used for sensitive real financial records.

## Next implementation boundary
Build the authenticated API and database before enabling cloud financial records. Add users/sessions, workspaces/memberships/invitations, accounts, transactions, budgets, assets, debts, recurrence rules, currency snapshots and audit records. Enforce workspace permissions on every endpoint and test cross-tenant isolation before connecting the client.
