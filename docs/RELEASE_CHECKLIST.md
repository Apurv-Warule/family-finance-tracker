# FinNest product and release checklist

Status reflects the deployed first authenticated online milestone, not a completed audited financial product.

## Identity and workspaces
- [x] Email/password registration and sign-in through Neon Managed Better Auth.
- [x] Email verification by one-time code.
- [x] Password reset by one-time code.
- [x] Sign out and sign in as another account on a shared device.
- [x] Per-account browser cache partitioned by authenticated user ID.
- [x] Personal and Family workspaces persisted in PostgreSQL.
- [x] Personal workspace membership restricted to its owner.
- [x] Family membership explicitly checked by the API.
- [x] Owner-only member and invitation management endpoints.
- [x] Email-bound invitation links with expiry, acceptance and revocation.
- [x] Owner can remove a family member.
- [x] Workspace state is synced to the server across signed-in devices.
- [ ] Automatic email delivery for family invitations.
- [ ] UI for resolving concurrent edits after a version conflict.
- [ ] Session revocation check on every high-risk data operation.

## Transactions and money semantics
- [x] Income and expense entry.
- [x] Transfer transaction type (excluded from income/expense totals).
- [x] Savings and investment contribution transaction types.
- [x] Loan-outflow transaction type.
- [x] Description, amount, category, date, payer, member, payment method and notes.
- [x] Custom categories.
- [x] Search and transaction type filters.
- [x] Transaction detail view, edit and delete actions.
- [x] CSV transaction export.
- [ ] Normalised decimal-safe ledger tables and server-side money calculations.
- [ ] Separate cash, bank and credit accounts with running balances.
- [ ] Transfer source/destination account validation and reconciliation.
- [ ] Loan repayment and interest/principal allocation history.

## Dashboard and planning
- [x] Monthly income, expenses, net cash flow and overall budget remaining.
- [x] Category spending overview.
- [x] Overall, category and member budget limits.
- [x] Savings and investment manual balance records.
- [x] Loan/debt records with principal and outstanding amount.
- [x] Bill/subscription reminder records and paid/unpaid status.
- [ ] Configurable 75%, 90%, 100% warning notifications.
- [ ] Dedicated member balance and settlement view.
- [ ] Recurrence engine and due notifications.

## Currency, offline and data portability
- [ ] Workspace base currency and multi-currency transaction snapshots.
- [ ] IndexedDB offline cache and durable operation queue.
- [ ] Idempotent offline writes, conflict resolution and revocation cache purge.
- [x] CSV export.
- [ ] PDF reports.
- [ ] Manual full-workspace backup and restore.
- [ ] Automatic online backups with tested restore.
- [ ] Personal and Family backup separation.

## Interface and accessibility
- [x] Responsive layout and light/dark themes.
- [x] Navigation for overview, transactions, budgets, assets, loans, bills and settings.
- [x] Family invitation, pending invitation and member-removal controls.
- [ ] Keyboard and screen-reader accessibility audit.
- [ ] Automated browser interaction tests across desktop and mobile.

## Privacy, security and operations
- [x] Managed password authentication; passwords are not stored by the frontend.
- [x] Email verification and password reset.
- [x] JWT signature and issuer verification on API requests.
- [x] Server-side workspace membership and owner checks.
- [x] Parameterised SQL and exact frontend CORS allowlist.
- [ ] Dedicated production SMTP provider and email-delivery monitoring.
- [ ] Automated cross-tenant authorization/penetration tests.
- [ ] Audit logs, rate limiting and abuse monitoring.
- [ ] Database backup, restore and disaster-recovery exercise.
- [ ] Privacy notice describing hosting, email and storage providers.
- [ ] Production readiness review before critical financial use.

## Current release decision

Authentication, account switching, server-backed workspace state and family membership controls are implemented and deployed. This is not yet a fully audited or backup-verified financial product. Complete the remaining security, email-delivery, backup/restore, conflict-resolution and end-to-end test gates before broad public release.
