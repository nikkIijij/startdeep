const API = "";

// Tab navigation
document.querySelectorAll(".tab").forEach((tab) => {
  tab.addEventListener("click", () => {
    const target = tab.dataset.tab;
    document.querySelectorAll(".tab").forEach((t) => {
      t.classList.toggle("active", t === tab);
      t.setAttribute("aria-selected", t === tab);
    });
    document.querySelectorAll(".panel").forEach((panel) => {
      const isActive = panel.id === `panel-${target}`;
      panel.classList.toggle("active", isActive);
      panel.hidden = !isActive;
    });
  });
});

// Chat
const chatForm = document.getElementById("chat-form");
const chatInput = document.getElementById("chat-input");
const chatMessages = document.getElementById("chat-messages");
const sendBtn = document.getElementById("send-btn");
const languageSelect = document.getElementById("language");

function appendMessage(role, content, sources = []) {
  const div = document.createElement("div");
  div.className = `message ${role}`;

  const avatar = document.createElement("div");
  avatar.className = "avatar";
  avatar.textContent = role === "user" ? "You" : "AI";

  const bubble = document.createElement("div");
  bubble.className = "bubble";

  const paragraphs = content.split("\n\n");
  paragraphs.forEach((p) => {
    const el = document.createElement("p");
    el.innerHTML = formatMarkdown(p);
    bubble.appendChild(el);
  });

  if (sources.length > 0) {
    const src = document.createElement("div");
    src.className = "sources";
    src.textContent = `Sources: ${sources.join(", ")}`;
    bubble.appendChild(src);
  }

  div.appendChild(avatar);
  div.appendChild(bubble);
  chatMessages.appendChild(div);
  chatMessages.scrollTop = chatMessages.scrollHeight;
}

function formatMarkdown(text) {
  return text
    .replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>")
    .replace(/\*(.+?)\*/g, "<em>$1</em>")
    .replace(/^- (.+)$/gm, "• $1")
    .replace(/_(.+?)_/g, "<em>$1</em>");
}

function showTyping() {
  const div = document.createElement("div");
  div.className = "message assistant";
  div.id = "typing-indicator";
  div.innerHTML = `
    <div class="avatar">AI</div>
    <div class="bubble">
      <div class="typing"><span></span><span></span><span></span></div>
    </div>`;
  chatMessages.appendChild(div);
  chatMessages.scrollTop = chatMessages.scrollHeight;
}

function hideTyping() {
  document.getElementById("typing-indicator")?.remove();
}

async function sendMessage(message) {
  if (!message.trim()) return;

  appendMessage("user", message);
  chatInput.value = "";
  sendBtn.disabled = true;
  showTyping();

  try {
    const res = await fetch(`${API}/api/chat`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        message,
        language: languageSelect.value,
      }),
    });

    if (!res.ok) throw new Error("Request failed");
    const data = await res.json();
    hideTyping();
    appendMessage("assistant", data.response, data.sources);

    if (data.checklist?.length) {
      updateChecklistFromChat(data.checklist);
    }
  } catch {
    hideTyping();
    appendMessage(
      "assistant",
      "Sorry, I couldn't process your request. Please ensure the server is running and try again."
    );
  } finally {
    sendBtn.disabled = false;
    chatInput.focus();
  }
}

chatForm.addEventListener("submit", (e) => {
  e.preventDefault();
  sendMessage(chatInput.value);
});

document.querySelectorAll(".suggestion").forEach((btn) => {
  btn.addEventListener("click", () => {
    sendMessage(btn.dataset.question);
  });
});

// Risk Score
const riskForm = document.getElementById("risk-form");
const riskResult = document.getElementById("risk-result");

