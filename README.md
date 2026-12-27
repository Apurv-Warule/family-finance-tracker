# FinNest — Personal & Family Finance Tracker

A free, open-source finance tracker for personal and family workspaces.

**Live prototype:** https://family-finance-tracker-t4d3.onrender.com  
**Source:** https://github.com/Apurv-Warule/family-finance-tracker

## Current prototype features

- Local profile setup (not verified cloud authentication)
- Separate personal and family workspaces on one browser
- Income, expenses, transfers, savings contributions, investment contributions and loan-outflow transactions
- Customisable transaction categories, payment method, date, payer, member and notes
- Transaction search, filters, detail view, edit/delete menu and CSV export
- Overall, category and individual budget limits
- Savings/investment balance tracking
- Loan/debt tracking with outstanding balances
- Bill and subscription reminders with paid/unpaid status
- Light and dark themes
- Browser-local persistence and responsive layout

## Important limitations

This is still a **local-first prototype**, not the complete public multi-user service.

- Profile setup is local only. There is no real email/password authentication, verification, password reset or secure session.
- Workspaces exist only in this browser. Family members cannot join remotely; invitations and share links are not implemented.
- There is no production database or server-side financial API. Do not enter sensitive real financial data.
- Local storage is not encrypted and does not sync between devices.
- Bank/cash account reconciliation, automatic recurring transaction generation, exchange-rate snapshots, PDF export, full backup/restore and robust offline sync are not implemented.
- Savings/investment balances and loan balances are manually maintained; this app does not connect to financial institutions or provide investment advice.

The online product must not accept real financial data until authentication, server-side workspace authorisation, tenant isolation, database backups and security tests are implemented.

## Run locally

```bash
cd frontend
npm install
npm run dev
```

Build:

```bash
npm run build
```

## Product decisions and release gates

- [Product requirements](docs/PRODUCT_REQUIREMENTS.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Release checklist](docs/RELEASE_CHECKLIST.md)

MIT licensed. See [LICENSE](LICENSE).
