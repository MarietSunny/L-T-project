const FIELDS = ["income", "spend", "purchases"];
const COLORS = { "Budget": "#4a3aa7", "Deal Seekers": "#eb6834", "Loyal Regulars": "#1baf7a", "Premium": "#2a78d6" };
const PALETTE = Object.values(COLORS);
const $ = id => document.getElementById(id);
let current = null; // the last customer that was predicted

// Keep each number box and its slider in step
FIELDS.forEach(f => {
  $(f).addEventListener("input", () => { $(f + "-slider").value = $(f).value; });
  $(f + "-slider").addEventListener("input", () => { $(f).value = $(f + "-slider").value; });
});

async function findSegment() {
  const customer = Object.fromEntries(FIELDS.map(f => [f, $(f).value]));
  $("error").hidden = true;
  try {
    const response = await fetch("/predict", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(customer)
    });
    const result = await response.json();
    if (!response.ok) throw new Error(result.error);
    showResult(result);
    current = customer;
    drawChart();
  } catch (e) {
    $("error").textContent = e instanceof TypeError || e instanceof SyntaxError
      ? "Could not reach the server. Please try again." : e.message;
    $("error").hidden = false;
  }
}

function showResult(r) {
  document.documentElement.style.setProperty("--seg", COLORS[r.segment]);
  $("name").textContent = r.segment;
  $("cluster-pill").textContent = `Cluster ${r.cluster}`;
  $("about").textContent = `${r.customer_share}% of customers are in this segment, and they account for ${r.spend_share}% of spending.`;
  $("distance").textContent = `${r.distance.toFixed(3)} (assigned to Cluster ${r.cluster})`;
  $("goal").textContent = r.goal;
  $("action").textContent = r.action;
  document.querySelectorAll("#rows tr").forEach(row => row.classList.toggle("on", row.dataset.segment === r.segment));
  renderClusterEval(r.clusters || []);
}

function renderClusterEval(clusters) {
  const tbody = $("cluster-eval");
  if (!tbody) return;
  const maxDist = Math.max(...clusters.map(c => c.distance), 1);
  const segOrder = Object.keys(COLORS);
  tbody.innerHTML = clusters.map(c => {
    const colorIdx = segOrder.indexOf(c.name);
    const pct = Math.max(8, Math.round((1 - c.distance / (maxDist * 1.15)) * 100));
    const badge = c.assigned ? `<span class="assigned-tag">Assigned</span>` : "";
    return `<tr class="${c.assigned ? "on" : ""}">` +
      `<td>Cluster ${c.cluster} ${badge}</td>` +
      `<td><span class="dot c${colorIdx}"></span>${c.name}</td>` +
      `<td>${c.distance.toFixed(3)}</td>` +
      `<td><div class="bar-track" aria-hidden="true"><div class="bar-fill c${colorIdx}" style="width:${pct}%"></div></div></td>` +
      `<td>${c.avg_income.toLocaleString("en-US")}</td>` +
      `<td>${c.avg_spend.toLocaleString("en-US")}</td>` +
      `<td>${c.avg_purchases}</td>` +
      `</tr>`;
  }).join("");
}

function drawChart() {
  const canvas = $("plot"), ratio = devicePixelRatio || 1, W = canvas.clientWidth, H = canvas.clientHeight;
  canvas.width = W * ratio; canvas.height = H * ratio;
  const g = canvas.getContext("2d");
  g.scale(ratio, ratio);
  g.font = "13px system-ui, sans-serif";
  const left = 50, bottom = 44, top = 10, right = 14;
  const X = v => left + v / 170000 * (W - left - right);
  const Y = v => H - bottom - v / 2600 * (H - bottom - top);

  g.fillStyle = "#5d5d68"; g.strokeStyle = "#e7e7ec"; g.textAlign = "right";
  for (let v = 0; v <= 2500; v += 500) {
    g.beginPath(); g.moveTo(left, Y(v)); g.lineTo(W - right, Y(v)); g.stroke();
    g.fillText(v.toLocaleString("en-US"), left - 7, Y(v) + 4);
  }
  g.textAlign = "center";
  for (let v = 0; v <= 150000; v += 50000) g.fillText(v / 1000 + "k", X(v), H - bottom + 18);
  g.fillText("Yearly income", (left + W - right) / 2, H - 5);

  g.globalAlpha = 0.55;
  for (const [income, spend, segment] of POINTS) {
    g.fillStyle = PALETTE[segment];
    g.beginPath(); g.arc(X(income), Y(spend), 3.2, 0, 7); g.fill();
  }
  g.globalAlpha = 1;
  if (!current) return;
  const a = X(current.income), b = Y(current.spend);
  for (const [width, color] of [[8, "#fff"], [4, "#111"]]) { // white outline, then black cross
    g.lineWidth = width; g.strokeStyle = color;
    g.beginPath(); g.moveTo(a - 8, b - 8); g.lineTo(a + 8, b + 8); g.moveTo(a + 8, b - 8); g.lineTo(a - 8, b + 8); g.stroke();
  }
}

$("form").addEventListener("submit", e => { e.preventDefault(); findSegment(); });
addEventListener("resize", drawChart);
drawChart();
findSegment();
