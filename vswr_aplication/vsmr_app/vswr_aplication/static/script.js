console.log("Script.js loaded");

// Helper function to update DOM elements
function updateValue(elementId, newValue) {
  const element = document.getElementById(elementId);
  if (!element) {
    console.error(`Element '${elementId}' not found in DOM`);
    return;
  }
  console.log(`Updating ${elementId} to: ${newValue}`);
  element.textContent = newValue;
}

// Function to fetch and display latest data
function fetchData() {
  console.log("Fetching /get-data...");
  fetch('/get-data')
    .then(response => {
      console.log(`Response status: ${response.status}`);
      if (!response.ok) throw new Error(`HTTP error: ${response.status}`);
      return response.json();
    })
    .then(data => {
      console.log("Received data:", data);
      if (data.error) {
        console.error("API error:", data.error);
        return;
      }
      updateValue('timestamp', data.timestamp || '--');
      updateValue('temperature', data.temperature ? data.temperature.toFixed(2) : '--');
      updateValue('humidity', data.humidity ? data.humidity.toFixed(2) : '--');
      updateValue('soil_moisture', data.soil_moisture ? data.soil_moisture.toFixed(2) : '--');
      updateValue('vswr', data.vswr ? data.vswr.toFixed(2) : '--');
      updateValue('status', data.status || '--');

      const indicator = document.getElementById('statusIndicator');
      if (indicator) {
        console.log(`Setting status indicator to ${data.status}`);
        indicator.style.backgroundColor = data.status === "Faulty" ? "red" : "green";
        indicator.classList.toggle("blinking", data.status === "Faulty");
      } else {
        console.error("Status indicator not found");
      }
    })
    .catch(error => console.error("Fetch error:", error));
}

// Function to fetch and display history
function fetchHistory() {
  console.log("Fetching /get-history...");
  fetch('/get-history')
    .then(response => {
      console.log(`Response status: ${response.status}`);
      if (!response.ok) throw new Error(`HTTP error: ${response.status}`);
      return response.json();
    })
    .then(data => {
      console.log("Received history data:", data);
      if (data.error) {
        console.error("API error:", data.error);
        return;
      }
      const historyTable = document.getElementById("historyTableBody");
      if (!historyTable) {
        console.error("History table body not found");
        return;
      }
      historyTable.innerHTML = "";
      data.forEach(record => {
        console.log("Adding history row:", record);
        const row = document.createElement("tr");
        row.innerHTML = `
          <td>${record.timestamp || '--'}</td>
          <td>${record.temperature ? record.temperature.toFixed(2) : '--'} °C</td>
          <td>${record.humidity ? record.humidity.toFixed(2) : '--'} %</td>
          <td>${record.soil_moisture ? record.soil_moisture.toFixed(2) : '--'} %</td>
          <td>${record.vswr ? record.vswr.toFixed(2) : '--'}</td>
          <td>${record.status || '--'}</td>
        `;
        historyTable.appendChild(row);
      });
    })
    .catch(error => console.error("Fetch error:", error));
}

// Function to refresh the graph
function refreshGraph() {
  console.log("Refreshing graph...");
  const graph = document.getElementById('vswrGraph');
  if (graph) {
    const newSrc = `/get-vswr-graph?${new Date().getTime()}`;
    graph.src = newSrc;
    console.log(`Graph src set to: ${newSrc}`);
  } else {
    console.error("Graph element not found");
  }
}

// Initial setup
document.addEventListener("DOMContentLoaded", () => {
  console.log("DOM fully loaded, starting fetches...");
  fetchData();
  fetchHistory();
  refreshGraph();
});

// Set intervals
setInterval(fetchData, 5000);    // Every 5 seconds
setInterval(fetchHistory, 10000); // Every 10 seconds
setInterval(refreshGraph, 5000);  // Every 5 seconds