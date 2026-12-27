# Implementation Roadmap

## Phase 0 — Foundation
- [x] Public repository and MIT license
- [x] Product requirements and architecture notes
- [x] FastAPI health endpoint
- [x] React landing screen
- [ ] CI, formatting and linting

## Phase 1 — Identity and workspace foundation
- [ ] PostgreSQL and database migrations
- [ ] Registration, email verification and password reset
- [ ] Password hashing, login/logout and secure sessions
- [ ] Personal workspace
- [ ] Family workspace and owner membership
- [ ] Cross-user/workspace authorisation tests

## Phase 2 — Financial core
- [ ] Accounts and opening balances
- [ ] Categories and transaction CRUD
- [ ] Income, expense and transfer semantics
- [ ] Member attribution
- [ ] Balance and dashboard queries
- [ ] Decimal-safe money handling

## Phase 3 — Family collaboration
- [ ] Email invitations
- [ ] Expiring/revocable invitation links
- [ ] Owner-only administration
- [ ] Shared family transaction view
- [ ] Personal-data leakage tests

## Phase 4 — Budgets and currency
- [ ] Family/category/individual budgets
- [ ] Configurable budget alerts
- [ ] Base currency and currency metadata
- [ ] Exchange-rate provider adapter and snapshots
- [ ] Cached-rate labels and manual fallback

## Phase 5 — Recurrence and finance sections
- [ ] Recurrence engine and scheduler
- [ ] Confirmation reminders
- [ ] Idempotent automatic transactions
- [ ] Bills and subscriptions
- [ ] Savings, investments and loans

## Phase 6 — Offline
- [ ] PWA shell and service worker
- [ ] IndexedDB schema
- [ ] Durable pending operation queue
- [ ] Idempotent sync API
- [ ] Conflict/version handling
- [ ] Revoked-access and shared-device protections
- [ ] Offline and multi-device tests

## Phase 7 — Exports and release
- [ ] CSV and PDF exports
- [ ] Automatic backups and restore
- [ ] Security and abuse testing
- [ ] Monitoring and operational runbook
- [ ] Deployment and public launch

A phase is complete only after its acceptance tests pass. Do not enable real financial data before security and isolation gates pass.
