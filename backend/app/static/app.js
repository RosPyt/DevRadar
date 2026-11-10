const form = document.querySelector("#search-form");
const input = document.querySelector("#username-input");
const button = document.querySelector("#analyze-button");
const errorBox = document.querySelector("#error-message");
const results = document.querySelector("#results");
const historyList = document.querySelector("#history-list");

function showError(message) {
  errorBox.textContent = message;
  errorBox.hidden = false;
}
function setLoading(isLoading) {
  button.disabled = isLoading;
  button.querySelector("span:first-child").textContent = isLoading ? "Analyzing..." : "Analyze profile";
}
function setSignal(name, count, total) {
  const safeTotal = Math.max(total, 1);
  document.querySelector(`#${name}-count`).textContent = `${count} / ${total}`;
  document.querySelector(`#${name}-meter`).style.width = `${Math.min(100, (count / safeTotal) * 100)}%`;
}
function renderAnalysis(data) {
  const total = data.public_repositories;
  document.querySelector("#avatar").src = data.avatar_url;
  document.querySelector("#profile-name").textContent = data.name || data.username;
  const profileLink = document.querySelector("#profile-username");
  profileLink.textContent = `@${data.username} ↗`;
  profileLink.href = data.profile_url;
  document.querySelector("#repo-count").textContent = total.toLocaleString();
  document.querySelector("#follower-count").textContent = data.followers.toLocaleString();
  document.querySelector("#score-value").textContent = data.score;
  document.querySelector("#score-ring").style.setProperty("--progress", `${data.score * 3.6}deg`);
  document.querySelector("#grade-pill").textContent = data.grade;
  document.querySelector("#score-title").textContent = data.score >= 85 ? "Strong portfolio signals" : data.score >= 65 ? "A solid foundation" : "Room to grow";
  document.querySelector("#score-summary").textContent = data.score >= 85 ? "Your repository metadata is in great shape. Keep documentation and code quality moving forward." : "A few small improvements can make your projects easier to discover and understand.";
  setSignal("description", data.signals.has_description, total);
  setSignal("license", data.signals.has_license, total);
  setSignal("topics", data.signals.has_topics, total);
  const list = document.querySelector("#recommendation-list");
  list.replaceChildren();
  data.recommendations.forEach((recommendation, index) => {
    const item = document.createElement("div");
    item.className = "recommendation";
    const number = document.createElement("span");
    number.className = "recommendation-number";
    number.textContent = String(index + 1).padStart(2, "0");
    const text = document.createElement("span");
    text.textContent = recommendation;
    item.append(number, text);
    list.append(item);
  });
  document.querySelector("#report-date").textContent = new Date().toLocaleString();
  results.hidden = false;
  results.scrollIntoView({ behavior: "smooth", block: "start" });
}
async function analyze(username) {
  errorBox.hidden = true;
  setLoading(true);
  try {
    const response = await fetch(`/api/analyze/${encodeURIComponent(username)}`);
    const payload = await response.json();
    if (!response.ok) throw new Error(payload.detail || "Analysis failed. Please try again.");
    renderAnalysis(payload);
    await loadHistory();
  } catch (error) {
    showError(error.message || "Something went wrong. Please try again.");
  } finally {
    setLoading(false);
  }
}
function renderHistory(items) {
  historyList.replaceChildren();
  if (!items.length) {
    const empty = document.createElement("div");
    empty.className = "empty-state";
    empty.textContent = "No analyses yet. Search a GitHub username to get started.";
    historyList.append(empty);
    return;
  }
  items.forEach((item) => {
    const row = document.createElement("div");
    row.className = "history-item";
    const user = document.createElement("div");
    user.className = "history-user";
    const avatar = document.createElement("img");
    avatar.className = "history-avatar";
    avatar.src = item.avatar_url;
    avatar.alt = "";
    const details = document.createElement("div");
    const name = document.createElement("strong");
    name.textContent = item.name || item.username;
    const date = document.createElement("span");
    date.textContent = new Date(item.created_at.replace(" ", "T") + "Z").toLocaleString();
    details.append(name, date);
    user.append(avatar, details);
    const score = document.createElement("span");
    score.className = "history-score";
    score.textContent = `${item.score}/100`;
    row.append(user, score);
    row.addEventListener("click", () => { input.value = item.username; analyze(item.username); });
    row.style.cursor = "pointer";
    row.title = "Analyze this profile again";
    historyList.append(row);
  });
}
async function loadHistory() {
  try {
    const response = await fetch("/api/history?limit=8");
    if (!response.ok) throw new Error("Could not load history");
    renderHistory(await response.json());
  } catch {
    const empty = document.createElement("div");
    empty.className = "empty-state";
    empty.textContent = "History is temporarily unavailable.";
    historyList.replaceChildren(empty);
  }
}
form.addEventListener("submit", (event) => {
  event.preventDefault();
  const username = input.value.trim().replace(/^@/, "");
  if (username) analyze(username);
});
document.querySelector("#refresh-history").addEventListener("click", loadHistory);
loadHistory();