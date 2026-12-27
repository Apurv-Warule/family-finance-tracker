import { FormEvent, useEffect, useMemo, useState } from "react";

type Kind = "expense" | "income";
type Workspace = "Personal" | "Family";
type Transaction = {
  id: string;
  title: string;
  category: string;
  amount: number;
  kind: Kind;
  date: string;
  paidBy: string;
  note: string;
};
type StoredData = { transactions: Transaction[]; budget: number; currency: string };

const STORAGE_PREFIX = "fft-prototype-v1";
const today = new Date().toISOString().slice(0, 10);
const categories = ["Food", "Travel", "Shopping", "Bills", "Health", "Education", "Salary", "Other"];
const money = (value: number, currency: string) =>
  new Intl.NumberFormat("en-IN", { style: "currency", currency, maximumFractionDigits: 0 }).format(value);

function starterData(workspace: Workspace): StoredData {
  const sample: Transaction[] = workspace === "Personal" ? [
    { id: "p1", title: "Monthly pocket money", category: "Salary", amount: 8000, kind: "income", date: today, paidBy: "Me", note: "Sample entry" },
    { id: "p2", title: "Lunch", category: "Food", amount: 180, kind: "expense", date: today, paidBy: "Me", note: "" },
    { id: "p3", title: "Auto ride", category: "Travel", amount: 120, kind: "expense", date: today, paidBy: "Me", note: "" },
    { id: "p4", title: "Internet recharge", category: "Bills", amount: 599, kind: "expense", date: today, paidBy: "Me", note: "" },
  ] : [
    { id: "f1", title: "Monthly contribution", category: "Salary", amount: 42000, kind: "income", date: today, paidBy: "Family", note: "Sample entry" },
    { id: "f2", title: "Groceries", category: "Food", amount: 4200, kind: "expense", date: today, paidBy: "Parent", note: "" },
    { id: "f3", title: "Electricity bill", category: "Bills", amount: 1850, kind: "expense", date: today, paidBy: "Parent", note: "" },
    { id: "f4", title: "Fuel", category: "Travel", amount: 1600, kind: "expense", date: today, paidBy: "Me", note: "" },
  ];
  return { transactions: sample, budget: workspace === "Personal" ? 12000 : 55000, currency: "INR" };
}

function loadData(workspace: Workspace): StoredData {
  try {
    const raw = localStorage.getItem(`${STORAGE_PREFIX}-${workspace}`);
    if (raw) return JSON.parse(raw) as StoredData;
  } catch { /* Recover with a fresh demo workspace if local data is invalid. */ }
  return starterData(workspace);
}

