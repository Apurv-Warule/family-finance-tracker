# Finance backend implementation status

This branch adds the first normalized finance API layer alongside the existing workspace snapshot API.

## Added
- `backend/migrations/0002_financial_ledger.sql`: normalized transaction, budget, bill, and backup tables.
- `backend/app/finance_routes.py`: authenticated transaction CRUD, budget creation/listing, bill creation/listing/mark-paid, and owner-only backup list/create/download/preview/restore endpoints.
- `backend/app/main.py`: registers the finance router.

## Apply migration
Run the SQL in `backend/migrations/0002_financial_ledger.sql` against the FinNest PostgreSQL database after the original workspace schema exists. Take a provider snapshot first. The application will not auto-run schema migrations.

## API groups
All endpoints require a valid Neon Auth bearer token and workspace membership. Backup management requires the workspace owner.

- `GET/POST /api/v1/workspaces/{workspace_id}/transactions`
- `PATCH/DELETE /api/v1/workspaces/{workspace_id}/transactions/{transaction_id}`
- `GET/POST /api/v1/workspaces/{workspace_id}/budgets`
- `GET/POST /api/v1/workspaces/{workspace_id}/bills`
- `POST /api/v1/workspaces/{workspace_id}/bills/{bill_id}/mark-paid`
- `POST /api/v1/workspaces/{workspace_id}/backups`
- `GET /api/v1/workspaces/{workspace_id}/backups`
- `GET /api/v1/workspaces/{workspace_id}/backups/{backup_id}/download`
- `GET /api/v1/workspaces/{workspace_id}/backups/{backup_id}/preview`
- `POST /api/v1/workspaces/{workspace_id}/backups/restore`

## Important limitations before production
- Backup snapshots in `finnest_backups` are in the same PostgreSQL database. They are useful for workspace-level rollback/export, but they are NOT disaster-recovery backups. Enable Neon point-in-time recovery and/or export encrypted copies to storage independent of the database.
- This branch does not yet include a scheduled backup worker, an end-user backup/restore wizard, or frontend wiring for these new endpoints.
- The migration must be applied before these routes are used.
- Automated tests, migration rollback tests, authorization tests, restore dry-run tests, and full end-to-end tests are release gates.
- Recurring bill scheduling, payment reminders/delivery, loan schedules, investments/holdings, multi-currency rate history, offline IndexedDB queue and conflict UI still need dedicated implementation.
- No real payment gateway is integrated. FinNest records financial activity; it does not move money.
- Restore replaces financial domain rows for the selected workspace. Always create a fresh backup first and require explicit owner confirmation.
