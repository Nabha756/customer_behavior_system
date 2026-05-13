import { ensureDefaultSession } from "./modules/auth.js";
import { getJSON, postJSON } from "./modules/api-client.js";
import { renderCharts } from "./modules/charts.js";
import { initSocket } from "./modules/socket-client.js";

let token = null;

function renderOverview(data) {
  document.getElementById("totalEvents").textContent = data.total_events ?? 0;
  document.getElementById("totalRevenue").textContent = data.total_revenue ?? 0;
  document.getElementById("conversionRate").textContent = `${data.conversion_rate ?? 0}%`;
  document.getElementById("avgSession").textContent = `${data.avg_session_duration ?? 0} sec`;
}

function renderInsightsAndAlerts(data) {
  const insights = document.getElementById("insightsList");
  insights.innerHTML = (data.insights || []).map((i) => `<div class="bg-slate-900/60 border border-slate-700 rounded p-2">${i}</div>`).join("");

  const alerts = document.getElementById("alertsList");
  alerts.innerHTML = (data.alerts || []).map((a) => `<div class="bg-rose-900/30 border border-rose-700 rounded p-2"><strong>${a.type}</strong>: ${a.message}</div>`).join("");
}

function renderActivities(rows) {
  const tbody = document.getElementById("activityRows");
  if (!rows.length) {
    tbody.innerHTML = `<tr><td class="p-3 text-slate-400" colspan="5">No activities yet.</td></tr>`;
    return;
  }
  tbody.innerHTML = rows
    .map(
      (r) => `<tr>
        <td class="p-2">${r.user_id}</td>
        <td class="p-2"><span class="chip">${r.event_type || r.action}</span></td>
        <td class="p-2">${r.page}</td>
        <td class="p-2">${r.device}</td>
        <td class="p-2">${Number(r.purchase_amount || 0).toFixed(2)}</td>
      </tr>`
    )
    .join("");
}

function pushLiveEvent(event) {
  const feed = document.getElementById("liveFeed");
  const li = document.createElement("li");
  li.className = "bg-slate-900/70 border border-slate-700 rounded p-2 text-sm";
  li.innerHTML = `<span class="text-slate-300">${event.user_id}</span>
    <span class="text-cyan-300">${event.event_type || event.action}</span>
    <span class="text-slate-400">on</span>
    <span class="text-slate-200">${event.page}</span>
    <span class="text-slate-500">(${new Date().toLocaleTimeString()})</span>`;
  feed.prepend(li);
  while (feed.children.length > 30) feed.removeChild(feed.lastChild);
}

async function loadDashboard() {
  const [analytics, activities, segments, revenue] = await Promise.all([
    getJSON("/api/analytics", token),
    getJSON("/api/activities?limit=20", token),
    getJSON("/api/analytics/segments", token),
    getJSON("/api/analytics/revenue", token),
  ]);
  renderOverview(analytics);
  renderInsightsAndAlerts(analytics);
  renderActivities(activities.activities || []);
  renderCharts(analytics, segments, revenue);
}

async function submitPrediction(event) {
  event.preventDefault();
  const formData = new FormData(event.target);
  const payload = {};
  formData.forEach((v, k) => {
    payload[k] = Number(v);
  });
  const result = await postJSON("/api/predict", payload, token);
  document.getElementById("predictionResult").textContent =
    `Segment: ${result.segment_label} | Churn: ${result.predicted_churn} | Probability: ${result.churn_probability} | Risk: ${result.risk_tier}`;
}

async function bootstrap() {
  token = await ensureDefaultSession();
  await loadDashboard();

  initSocket({
    onActivity: (evt) => pushLiveEvent(evt),
    onPresence: (evt) => (document.getElementById("activeUsersCount").textContent = evt.count || 0),
    onRefresh: () => loadDashboard(),
  });

  document.getElementById("predictionForm").addEventListener("submit", submitPrediction);
}

bootstrap().catch((err) => {
  document.getElementById("predictionResult").textContent = `Dashboard bootstrap failed: ${err.message}`;
});
