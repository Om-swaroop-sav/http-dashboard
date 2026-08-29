const timeElement = document.querySelector('#current-time');
const dateElement = document.querySelector('#current-date');
const apiState = document.querySelector('#api-state');

function updateClock() {
  const now = new Date();
  timeElement.textContent = now.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  dateElement.textContent = now.toLocaleDateString([], { weekday: 'long', month: 'long', day: 'numeric', year: 'numeric' });
}

async function loadDashboardData() {
  try {
    const response = await fetch('/api/dashboard-data', { headers: { Accept: 'application/json' } });
    if (!response.ok) throw new Error(`Request failed with status ${response.status}`);
    const data = await response.json();
    document.querySelector('#active-users').textContent = data.active_users;
    document.querySelector('#network-latency').textContent = data.network_latency;
    document.querySelector('#request-count').textContent = data.request_count;
    apiState.textContent = `Updated ${new Date(data.server_time).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}`;
  } catch (error) {
    apiState.textContent = 'Dashboard service unavailable';
    document.querySelectorAll('.stat-card strong').forEach((element) => {
      if (element.textContent === '--') element.textContent = 'N/A';
    });
  }
}

updateClock();
setInterval(updateClock, 1000);
loadDashboardData();
