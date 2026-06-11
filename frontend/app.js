const apiStatus = document.getElementById("api-status");
const dbStatus = document.getElementById("db-status");
const rowCount = document.getElementById("row-count");

const podName = document.getElementById("pod-name");
const instanceId = document.getElementById("instance-id");
const nodeName = document.getElementById("node-name");
const cloudInfo = document.getElementById("cloud-info");
const databaseWrite = document.getElementById("database-write");
const requestsTableBody = document.getElementById("requests-table-body");

const sendRequestBtn = document.getElementById("send-request-btn");
const refreshBtn = document.getElementById("refresh-btn");
const clearBtn = document.getElementById("clear-btn");

function setBadge(element, text, state = "") {
  element.textContent = text;
  element.className = `badge ${state}`.trim();
}

function formatDate(value) {
  const date = new Date(value);
  return date.toLocaleString();
}

function shortId(value) {
  if (!value) return "—";
  return value.length > 12 ? `${value.slice(0, 8)}…` : value;
}

async function checkDbHealth() {
  try {
    const response = await fetch("/api/db-health");
    const data = await response.json();

    if (data.status === "ok") {
      setBadge(dbStatus, "db ok", "ok");
    } else {
      setBadge(dbStatus, "db error", "error");
    }
  } catch (error) {
    setBadge(dbStatus, "db error", "error");
  }
}

async function sendRequest() {
  setBadge(apiStatus, "loading", "loading");
  sendRequestBtn.disabled = true;

  try {
    const response = await fetch("/api/whoami");
    const data = await response.json();

    podName.textContent = data.pod_name;
    instanceId.textContent = data.app_instance_id;
    nodeName.textContent = data.node_name;
    cloudInfo.textContent = `${data.cloud_provider} / ${data.cloud_region}`;
    databaseWrite.textContent = data.database_write_status;

    setBadge(apiStatus, "ok", "ok");
    await loadRequests();
  } catch (error) {
    setBadge(apiStatus, "error", "error");
    console.error(error);
  } finally {
    sendRequestBtn.disabled = false;
  }
}

async function loadRequests() {
  try {
    const response = await fetch("/api/requests?limit=30");
    const rows = await response.json();

    rowCount.textContent = `${rows.length} rows`;

    if (!rows.length) {
      requestsTableBody.innerHTML = `<tr><td colspan="6" class="empty">No requests yet.</td></tr>`;
      return;
    }

    requestsTableBody.innerHTML = rows
      .map(
        (row) => `
          <tr>
            <td>${row.id}</td>
            <td>${formatDate(row.created_at)}</td>
            <td><code>${row.pod_name}</code></td>
            <td title="${row.app_instance_id}"><code>${shortId(row.app_instance_id)}</code></td>
            <td>${row.cloud_provider}<br /><span class="muted small">${row.cloud_region}</span></td>
            <td>${row.node_name}</td>
          </tr>
        `,
      )
      .join("");
  } catch (error) {
    requestsTableBody.innerHTML = `<tr><td colspan="6" class="empty">Could not load requests.</td></tr>`;
    console.error(error);
  }
}

async function clearRequests() {
  clearBtn.disabled = true;

  try {
    await fetch("/api/requests", { method: "DELETE" });
    await loadRequests();
  } catch (error) {
    console.error(error);
  } finally {
    clearBtn.disabled = false;
  }
}

sendRequestBtn.addEventListener("click", sendRequest);
refreshBtn.addEventListener("click", loadRequests);
clearBtn.addEventListener("click", clearRequests);

checkDbHealth();
loadRequests();
