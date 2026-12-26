const DEMO_API_KEY = "minigateway-demo-key";

function getGatewayBase() {
  const host = window.location.hostname;
  if (host.startsWith("5000-")) {
    return `${window.location.protocol}//${host.replace(/^5000-/, "8000-")}`;
  }
  if (host === "localhost" || host === "127.0.0.1") return "http://localhost:8000";
  return `${window.location.protocol}//${host}:8000`;
}
const GATEWAY_BASE = getGatewayBase();
const titles = {
  dashboard: ["Dashboard", "Understand how clients, gateways and API servers work together."],
  apis: ["API Explorer", "Explore the REST endpoints exposed through Kong."],
  customers: ["Customers", "Sample customer records served by the API."],
  accounts: ["Accounts", "Sample bank accounts and their customer relationships."],
  transactions: ["Transactions", "Inspect transaction history and simulate a transfer."],
  playground: ["API Playground", "Send HTTP requests through Kong and inspect JSON responses."],
  gateway: ["Gateway Management", "Review the Kong Gateway policies used in this lab."],
  health: ["System Health", "Check API Server, Gateway and database connectivity."]
};
const endpoints = [
  ["GET", "/api/health", "API and database health"],
  ["GET", "/api/customers", "List customers"],
  ["GET", "/api/accounts", "List accounts"],
  ["GET", "/api/accounts/AC001/balance", "Get account balance"],
  ["GET", "/api/transactions/AC001", "Transaction history"],
  ["POST", "/api/transfer", "Simulate account transfer"]
];
let customersData = [], accountsData = [];
let requestCounter = 0;

function el(id) { return document.getElementById(id); }
function money(value) { return new Intl.NumberFormat("id-ID", {style: "currency", currency: "IDR", maximumFractionDigits: 0}).format(value || 0); }
function safe(value) { return String(value ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c])); }
function setPill(node, label, state) { node.textContent = label; node.className = `pill ${state}`; }
function toast(message) { const node = el("toast"); node.textContent = message; node.classList.add("show"); setTimeout(() => node.classList.remove("show"), 2200); }

async function apiRequest(path, options = {}) {
  const response = await fetch(`${GATEWAY_BASE}${path}`, {
    ...options,
    headers: {"apikey": DEMO_API_KEY, "Accept": "application/json", ...(options.body ? {"Content-Type": "application/json"} : {}), ...(options.headers || {})}
  });
  requestCounter++;
  const text = await response.text();
  let data;
  try { data = text ? JSON.parse(text) : {}; } catch { data = {raw: text}; }
  return {ok: response.ok, status: response.status, data, headers: response.headers};
}

function showPage(name) {
  document.querySelectorAll(".page").forEach(page => page.classList.toggle("active", page.id === `page-${name}`));
  document.querySelectorAll(".nav-link").forEach(button => button.classList.toggle("active", button.dataset.page === name));
  el("page-title").textContent = titles[name][0];
  el("page-subtitle").textContent = titles[name][1];
  if (name === "customers") loadCustomers();
  if (name === "accounts") loadAccounts();
  if (name === "transactions") { loadAccounts().then(loadTransactions); }
  if (name === "health") refreshHealth();
}
document.querySelectorAll(".nav-link").forEach(button => button.addEventListener("click", () => showPage(button.dataset.page)));

function renderTable(headers, rows) {
  if (!rows.length) return '<div class="empty">No records found.</div>';
  return `<div class="table-wrap"><table><thead><tr>${headers.map(h => `<th>${h}</th>`).join("")}</tr></thead><tbody>${rows.join("")}</tbody></table></div>`;
}
function renderEndpoints() {
  el("endpoint-summary").innerHTML = endpoints.map(([method, path, description]) => `<div class="endpoint-item"><span class="method ${method.toLowerCase()}">${method}</span><div><code>${path}</code><div class="muted">${description}</div></div></div>`).join("");
  el("api-table").innerHTML = renderTable(["Method", "Endpoint", "Description"], endpoints.map(([m,p,d]) => `<tr><td><span class="method ${m.toLowerCase()}">${m}</span></td><td><code>${p}</code></td><td>${d}</td></tr>`));
}
async function loadCustomers() {
  try {
    const result = await apiRequest("/api/customers");
    if (!result.ok) throw new Error(result.data.message || `HTTP ${result.status}`);
    customersData = result.data.data;
    el("customer-count").textContent = result.data.count;
    const query = (el("customer-search").value || "").toLowerCase();
    const filtered = customersData.filter(c => `${c.customer_id} ${c.name} ${c.email}`.toLowerCase().includes(query));
    el("customers-table").innerHTML = renderTable(["Customer ID", "Name", "Email", "Phone", "City", "Status"], filtered.map(c => `<tr><td><strong>${safe(c.customer_id)}</strong></td><td>${safe(c.name)}</td><td>${safe(c.email)}</td><td>${safe(c.phone)}</td><td>${safe(c.address)}</td><td><span class="status-active">${safe(c.status)}</span></td></tr>`));
  } catch (error) { el("customers-table").innerHTML = `<div class="empty">Unable to load customers: ${safe(error.message)}</div>`; }
}
el("customer-search").addEventListener("input", loadCustomers);

