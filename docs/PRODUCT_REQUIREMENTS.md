# Product 2.0 — Approved Requirements

## Product promise
A free, open-source finance tracker for individuals and families. It must be understandable, private by default, usable across devices and capable of temporary offline operation.

## Audience and financial scope
Individuals and families. Track daily expenses, monthly bills, income, transfers, savings, investments, loans, borrowed money, subscriptions and member expenses.

## Identity and workspaces
One human identity/login can access multiple workspaces:
- Personal workspace: private to its owner.
- Family workspace(s): shared with authorised members.

Personal transactions never appear in Family automatically. Shared expenses must be deliberately recorded in the Family workspace.

## Registration and deployment
- Public website with private accounts.
- Email/password required; phone optional.
- Email verification and password reset.
- Online account supports multi-device sync.
- Optional local-only mode with independent data and no automatic cloud sync.
- Hosted online mode stores data on a server; disclose this clearly.

## Family rules
- Family creator is the sole owner and controls administration, invitations, membership, settings, budgets and permissions.
- Other authorised members can record permitted family transactions.
- All members can see all transactions in that family workspace.
- Personal workspace remains private.
- Support email invitations and shareable links; links expire and are revocable.

## Transactions and balances
Transaction fields: amount, original currency, description, category, date, who paid, payment method, member it relates to, notes, workspace and type.
Transfers are not income or expenses. Distinguish cash/bank balances, savings, investments and outstanding debt. Avoid double-counting loan principal, repayments and interest.

## Budgets
Family, category and individual budgets. Default warnings at 75%, 90%, 100%, customisable. Never block a transaction because a budget is exceeded.

## Currency
Each workspace has a base currency. Transactions can use other currencies. Request the latest available reference rate when adding a transaction and store original amount, currency, base amount, rate source and timestamp. Offline use cached rates with a visible stale indicator or ask for manual input. Historical values must not silently change. Reference rates are not guaranteed card/bank market quotes.

## Recurring transactions
Per-item choice: automatic creation or confirmation reminder. Daily, weekly, monthly and yearly schedules. Allow pause, edit, skip and cancel. Variable amounts and retry-safe duplicate prevention.

## Dashboard
Simple summary cards, monthly income/expenses, remaining budget, category chart, recent transactions and upcoming bills/subscriptions. Detailed pages for transactions, budgets, income, savings/investments, loans/debts, bills/subscriptions, members and settings.

## Offline and sync
Previously synchronised authorised data is available offline. Queue offline changes durably with unique operation IDs. Sync revalidates membership and permissions. Define conflict resolution, versioning and deletion tombstones. Show sync state/errors. Initial login, invitations and recovery require internet. Protect cached data on shared devices.

## Exports and backups
CSV exports, PDF reports, automatic online backups and manual full-workspace backup/restore. Keep Personal and Family backups separate. Protect backup files as sensitive data.

## Business model
Completely free and open-source. No ads, paid features, tiers or sale of financial data. No third-party sharing except disclosed infrastructure/services needed to operate online mode. Free software does not guarantee free hosting, email, storage, domain or backup operations.

## Security acceptance criteria
Before real users or financial records: suitable password hashing (e.g. Argon2id), secure session lifecycle, verification/reset, rate limiting, HTTPS, server-side workspace checks on every data operation, tenant isolation tests, secret exclusion, and tested backup/restore/offline sync.
