# FinNest — Personal & Family Finance Tracker

A free, open-source finance tracker for personal and family workspaces.

**Live app:** https://family-finance-tracker-t4d3.onrender.com  
**API:** https://finnest-api-live.onrender.com  
**Source:** https://github.com/Apurv-Warule/family-finance-tracker

## Live features

- Neon Managed Better Auth email/password registration and sign-in.
- Email verification codes and password-reset codes.
- Sign out and sign in as another account on the same device.
- Personal and Family workspaces stored in PostgreSQL and scoped to authenticated membership.
- Owner-created, email-bound family invitation links that expire after 72 hours; owners can revoke pending invites and remove members.
- Cross-device workspace snapshot sync with optimistic version checks.
- Income, expenses, transfers, savings contributions, investment contributions and loan-outflow transactions.
- Customisable transaction categories, payment method, date, payer, member and notes.
- Transaction search, filters, detail view, edit/delete menu and CSV export.
- Overall, category and individual budget limits.
- Savings/investment balance tracking, loan/debt tracking, bill and subscription reminders.
- Light/dark themes and responsive layout.

## Architecture

- **Frontend:** React + TypeScript + Vite, hosted on Render Static Sites.
- **Authentication:** Neon Managed Better Auth. Passwords and auth sessions are handled by the managed auth service; the app never stores raw passwords.
- **API:** FastAPI on Render. Verifies short-lived EdDSA JWTs against the Neon Auth JWKS before accessing finance workspaces.
- **Database:** Neon PostgreSQL. Workspace, membership, invitation and versioned JSONB workspace-state tables.
- **Authorization:** API checks authenticated membership for every workspace read/write; owner-only checks protect member and invitation management.
- **Local cache:** Browser localStorage is partitioned by authenticated user ID. If a save fails while offline, the cached workspace remains available in the open app and is retried after connectivity returns. The Python desktop/local edition keeps its own durable JSON copy on the computer and syncs that same cloud workspace when reconnected.

## Important limitations

This is the first authenticated online milestone, not yet a fully audited financial product.

- Family invitation links are tied to the entered email and can be shared manually; automatic invitation email delivery is not configured.
- The managed shared email sender is suitable for development/testing, not recommended as the final production email provider. Configure a dedicated SMTP provider before broad release.
- Workspace sync currently saves versioned workspace snapshots. Concurrent edits are detected by version mismatch and resolved by choosing the local or cloud snapshot; there is no automatic record-by-record merge. The browser edition retries failed saves while open; the Python local edition is the offline-first copy and persists data to disk.
- No independent security audit, automated cross-tenant penetration suite, audit log, tested automated backup/restore, or disaster-recovery exercise has been completed.
- No IndexedDB offline sync, recurring transaction engine, multi-currency rate snapshots, PDF export, or bank integration.
- Savings/investment balances and loan balances are manually maintained. FinNest does not connect to financial institutions or provide investment advice.

Do not use FinNest as the sole authoritative record for critical financial decisions until backup/restore, security, and browser end-to-end tests are completed.

## Run locally

```bash
cd frontend
npm install
```

Create `frontend/.env.local` with the public Neon Auth URL:

```env
VITE_NEON_AUTH_URL=https://<your-neon-auth-host>/<database>/auth
```

Run:

```bash
npm run dev
```

The API needs `DATABASE_URL`, `NEON_AUTH_BASE_URL`, `NEON_AUTH_JWKS_URL`, and `CORS_ORIGINS` environment variables. Never put database credentials in the frontend.

## Product decisions and release gates

- [Product requirements](docs/PRODUCT_REQUIREMENTS.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Release checklist](docs/RELEASE_CHECKLIST.md)

MIT licensed. See [LICENSE](LICENSE).

## Monthly budget behaviour

Each workspace keeps a separate overall budget for each selected month (`YYYY-MM`). A saved amount applies only to that month; existing workspaces retain their previous base budget as a fallback until a month is edited. Changing a budget does not create an income or expense transaction and does not alter net cash flow. Net cash flow is calculated from recorded income and outflows, independently of the budget limit.