async function loadAccounts() {
  try {
    const result = await apiRequest("/api/accounts");
    if (!result.ok) throw new Error(result.data.message || `HTTP ${result.status}`);
    accountsData = result.data.data;
    el("account-count").textContent = result.data.count;
    el("accounts-table").innerHTML = renderTable(["Account ID", "Customer", "Account number", "Type", "Balance", "Status"], accountsData.map(a => `<tr><td><strong>${safe(a.account_id)}</strong></td><td>${safe(a.customer_name)} (${safe(a.customer_id)})</td><td>${safe(a.account_number)}</td><td>${safe(a.account_type)}</td><td>${money(a.balance)}</td><td><span class="status-active">${safe(a.status)}</span></td></tr>`));
    const options = accountsData.map(a => `<option value="${safe(a.account_id)}">${safe(a.account_id)} · ${safe(a.customer_name)} · ${money(a.balance)}</option>`).join("");
    ["transaction-account", "from-account", "to-account"].forEach(id => { const select = el(id); const old = select.value; select.innerHTML = options; if (old) select.value = old; });
    if (el("to-account").value === el("from-account").value && accountsData.length > 1) el("to-account").selectedIndex = 1;
  } catch (error) { el("accounts-table").innerHTML = `<div class="empty">Unable to load accounts: ${safe(error.message)}</div>`; }
}

async function loadTransactions() {
  const accountId = el("transaction-account").value || "AC001";
  try {
    const result = await apiRequest(`/api/transactions/${encodeURIComponent(accountId)}`);
    if (!result.ok) throw new Error(result.data.message || `HTTP ${result.status}`);
    el("transaction-count").textContent = "30+";
    el("transactions-table").innerHTML = renderTable(["Transaction ID", "From", "To", "Amount", "Type", "Status", "Date"], result.data.data.map(t => `<tr><td><strong>${safe(t.transaction_id)}</strong></td><td>${safe(t.from_account_id)}</td><td>${safe(t.to_account_id)}</td><td>${money(t.amount)}</td><td>${safe(t.transaction_type)}</td><td><span class="${t.status === "success" ? "status-success" : "status-failed"}">${safe(t.status)}</span></td><td>${safe(t.created_at)}</td></tr>`));
  } catch (error) { el("transactions-table").innerHTML = `<div class="empty">Unable to load transactions: ${safe(error.message)}</div>`; }
}
el("transaction-account").addEventListener("change", loadTransactions);

async function refreshHealth() {
  try {
    const result = await apiRequest("/api/health");
    setPill(el("api-status"), result.ok ? "API Server: Online" : "API Server: Error", result.ok ? "success" : "danger");
    setPill(el("health-api"), result.ok ? "Online" : "Error", result.ok ? "success" : "danger");
    setPill(el("health-db"), result.data.database === "connected" ? "Connected" : "Unavailable", result.data.database === "connected" ? "success" : "danger");
    setPill(el("kong-status"), "Kong: Online", "success");
    setPill(el("gateway-page-status"), "Proxy responding", "success");
    setPill(el("health-kong"), "Online", "success");
  } catch (error) {
    ["api-status", "health-api", "health-db"].forEach(id => setPill(el(id), "Unavailable", "danger"));
    ["kong-status", "gateway-page-status", "health-kong"].forEach(id => setPill(el(id), "Unavailable", "danger"));
  }
}

el("transfer-form").addEventListener("submit", async event => {
  event.preventDefault();
  const from = el("from-account").value, to = el("to-account").value;
  const amount = Number(el("transfer-amount").value);
  const resultBox = el("transfer-result");
  resultBox.classList.remove("hidden");
  if (from === to) { resultBox.textContent = "Choose two different accounts."; return; }
  try {
    const result = await apiRequest("/api/transfer", {method: "POST", body: JSON.stringify({from_account_id: from, to_account_id: to, amount})});
    resultBox.textContent = result.ok ? `Transfer successful · ${result.data.transaction_id} · ${money(amount)}` : `Transfer rejected · ${result.data.message}`;
    if (result.ok) { await loadAccounts(); await loadTransactions(); toast("Transfer completed in the demo database"); }
  } catch (error) { resultBox.textContent = `Request failed: ${error.message}`; }
});

el("playground-form").addEventListener("submit", async event => {
  event.preventDefault();
  const method = el("request-method").value;
  const path = el("request-path").value.trim();
  const output = el("response-output");
  if (!path.startsWith("/api/")) { output.textContent = "Use an API path beginning with /api/."; return; }
  output.textContent = "Sending request...";
  try {
    const options = {method};
    if (method === "POST") { options.body = el("request-body").value; }
    const result = await apiRequest(path, options);
    el("response-status").textContent = `HTTP ${result.status}`;
    el("response-status").className = `pill ${result.ok ? "success" : "danger"}`;
    output.textContent = JSON.stringify(result.data, null, 2);
  } catch (error) {
    el("response-status").textContent = "Request failed";
    el("response-status").className = "pill danger";
    output.textContent = `${error.message}\n\nCheck that Kong is running and the Gateway URL is correct.`;
  }
});

el("copy-key").addEventListener("click", async () => {
  try { await navigator.clipboard.writeText(DEMO_API_KEY); toast("Demo API key copied"); }
  catch { toast("Copy unavailable in this browser"); }
});
el("refresh-health").addEventListener("click", refreshHealth);

renderEndpoints();
(async function startDashboard() {
  await refreshHealth();
  await Promise.all([loadCustomers(), loadAccounts()]);
  el("transaction-count").textContent = "30";
})();