export default function App() {
  const [workspace, setWorkspace] = useState<Workspace>("Personal");
  const [data, setData] = useState<StoredData>(() => loadData("Personal"));
  const [page, setPage] = useState<"overview" | "transactions" | "budgets">("overview");
  const [showForm, setShowForm] = useState(false);
  const [query, setQuery] = useState("");
  const [filter, setFilter] = useState<"all" | Kind>("all");
  const [form, setForm] = useState({ title: "", category: "Food", amount: "", kind: "expense" as Kind, date: today, paidBy: "Me", note: "" });
  const [budgetInput, setBudgetInput] = useState(String(data.budget));
  const [toast, setToast] = useState("");

  useEffect(() => {
    localStorage.setItem(`${STORAGE_PREFIX}-${workspace}`, JSON.stringify(data));
  }, [data, workspace]);

  const monthTransactions = useMemo(() => {
    const month = today.slice(0, 7);
    return data.transactions.filter((t) => t.date.slice(0, 7) === month);
  }, [data.transactions]);
  const income = monthTransactions.filter((t) => t.kind === "income").reduce((s, t) => s + t.amount, 0);
  const expenses = monthTransactions.filter((t) => t.kind === "expense").reduce((s, t) => s + t.amount, 0);
  const remaining = data.budget - expenses;
  const used = data.budget > 0 ? Math.min(100, Math.round((expenses / data.budget) * 100)) : 0;
  const categoryTotals = categories.filter((c) => c !== "Salary").map((category) => ({
    category,
    total: monthTransactions.filter((t) => t.kind === "expense" && t.category === category).reduce((s, t) => s + t.amount, 0),
  })).filter((x) => x.total > 0).sort((a, b) => b.total - a.total);
  const maxCategory = Math.max(1, ...categoryTotals.map((x) => x.total));
  const visibleTransactions = data.transactions
    .filter((t) => filter === "all" || t.kind === filter)
    .filter((t) => `${t.title} ${t.category} ${t.paidBy}`.toLowerCase().includes(query.toLowerCase()))
    .sort((a, b) => b.date.localeCompare(a.date));

  function switchWorkspace(next: Workspace) {
    setWorkspace(next);
    const nextData = loadData(next);
    setData(nextData);
    setBudgetInput(String(nextData.budget));
    setPage("overview");
  }

  function addTransaction(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const amount = Number(form.amount);
    if (!form.title.trim() || !Number.isFinite(amount) || amount <= 0) return;
    const transaction: Transaction = {
      ...form,
      id: crypto.randomUUID(),
      title: form.title.trim(),
      amount,
    };
    setData((current) => ({ ...current, transactions: [transaction, ...current.transactions] }));
    setForm({ title: "", category: "Food", amount: "", kind: "expense", date: today, paidBy: "Me", note: "" });
    setShowForm(false);
    setToast("Transaction added");
    window.setTimeout(() => setToast(""), 2200);
  }

  function deleteTransaction(id: string) {
    setData((current) => ({ ...current, transactions: current.transactions.filter((t) => t.id !== id) }));
  }

  function saveBudget(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const value = Number(budgetInput);
    if (Number.isFinite(value) && value > 0) {
      setData((current) => ({ ...current, budget: value }));
      setToast("Budget updated");
      window.setTimeout(() => setToast(""), 2200);
    }
  }

  function exportCsv() {
    const rows = [["Date", "Description", "Type", "Category", "Amount", "Currency", "Paid by", "Note"],
      ...data.transactions.map((t) => [t.date, t.title, t.kind, t.category, String(t.amount), data.currency, t.paidBy, t.note])];
    const csv = rows.map((row) => row.map((cell) => `"${String(cell).replaceAll('"', '""')}"`).join(",")).join("\n");
    const url = URL.createObjectURL(new Blob([csv], { type: "text/csv;charset=utf-8" }));
    const link = document.createElement("a");
    link.href = url;
    link.download = `${workspace.toLowerCase()}-transactions.csv`;
    link.click();
    URL.revokeObjectURL(url);
  }

  const nav = [
    { id: "overview" as const, label: "Overview", icon: "◫" },
    { id: "transactions" as const, label: "Transactions", icon: "↕" },
    { id: "budgets" as const, label: "Budgets", icon: "◎" },
  ];

  return (
    <div className="app">
      <aside className="sidebar">
        <a className="brand" href="#"><span className="brand-symbol">f</span><span>fin<span className="brand-muted">nest</span></span></a>
        <div className="workspace-label">WORKSPACE</div>
        <button className={`workspace-switch ${workspace === "Personal" ? "selected" : ""}`} onClick={() => switchWorkspace("Personal")}><span className="workspace-icon personal">◉</span><span><b>Personal</b><small>Just for you</small></span><span className="switch-check">{workspace === "Personal" ? "✓" : ""}</span></button>
        <button className={`workspace-switch ${workspace === "Family" ? "selected" : ""}`} onClick={() => switchWorkspace("Family")}><span className="workspace-icon family">⌂</span><span><b>Family</b><small>Shared space</small></span><span className="switch-check">{workspace === "Family" ? "✓" : ""}</span></button>
        <div className="side-divider" />
        <div className="workspace-label">YOUR MONEY</div>
        <nav className="nav-list">
          {nav.map((item) => <button key={item.id} className={`nav-item ${page === item.id ? "active" : ""}`} onClick={() => setPage(item.id)}><span>{item.icon}</span>{item.label}</button>)}
        </nav>
        <div className="sidebar-bottom">
          <div className="privacy-note"><span>✦</span><div><b>Your data stays here</b><small>This prototype saves to this browser only.</small></div></div>
          <div className="profile"><div className="avatar">A</div><div><b>Apurv</b><small>Prototype account</small></div><span className="profile-dots">•••</span></div>
        </div>
      </aside>

      <main className="main">
        <header className="topbar">
          <div className="mobile-brand"><span className="brand-symbol">f</span> finnest</div>
          <div className="breadcrumb">Workspace <span>/</span> <b>{workspace}</b></div>
          <div className="top-actions">
            <span className="local-pill"><i /> Local demo</span>
            <select aria-label="Currency" className="currency-select" value={data.currency} onChange={(e) => setData((d) => ({ ...d, currency: e.target.value }))}>
              <option value="INR">INR ₹</option><option value="USD">USD $</option><option value="EUR">EUR €</option><option value="GBP">GBP £</option>
            </select>
            <button className="primary-btn top-add" onClick={() => setShowForm(true)}>＋ <span>Add transaction</span></button>
          </div>
        </header>

        <div className="content">
          <div className="prototype-banner"><span>ⓘ</span><div><b>Interactive prototype</b> — Sample data is stored locally in this browser. No account, cloud sync or real financial security yet.</div></div>
          <section className="page-heading">
            <div><div className="eyebrow">{workspace === "Personal" ? "YOUR FINANCIAL OVERVIEW" : "YOUR HOUSEHOLD OVERVIEW"}</div><h1>{page === "overview" ? "Good to see you, Apurv." : page === "transactions" ? "Transactions" : "Your budgets"}</h1><p>{page === "overview" ? "Here’s what’s happening with your money this month." : page === "transactions" ? "Every rupee, accounted for." : "Plan ahead without losing sight of today."}</p></div>
            <div className="date-chip">◷ &nbsp; {new Date().toLocaleDateString("en-IN", { month: "long", year: "numeric" })}</div>
          </section>

          {page === "overview" && <>
            <section className="stat-grid">
              <article className="stat-card balance-card"><div className="stat-top"><span>Total cash flow</span><span className="stat-icon">↗</span></div><div className="stat-value">{money(income - expenses, data.currency)}</div><div className="stat-foot"><span className="positive">↑ {money(income, data.currency)}</span> income <span className="muted-dot">·</span> <span className="negative">{money(expenses, data.currency)}</span> spent</div><div className="balance-spark"><span/><span/><span/><span/><span/><span/><span/><span/><span/><span/><span/></div></article>
              <article className="stat-card"><div className="stat-top"><span>Income this month</span><span className="stat-icon green">↙</span></div><div className="stat-value">{money(income, data.currency)}</div><div className="stat-foot"><span className="positive">●</span> Money coming in</div></article>
              <article className="stat-card"><div className="stat-top"><span>Expenses this month</span><span className="stat-icon orange">↗</span></div><div className="stat-value">{money(expenses, data.currency)}</div><div className="stat-foot"><span className="negative">●</span> Money going out</div></article>
              <article className="stat-card"><div className="stat-top"><span>Budget remaining</span><span className="stat-icon purple">◎</span></div><div className="stat-value">{money(remaining, data.currency)}</div><div className="stat-foot">{used}% of monthly budget used</div><div className="mini-progress"><i style={{ width: `${used}%` }} /></div></article>
            </section>
            <section className="dashboard-grid">
              <article className="panel spending-panel"><div className="panel-heading"><div><h2>Spending by category</h2><p>Where your money went this month</p></div><button className="text-button" onClick={() => setPage("transactions")}>See all ↗</button></div>
                {categoryTotals.length ? <div className="category-list">{categoryTotals.slice(0, 6).map((item) => <div className="category-row" key={item.category}><div className="category-name"><span className={`category-dot dot-${item.category.toLowerCase()}`} />{item.category}</div><div className="category-track"><i style={{ width: `${Math.max(4, item.total / maxCategory * 100)}%` }} /></div><b>{money(item.total, data.currency)}</b></div>)}</div> : <div className="empty-state">No expenses yet. Add a transaction to see your spending.</div>}
              </article>
              <article className="panel budget-panel"><div className="panel-heading"><div><h2>Monthly budget</h2><p>Your spending limit</p></div><button className="icon-button" onClick={() => setPage("budgets")}>•••</button></div><div className="budget-number">{money(expenses, data.currency)}<span> / {money(data.budget, data.currency)}</span></div><div className="large-progress"><i style={{ width: `${used}%` }} /></div><div className="budget-legend"><span><i className="legend-used" /> Spent</span><span><i className="legend-left" /> Remaining</span></div><div className={`budget-message ${used >= 100 ? "over" : used >= 75 ? "warn" : ""}`}>{used >= 100 ? "You’ve crossed your budget." : used >= 75 ? "You’re getting close to your budget." : "You’re doing well. Keep it up!"}</div></article>
            </section>
            <section className="panel recent-panel"><div className="panel-heading"><div><h2>Recent transactions</h2><p>Your latest money movements</p></div><button className="text-button" onClick={() => setPage("transactions")}>View all transactions ↗</button></div><TransactionTable transactions={data.transactions.slice().sort((a,b) => b.date.localeCompare(a.date)).slice(0,5)} currency={data.currency} onDelete={deleteTransaction}/></section>
          </>}

          {page === "transactions" && <section className="panel transactions-page"><div className="list-toolbar"><div className="filter-tabs"><button className={filter === "all" ? "chosen" : ""} onClick={() => setFilter("all")}>All</button><button className={filter === "expense" ? "chosen" : ""} onClick={() => setFilter("expense")}>Expenses</button><button className={filter === "income" ? "chosen" : ""} onClick={() => setFilter("income")}>Income</button></div><div className="toolbar-right"><input className="search-input" placeholder="⌕  Search transactions" value={query} onChange={(e) => setQuery(e.target.value)}/><button className="secondary-btn" onClick={exportCsv}>↓ Export CSV</button></div></div><TransactionTable transactions={visibleTransactions} currency={data.currency} onDelete={deleteTransaction}/></section>}

          {page === "budgets" && <section className="budget-layout"><article className="panel budget-editor"><div className="panel-heading"><div><h2>Monthly spending limit</h2><p>Set a limit for {workspace.toLowerCase()} spending.</p></div><span className="stat-icon purple">◎</span></div><div className="budget-number large">{money(expenses, data.currency)}<span> spent this month</span></div><div className="large-progress"><i style={{ width: `${used}%` }}/></div><div className="budget-legend"><span>{used}% used</span><span>{money(Math.max(0, remaining), data.currency)} remaining</span></div><form className="budget-form" onSubmit={saveBudget}><label>Monthly budget amount</label><div className="budget-input-row"><input type="number" min="1" step="1" value={budgetInput} onChange={(e) => setBudgetInput(e.target.value)} required/><button className="primary-btn">Save budget</button></div></form></article><article className="panel budget-tips"><h2>Budget checkpoints</h2><p>We’ll use these checkpoints to help you stay aware of your spending.</p>{[75,90,100].map((n) => <div className="checkpoint" key={n}><span className={n === 100 ? "checkpoint-red" : ""}>{n}%</span><div><b>{n === 100 ? "Budget reached" : `${n}% of budget used`}</b><small>{money(data.budget * n / 100, data.currency)}</small></div><span className="checkpoint-status">{used >= n ? "Reached" : "Upcoming"}</span></div>)}</article></section>}
          <footer className="footer"><span>Made for clearer money decisions.</span><span>FinNest prototype · Your browser, your data.</span></footer>
        </div>
      </main>

      {showForm && <div className="modal-backdrop" onMouseDown={(e) => { if (e.target === e.currentTarget) setShowForm(false); }}><form className="transaction-modal" onSubmit={addTransaction}><div className="modal-heading"><div><div className="eyebrow">NEW MONEY MOVEMENT</div><h2>Add transaction</h2></div><button type="button" className="close-btn" onClick={() => setShowForm(false)}>×</button></div><div className="kind-toggle"><button type="button" className={form.kind === "expense" ? "active expense-active" : ""} onClick={() => setForm((f) => ({ ...f, kind: "expense" }))}>↗ Expense</button><button type="button" className={form.kind === "income" ? "active income-active" : ""} onClick={() => setForm((f) => ({ ...f, kind: "income" }))}>↙ Income</button></div><label>Description<input autoFocus placeholder="e.g. Groceries, salary..." value={form.title} onChange={(e) => setForm((f) => ({ ...f, title: e.target.value }))} required/></label><div className="form-two"><label>Amount ({data.currency})<input type="number" min="0.01" step="0.01" placeholder="0.00" value={form.amount} onChange={(e) => setForm((f) => ({ ...f, amount: e.target.value }))} required/></label><label>Category<select value={form.category} onChange={(e) => setForm((f) => ({ ...f, category: e.target.value }))}>{categories.map((c) => <option key={c}>{c}</option>)}</select></label></div><div className="form-two"><label>Date<input type="date" value={form.date} onChange={(e) => setForm((f) => ({ ...f, date: e.target.value }))} required/></label><label>{workspace === "Family" ? "Paid by" : "Person"}<input value={form.paidBy} onChange={(e) => setForm((f) => ({ ...f, paidBy: e.target.value }))} required/></label></div><label>Note (optional)<textarea rows={2} placeholder="Add a note..." value={form.note} onChange={(e) => setForm((f) => ({ ...f, note: e.target.value }))}/></label><div className="modal-actions"><button type="button" className="secondary-btn" onClick={() => setShowForm(false)}>Cancel</button><button className="primary-btn">Save transaction</button></div></form></div>}
      {toast && <div className="toast">✓ &nbsp; {toast}</div>}
    </div>
  );
}

