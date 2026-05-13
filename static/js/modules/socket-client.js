export function initSocket({ onActivity, onPresence, onRefresh }) {
  const token = localStorage.getItem("access_token");
  const socket = io("/live", {
    auth: token ? { Authorization: `Bearer ${token}` } : {},
  });

  socket.on("connect", () => {
    setInterval(() => {
      socket.emit("heartbeat", { user_id: localStorage.getItem("user_email") || "anonymous" });
    }, 30000);
  });

  socket.on("activity:new", (event) => onActivity(event));
  socket.on("presence:update", (event) => onPresence(event));
  socket.on("dashboard:refresh", () => onRefresh());
  return socket;
}
