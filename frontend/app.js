const API_BASE = "http://127.0.0.1:8000";

const startBtn = document.getElementById("startBtn");
const submitBtn = document.getElementById("submitBtn");
const questionBox = document.getElementById("question");
const answerInput = document.getElementById("answer");
const feedbackList = document.getElementById("feedback");
const reportBox = document.getElementById("report");

let sessionId = null;
let interviewDone = false;

function renderFeedback(items) {
  feedbackList.innerHTML = "";
  for (const item of items) {
    const li = document.createElement("li");
    li.textContent = item;
    feedbackList.appendChild(li);
  }
}

async function startInterview() {
  const candidateName = document.getElementById("name").value.trim();
  const role = document.getElementById("role").value;
  const mode = document.getElementById("mode").value;

  const res = await fetch(`${API_BASE}/api/session`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      candidate_name: candidateName || "候选人",
      role,
      language: "zh",
      mode,
    }),
  });

  const data = await res.json();
  sessionId = data.session_id;
  interviewDone = false;
  questionBox.textContent = data.current_question;
  reportBox.textContent = "面试进行中...";
  renderFeedback([]);
  submitBtn.disabled = false;
}

async function submitAnswer() {
  const answer = answerInput.value.trim();
  if (!answer || !sessionId || interviewDone) return;

  const res = await fetch(`${API_BASE}/api/answer`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ session_id: sessionId, answer }),
  });
  const data = await res.json();
  questionBox.textContent = data.next_question;
  renderFeedback(data.realtime_feedback || []);
  answerInput.value = "";

  if (data.done) {
    interviewDone = true;
    submitBtn.disabled = true;
    await loadReport();
  }
}

async function loadReport() {
  const res = await fetch(`${API_BASE}/api/report/${sessionId}`);
  const data = await res.json();
  reportBox.textContent = JSON.stringify(data, null, 2);
}

startBtn.addEventListener("click", () => {
  startInterview().catch((err) => {
    questionBox.textContent = `启动失败: ${err.message}`;
  });
});

submitBtn.addEventListener("click", () => {
  submitAnswer().catch((err) => {
    questionBox.textContent = `提交失败: ${err.message}`;
  });
});
