/* ================================================================
   SentimentScope – main.js
================================================================ */

const $ = id => document.getElementById(id);

// ── State ─────────────────────────────────────────────────────────
let allResults = [];
let activeFilter = "all";

// ── DOM refs ──────────────────────────────────────────────────────
const analyzeBtn  = $("analyzeBtn");
const videoInput  = $("videoUrl");
const maxSelect   = $("maxComments");
const loader      = $("loader");
const results     = $("results");
const errorBanner = $("errorBanner");
const errorMsg    = $("errorMsg");
const commentList = $("commentList");

// ── Analyse button ────────────────────────────────────────────────
analyzeBtn.addEventListener("click", runAnalysis);
videoInput.addEventListener("keydown", e => { if (e.key === "Enter") runAnalysis(); });

async function runAnalysis() {
  const url = videoInput.value.trim();
  if (!url) { showError("Please enter a YouTube URL."); return; }

  hideError();
  showLoader();
  hideResults();
  analyzeBtn.disabled = true;

  try {
    const resp = await fetch("/analyze", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url, max_comments: parseInt(maxSelect.value, 10) }),
    });
    const data = await resp.json();

    if (!resp.ok || data.error) {
      showError(data.error || "Something went wrong. Please try again.");
      return;
    }

    renderResults(data);
  } catch (err) {
    showError("Network error: " + err.message);
  } finally {
    hideLoader();
    analyzeBtn.disabled = false;
  }
}

// ── Render ────────────────────────────────────────────────────────
function renderResults(data) {
  const { video, summary, results: items } = data;
  allResults = items;

  // Video card
  $("thumbImg").src = `https://img.youtube.com/vi/${video.id}/mqdefault.jpg`;
  $("videoTitle").textContent = video.title;
  $("channelName").textContent = video.channel;
  $("viewCount").textContent   = fmt(video.view_count) + " views";
  $("likeCount").textContent   = fmt(video.like_count) + " likes";
  $("commentCount").textContent = fmt(video.comment_count) + " comments";

  // Gauges
  setGauge("Positive", summary.positive_pct, summary.positive);
  setGauge("Neutral",  summary.neutral_pct,  summary.neutral);
  setGauge("Negative", summary.negative_pct, summary.negative);
  setGauge("Mixed",    summary.mixed_pct,    summary.mixed);

  // Stacked bar
  setTimeout(() => {
    setBar("barPos", summary.positive_pct);
    setBar("barNeu", summary.neutral_pct);
    setBar("barNeg", summary.negative_pct);
    setBar("barMix", summary.mixed_pct);
  }, 100);

  // Comments
  activeFilter = "all";
  document.querySelectorAll(".tab").forEach(t =>
    t.classList.toggle("active", t.dataset.filter === "all")
  );
  renderComments();

  showResults();
}

function setGauge(label, pct, count) {
  const circumference = 2 * Math.PI * 50; // r=50 → 314.16
  const arc = $("arc" + label);
  const pctEl = $("pct" + label);
  const cntEl = $("cnt" + label);

  pctEl.textContent = pct + "%";
  cntEl.textContent = count + " comment" + (count !== 1 ? "s" : "");

  // Animate after paint
  requestAnimationFrame(() => {
    requestAnimationFrame(() => {
      const dash = (pct / 100) * circumference;
      arc.style.strokeDasharray = `${dash} ${circumference - dash}`;
    });
  });
}

function setBar(id, pct) {
  const el = $(id);
  el.style.width = pct + "%";
  el.querySelector(".bar-seg-label").textContent = pct > 6 ? pct + "%" : "";
}

function renderComments() {
  commentList.innerHTML = "";
  const filtered = activeFilter === "all"
    ? allResults
    : allResults.filter(r => r.sentiment === activeFilter);

  if (filtered.length === 0) {
    commentList.innerHTML = `<div style="text-align:center;color:var(--muted);padding:32px;font-size:13px;">
      No ${activeFilter} comments found.</div>`;
    return;
  }

  const frag = document.createDocumentFragment();
  filtered.forEach(item => {
    const div = document.createElement("div");
    div.className = "comment-item";
    div.innerHTML = `
      <div class="sentiment-badge badge-${item.sentiment}">${item.sentiment}</div>
      <div class="comment-body">
        <div class="comment-text">${escHtml(item.text)}</div>
        <div class="comment-scores">
          <span class="score-chip">😊 ${item.scores.positive}%</span>
          <span class="score-chip">😐 ${item.scores.neutral}%</span>
          <span class="score-chip">😠 ${item.scores.negative}%</span>
        </div>
      </div>`;
    frag.appendChild(div);
  });
  commentList.appendChild(frag);
}

// ── Filter tabs ───────────────────────────────────────────────────
document.querySelectorAll(".tab").forEach(tab => {
  tab.addEventListener("click", () => {
    document.querySelectorAll(".tab").forEach(t => t.classList.remove("active"));
    tab.classList.add("active");
    activeFilter = tab.dataset.filter;
    renderComments();
  });
});

// ── Helpers ───────────────────────────────────────────────────────
function fmt(val) {
  if (!val || val === "N/A") return "N/A";
  const n = parseInt(val, 10);
  if (isNaN(n)) return val;
  if (n >= 1_000_000) return (n / 1_000_000).toFixed(1) + "M";
  if (n >= 1_000)     return (n / 1_000).toFixed(1) + "K";
  return n.toLocaleString();
}

function escHtml(s) {
  return s.replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;")
          .replace(/"/g,"&quot;").replace(/'/g,"&#39;");
}

function showLoader()   { loader.classList.remove("hidden"); }
function hideLoader()   { loader.classList.add("hidden"); }
function showResults()  { results.classList.remove("hidden"); }
function hideResults()  { results.classList.add("hidden"); }
function showError(msg) { errorMsg.textContent = msg; errorBanner.classList.remove("hidden"); }
function hideError()    { errorBanner.classList.add("hidden"); }