function TransactionTable({ transactions, currency, onDelete }: { transactions: Transaction[]; currency: string; onDelete: (id: string) => void }) {
  if (!transactions.length) return <div className="empty-state">No transactions found. Add one to get started.</div>;
  return <div className="table-wrap"><table><thead><tr><th>TRANSACTION</th><th>CATEGORY</th><th>DATE</th><th>PAID BY</th><th className="amount-cell">AMOUNT</th><th/></tr></thead><tbody>{transactions.map((t) => <tr key={t.id}><td><div className="transaction-title"><span className={`transaction-icon ${t.kind}`}>{t.kind === "income" ? "↙" : "↗"}</span><span><b>{t.title}</b><small>{t.note || (t.kind === "income" ? "Money received" : "Payment")}</small></span></div></td><td><span className="category-tag">{t.category}</span></td><td>{new Date(`${t.date}T00:00:00`).toLocaleDateString("en-IN", { day: "2-digit", month: "short", year: "numeric" })}</td><td>{t.paidBy}</td><td className={`amount-cell ${t.kind === "income" ? "income-text" : ""}`}>{t.kind === "income" ? "+" : "−"}{money(t.amount, currency)}</td><td><button className="delete-btn" title="Delete transaction" onClick={() => onDelete(t.id)}>×</button></td></tr>)}</tbody></table></div>;
}