riskForm.addEventListener("submit", async (e) => {
  e.preventDefault();

  const payload = {
    area_name: document.getElementById("area-name").value,
    distance_from_river: document.getElementById("distance").value,
    rainfall_level: document.getElementById("rainfall").value,
    drainage_condition: document.getElementById("drainage").value,
    elevation: document.getElementById("elevation").value,
  };

  try {
    const res = await fetch(`${API}/api/risk-score`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    if (!res.ok) throw new Error("Request failed");
    const data = await res.json();
    displayRiskResult(data);
  } catch {
    alert("Could not calculate risk score. Is the server running?");
  }
});

function displayRiskResult(data) {
  riskResult.classList.remove("hidden");
  document.getElementById("score-value").textContent = data.score;
  document.getElementById("result-area").textContent = data.area_name;

  const badge = document.getElementById("risk-level");
  badge.textContent = `Risk Level: ${data.risk_level}`;
  badge.className = `risk-badge ${data.risk_level.toLowerCase()}`;

  const circle = document.getElementById("score-circle");
  const colors = { High: "#ef4444", Moderate: "#f59e0b", Low: "#22c55e" };
  circle.style.borderColor = colors[data.risk_level] || "#3b82f6";

  const factorsEl = document.getElementById("risk-factors");
  factorsEl.innerHTML = Object.entries(data.factors)
    .map(
      ([key, val]) =>
        `<div class="factor-item"><span>${key}</span><span>${val}</span></div>`
    )
    .join("");

  const recsEl = document.getElementById("risk-recommendations");
  recsEl.innerHTML = data.recommendations
    .map((r) => `<li>${r}</li>`)
    .join("");
}

// Checklist
const CHECKLIST_KEY = "flood_checklist_state";
let checklistItems = [];

async function loadChecklist() {
  try {
    const res = await fetch(`${API}/api/checklist`);
    const data = await res.json();
    checklistItems = data.items || [];
  } catch {
    checklistItems = [
      "Store at least 3 days of drinking water",
      "Pack essential medicines and first-aid supplies",
      "Secure identification documents in waterproof bags",
      "Save emergency contacts including local disaster helpline",
      "Prepare a torch, power bank, and battery-operated radio",
      "Identify evacuation routes to higher ground",
      "Monitor IMD weather alerts and local authority warnings",
    ];
  }

  const saved = JSON.parse(localStorage.getItem(CHECKLIST_KEY) || "{}");
  renderChecklist(saved);
}

function renderChecklist(saved) {
  const list = document.getElementById("checklist-items");
  list.innerHTML = "";

  checklistItems.forEach((item, i) => {
    const li = document.createElement("li");
    const checked = saved[i] || false;
    if (checked) li.classList.add("done");

    li.innerHTML = `
      <input type="checkbox" ${checked ? "checked" : ""} id="check-${i}" />
      <span class="item-text">${item}</span>`;

    li.addEventListener("click", (e) => {
      if (e.target.tagName === "INPUT") return;
      const cb = li.querySelector("input");
      cb.checked = !cb.checked;
      toggleItem(i, cb.checked, li);
    });

    li.querySelector("input").addEventListener("change", (e) => {
      toggleItem(i, e.target.checked, li);
    });

    list.appendChild(li);
  });

  updateProgress(saved);
}

function toggleItem(index, checked, li) {
  li.classList.toggle("done", checked);
  const saved = JSON.parse(localStorage.getItem(CHECKLIST_KEY) || "{}");
  saved[index] = checked;
  localStorage.setItem(CHECKLIST_KEY, JSON.stringify(saved));
  updateProgress(saved);
}

function updateProgress(saved) {
  const total = checklistItems.length;
  const done = Object.values(saved).filter(Boolean).length;
  const pct = total ? Math.round((done / total) * 100) : 0;
  document.getElementById("progress-fill").style.width = `${pct}%`;
  document.getElementById("progress-text").textContent =
    `${done} of ${total} completed (${pct}%)`;
}

function updateChecklistFromChat(items) {
  const saved = JSON.parse(localStorage.getItem(CHECKLIST_KEY) || "{}");
  items.forEach((item) => {
    if (!checklistItems.includes(item)) {
      checklistItems.push(item);
    }
  });
  renderChecklist(saved);
}

document.getElementById("reset-checklist").addEventListener("click", () => {
  localStorage.removeItem(CHECKLIST_KEY);
  renderChecklist({});
});

loadChecklist();
