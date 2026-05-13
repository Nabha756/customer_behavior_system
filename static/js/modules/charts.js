const chartStore = {};

function upsertChart(id, config) {
  if (chartStore[id]) chartStore[id].destroy();
  chartStore[id] = new Chart(document.getElementById(id), config);
}

export function renderCharts(analytics, segments, revenue) {
  upsertChart("engagementChart", {
    type: "line",
    data: {
      labels: Object.keys(analytics.engagement_hourly || {}),
      datasets: [{ label: "Events", data: Object.values(analytics.engagement_hourly || {}), borderColor: "#60a5fa", tension: 0.35 }],
    },
    options: { plugins: { legend: { labels: { color: "#e2e8f0" } } }, scales: { x: { ticks: { color: "#94a3b8" } }, y: { ticks: { color: "#94a3b8" } } } },
  });

  upsertChart("deviceChart", {
    type: "doughnut",
    data: {
      labels: Object.keys(analytics.device_distribution || {}),
      datasets: [{ data: Object.values(analytics.device_distribution || {}), backgroundColor: ["#3b82f6", "#8b5cf6", "#06b6d4"] }],
    },
    options: { plugins: { legend: { labels: { color: "#e2e8f0" } } } },
  });

  upsertChart("segmentChart", {
    type: "bar",
    data: {
      labels: (segments.segments || []).map((s) => s.segment),
      datasets: [{ label: "Users", data: (segments.segments || []).map((s) => s.count), backgroundColor: "#22d3ee" }],
    },
    options: { plugins: { legend: { labels: { color: "#e2e8f0" } } }, scales: { x: { ticks: { color: "#94a3b8" } }, y: { ticks: { color: "#94a3b8" } } } },
  });

  upsertChart("revenueChart", {
    type: "line",
    data: {
      labels: (revenue.revenue_timeline || []).map((d) => d._id),
      datasets: [{ label: "Revenue", data: (revenue.revenue_timeline || []).map((d) => d.revenue), borderColor: "#4ade80", tension: 0.3 }],
    },
    options: { plugins: { legend: { labels: { color: "#e2e8f0" } } }, scales: { x: { ticks: { color: "#94a3b8" } }, y: { ticks: { color: "#94a3b8" } } } },
  });

  upsertChart("funnelChart", {
    type: "bar",
    data: {
      labels: Object.keys(analytics.funnel?.stages || {}),
      datasets: [{ label: "Stage Count", data: Object.values(analytics.funnel?.stages || {}), backgroundColor: "#f59e0b" }],
    },
    options: { plugins: { legend: { labels: { color: "#e2e8f0" } } }, scales: { x: { ticks: { color: "#94a3b8" } }, y: { ticks: { color: "#94a3b8" } } } },
  });
}
