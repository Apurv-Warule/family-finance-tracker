# FinNest product and release checklist

This checklist consolidates the requirements agreed during product discovery. Status refers to the current public prototype, not the eventual product promise.

## Identity and workspaces
- [x] First-run local profile screen (name and email display only).
- [x] Personal workspace created locally.
- [x] Create additional Personal or Family workspaces locally.
- [x] Keep workspace data separate in browser storage.
- [ ] Real email/password registration and login.
- [ ] Email verification, password reset, secure sessions and rate limiting.
- [ ] Verified account can access data on multiple devices.
- [ ] Personal workspace private to its owner.
- [ ] Family owner controls members, settings, invites and permissions.
- [ ] Email invitations and expiring/revocable share links.
- [ ] Server rejects every unauthorised workspace access.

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
- [ ] Separate cash, bank and credit accounts with running balances.
- [ ] Transfer source/destination account validation and reconciliation.
- [ ] Decimal-safe server-side monetary calculations.
- [ ] Loan repayment and interest/principal allocation history.

## Dashboard and planning
- [x] Monthly income, expenses, net cash flow and overall budget remaining.
- [x] Category spending overview.
- [x] Overall budget.
- [x] Category budget limits.
- [x] Individual/member budget limits based on transaction member field.
- [ ] Configurable 75%, 90%, 100% warning notifications.
- [ ] Dedicated member balance and settlement view.
- [ ] Cash/bank/savings/investment/debt net-worth reconciliation.
- [x] Savings and investment manual balance records.
- [x] Loan/debt records with principal and outstanding amount.
- [x] Bill/subscription reminder records and paid/unpaid status.
- [ ] Recurrence engine: daily, weekly, monthly, yearly; pause, edit, skip, cancel and retry safety.
- [ ] Upcoming due notifications and reminder delivery.

## Currency, offline and data portability
- [ ] Workspace base currency selection.
- [ ] Multi-currency transaction snapshots (original amount, rate, source and timestamp).
- [ ] Stale cached rates and manual offline rate entry.
- [ ] IndexedDB cache for previously authorised workspace data.
- [ ] Durable offline operation queue, idempotency and conflict handling.
- [ ] Membership revocation clears inaccessible cached family data.
- [x] CSV export.
- [ ] PDF reports.
- [ ] Manual full-workspace backup and restore.
- [ ] Automatic online backups with tested restore.
- [ ] Personal and Family backup separation.

## Interface and accessibility
- [x] Responsive layout for desktop and mobile.
- [x] Light and dark themes.
- [x] Clear navigation for overview, transactions, budgets, assets, loans, bills and settings.
- [x] Transaction action menu and detail view.
- [ ] Keyboard and screen-reader accessibility audit.
- [ ] Automated browser interaction tests across desktop and mobile.

## Privacy, security and operations
- [x] Local demo data is not sent to a server.
- [x] No ads, analytics trackers or external font dependencies in the prototype.
- [ ] Production HTTPS and secure authentication.
- [ ] Argon2id password hashing and secure password reset flow.
- [ ] Server-side tenant isolation and authorisation tests.
- [ ] Secrets management, audit logs and abuse protection.
- [ ] Database migrations, backups and disaster-recovery test.
- [ ] Privacy notice describing hosting, email and storage providers.
- [ ] Production readiness review before accepting real financial records.

## Current release decision

The current version is an expanded local prototype. It is useful for trying the interface and local data-entry workflows, but it is **not** a secure online family finance service. Do not use it as the authoritative record of real money yet. The next major milestone is a real authenticated backend and database, followed by automated authorisation and browser tests.
