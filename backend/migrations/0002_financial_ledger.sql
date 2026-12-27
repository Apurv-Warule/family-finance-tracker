-- FinNest normalized finance domain. Apply after the initial workspace schema.
CREATE TABLE IF NOT EXISTS finnest_transactions (
 id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
 workspace_id UUID NOT NULL REFERENCES finnest_workspaces(id) ON DELETE CASCADE,
 created_by TEXT NOT NULL,
 transaction_type TEXT NOT NULL CHECK (transaction_type IN ('expense','income','transfer','loan_given','loan_received','loan_repayment','savings','investment')),
 amount NUMERIC(18,2) NOT NULL CHECK (amount > 0),
 currency CHAR(3) NOT NULL,
 description TEXT NOT NULL,
 category TEXT,
 occurred_on DATE NOT NULL,
 paid_by TEXT,
 member_for TEXT,
 payment_method TEXT,
 notes TEXT,
 transfer_group UUID,
 created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
 updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
 deleted_at TIMESTAMPTZ
);
CREATE INDEX IF NOT EXISTS idx_finnest_tx_workspace_date ON finnest_transactions(workspace_id, occurred_on DESC) WHERE deleted_at IS NULL;
CREATE INDEX IF NOT EXISTS idx_finnest_tx_workspace_type ON finnest_transactions(workspace_id, transaction_type) WHERE deleted_at IS NULL;

CREATE TABLE IF NOT EXISTS finnest_budgets (
 id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
 workspace_id UUID NOT NULL REFERENCES finnest_workspaces(id) ON DELETE CASCADE,
 name TEXT NOT NULL,
 category TEXT,
 member_id TEXT,
 amount NUMERIC(18,2) NOT NULL CHECK (amount > 0),
 currency CHAR(3) NOT NULL,
 period TEXT NOT NULL CHECK (period IN ('weekly','monthly','yearly')),
 starts_on DATE NOT NULL,
 ends_on DATE,
 created_by TEXT NOT NULL,
 created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
 updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS idx_finnest_budgets_workspace ON finnest_budgets(workspace_id, starts_on);

CREATE TABLE IF NOT EXISTS finnest_bills (
 id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
 workspace_id UUID NOT NULL REFERENCES finnest_workspaces(id) ON DELETE CASCADE,
 name TEXT NOT NULL,
 amount NUMERIC(18,2) NOT NULL CHECK (amount > 0),
 currency CHAR(3) NOT NULL,
 due_on DATE NOT NULL,
 frequency TEXT NOT NULL DEFAULT 'once' CHECK (frequency IN ('once','weekly','monthly','yearly')),
 category TEXT,
 paid BOOLEAN NOT NULL DEFAULT false,
 paid_transaction_id UUID REFERENCES finnest_transactions(id) ON DELETE SET NULL,
 reminder_days INTEGER NOT NULL DEFAULT 3 CHECK (reminder_days BETWEEN 0 AND 60),
 created_by TEXT NOT NULL,
 created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
 updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS idx_finnest_bills_workspace_due ON finnest_bills(workspace_id, due_on);

-- User-triggered portable backups are stored as immutable snapshots. For disaster
-- recovery, also enable provider-level PITR or export these snapshots off-database.
CREATE TABLE IF NOT EXISTS finnest_backups (
 id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
 workspace_id UUID NOT NULL REFERENCES finnest_workspaces(id) ON DELETE CASCADE,
 created_by TEXT NOT NULL,
 format_version INTEGER NOT NULL DEFAULT 1,
 snapshot JSONB NOT NULL,
 created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
 label TEXT
);
CREATE INDEX IF NOT EXISTS idx_finnest_backups_workspace ON finnest_backups(workspace_id, created_at DESC);
