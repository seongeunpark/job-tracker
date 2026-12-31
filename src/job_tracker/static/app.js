const TOKEN_KEY = "access_token";
const EMAIL_KEY = "email";
const STATUS_LABELS = {
  interested: "관심",
  planned: "지원 예정",
  applied: "지원 완료",
  document: "서류 통과",
  interview: "면접",
  accepted: "합격",
  rejected: "불합격",
};

function today() {
  const d = new Date();
  const mm = String(d.getMonth() + 1).padStart(2, "0");
  const dd = String(d.getDate()).padStart(2, "0");
  return `${d.getFullYear()}-${mm}-${dd}`;
}

// 저장된 토큰이 있으면 Authorization 헤더를 만들어줌 (Swagger의 Authorize 역할)
function authHeaders() {
  const token = localStorage.getItem(TOKEN_KEY);
  return token ? { Authorization: `Bearer ${token}` } : {};
}

// 토큰이 만료됐거나 잘못되면 로그아웃 처리
function handleUnauthorized(res) {
  if (res.status === 401) {
    logout();
    setAuthMessage("로그인이 만료되었습니다. 다시 로그인하세요");
    return true;
  }
  return false;
}

// ---------- 로그인 / 회원가입 ----------

function readForm() {
  return {
    email: document.getElementById("email").value,
    password: document.getElementById("password").value,
  };
}

function setAuthMessage(text) {
  document.getElementById("auth-message").textContent = text;
}

async function login() {
  const body = readForm();
  const res = await fetch("/auth/login", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });

  if (!res.ok) {
    setAuthMessage("로그인 실패: 이메일 또는 비밀번호를 확인하세요");
    return;
  }

  const data = await res.json();
  localStorage.setItem(TOKEN_KEY, data.access_token);
  localStorage.setItem(EMAIL_KEY, body.email);
  showLoggedIn();
}

async function signup() {
  const res = await fetch("/auth/signup", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(readForm()),
  });

  if (res.status === 201) {
    setAuthMessage("가입 완료! 이제 로그인하세요");
  } else if (res.status === 409) {
    setAuthMessage("이미 가입된 이메일입니다");
  } else {
    setAuthMessage("입력을 확인하세요 (이메일 형식 등)");
  }
}

function logout() {
  localStorage.removeItem(TOKEN_KEY);
  localStorage.removeItem(EMAIL_KEY);
  showLoggedOut();
}

function showLoggedIn() {
  document.body.classList.add("logged-in");
  document.getElementById("user-email").textContent = localStorage.getItem(EMAIL_KEY);
  loadJobs();
  loadApplications();
}

function showLoggedOut() {
  document.body.classList.remove("logged-in");
  setAuthMessage("");
  loadJobs();
}

// ----------- 공고 등록 ------------
async function createJob() {
  const body = {
    company: document.getElementById("new-company").value,
    position: document.getElementById("new-position").value,
    deadline: document.getElementById("new-deadline").value,
  };

  const res = await fetch("/jobs", {
    method: "POST",
    headers: { "Content-Type": "application/json", ...authHeaders() },
    body: JSON.stringify(body),
  });

  if (handleUnauthorized(res)) return;

  const message = document.getElementById("job-message");
  if (res.status === 201) {
    message.textContent = "등록 완료!";
    loadJobs();
  } else {
    message.textContent = "입력을 확인하세요 (모든 칸 필수)";
  }
}

// 채용공고 본문을 AI로 분석해서 공고 등록 칸을 채움
async function analyzeJob() {
  const text = document.getElementById("ai-text").value.trim();
  const message = document.getElementById("ai-message");
  const skills = document.getElementById("ai-skills");
  const btn = document.getElementById("analyze-btn");

  skills.textContent = "";
  if (text.length < 10) {
    message.textContent = "공고 내용을 10자 이상 붙여넣어 주세요";
    return;
  }

  // 분석 중 중복 요청 방지
  btn.disabled = true;
  message.textContent = "분석 중...";

  try {
    const res = await fetch("/jobs/analyze", {
      method: "POST",
      headers: { "Content-Type": "application/json", ...authHeaders() },
      body: JSON.stringify({ text }),
    });

    if (handleUnauthorized(res)) return;

    if (!res.ok) {
      message.textContent = "분석하지 못했어요. 다시 시도해 주세요";
      return;
    }

    const data = await res.json();
    document.getElementById("new-company").value = data.company ?? "";
    document.getElementById("new-position").value = data.position ?? "";
    document.getElementById("new-deadline").value = data.deadline ?? "";

    if (data.skills.length > 0) {
      skills.textContent = `기술 스택: ${data.skills.join(", ")}`;
    }
    message.textContent = data.deadline
      ? "아래 내용을 확인하고 등록하세요"
      : "마감일을 찾지 못했어요. 직접 입력해 주세요";
  } finally {
    btn.disabled = false;
  }
}

async function addInterest(jobId) {
  const res = await fetch("/applications", {
    method: "POST",
    headers: { "Content-Type": "application/json", ...authHeaders() },
    body: JSON.stringify({ job_id: jobId }),
  });

  if (handleUnauthorized(res)) return;

  if (res.status === 201) {
    alert("관심 공고에 추가했어요");
    loadJobs();
    loadApplications();
  } else if (res.status === 409) {
    alert("이미 추가한 공고예요");
  } else {
    alert("추가하지 못했어요");
  }
}

async function removeInterest(applicationId) {
  if (!confirm("관심 공고에서 삭제할까요?")) return;

  const res = await fetch(`/applications/${applicationId}`, {
    method: "DELETE",
    headers: authHeaders(),
  });

  if (handleUnauthorized(res)) return;

  if (res.status === 204) {
    loadJobs();
    loadApplications();
  } else {
    alert("삭제하지 못했어요");
  }
}
// 요약 카드의 칸 id → 그 칸에 셀 상태들
const SUMMARY_GROUPS = {
  "sum-interest": ["interested", "planned"],
  "sum-applied": ["applied"],
  "sum-progress": ["document", "interview"],
  "sum-result": ["accepted", "rejected"],
};

// 지원 기록을 상태 묶음별로 세어 요약 카드에 표시
function renderSummary(apps) {
  for (const [id, statuses] of Object.entries(SUMMARY_GROUPS)) {
    const count = apps.filter((app) => statuses.includes(app.status)).length;
    document.getElementById(id).textContent = count;
  }
}

async function loadApplications() {
  const res = await fetch("/applications", { headers: authHeaders() });
  if (handleUnauthorized(res)) return;
  const applications = await res.json();
  renderSummary(applications);

  // 회사명을 보여주기 위해 공고 목록도 가져와서 id로 찾을 수 있게 만듦
  const jobsRes = await fetch("/jobs?limit=100");
  const jobs = await jobsRes.json();
  const jobsById = {};
  for (const job of jobs) {
    jobsById[job.id] = job;
  }

  const interestList = document.getElementById("interest-list");
  const applicationList = document.getElementById("application-list");
  interestList.innerHTML = "";
  applicationList.innerHTML = "";

 

  for (const app of applications) {
    const job = jobsById[app.job_id];
    const name = job ? `${job.company} | ${job.position}` : `공고 #${app.job_id}`;
    const date = app.applied_date ? ` | 지원일 ${app.applied_date}` : "";

    const li = document.createElement("li");
    li.textContent = `${name}${date} `;

    const select = document.createElement("select");
    for (const [value, label] of Object.entries(STATUS_LABELS)) {
      const option = document.createElement("option");
      option.value = value;
      option.textContent = label;
      if (value === app.status) {
        option.selected = true;
      }
      select.appendChild(option);
    }
    select.addEventListener("change", () => updateStatus(app.id, select.value));

    li.appendChild(select);
    if (app.status === "interested" || app.status === "planned") {
      interestList.appendChild(li);
    } else {
      applicationList.appendChild(li);
    }
  }

  if (interestList.children.length === 0) {
    interestList.innerHTML = "<li>관심 공고가 없습니다</li>";
  }
  if (applicationList.children.length === 0) {
    applicationList.innerHTML = "<li>진행 중인 지원이 없습니다</li>";
  }
}

async function updateStatus(applicationId, status) {
  const body = { status };
  if (status === "applied") {
    body.applied_date = today();
  }

  const res = await fetch(`/applications/${applicationId}`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json", ...authHeaders() },
    body: JSON.stringify(body),
  });

  if (handleUnauthorized(res)) return;
  if (!res.ok) {
    alert("상태를 바꾸지 못했어요");
  }
  loadApplications();
}

// ---------- 공고 목록 ----------

// 오늘부터 마감일까지 남은 날 수
function daysUntil(dateStr) {
  const today = new Date();
  today.setHours(0, 0, 0, 0);
  const target = new Date(`${dateStr}T00:00:00`);
  return Math.round((target - today) / 86400000);
}

function ddayLabel(days) {
  if (days < 0) return "마감";
  if (days === 0) return "D-Day";
  return `D-${days}`;
}

// 로그인했으면 내 지원 기록을 가져옴 (안 했으면 빈 목록)
async function getMyApplications() {
  if (!localStorage.getItem(TOKEN_KEY)) return [];
  const res = await fetch("/applications", { headers: authHeaders() });
  if (!res.ok) return [];
  return res.json();
}

async function loadJobs() {
  const company = document.getElementById("search").value.trim();
  const url = company ? `/jobs?company=${encodeURIComponent(company)}` : "/jobs";

  const res = await fetch(url);
  const jobs = await res.json();

  // 공고 id → 내 지원 상태 (이미 등록한 공고 표시용)
  const myApps = await getMyApplications();
  const appByJobId = {};
  for (const app of myApps) {
    appByJobId[app.job_id] = app;
  }

  const list = document.getElementById("job-list");
  list.innerHTML = "";

  if (jobs.length === 0) {
    list.innerHTML = "<li>공고가 없습니다</li>";
    return;
  }

  const loggedIn = Boolean(localStorage.getItem(TOKEN_KEY));

  for (const job of jobs) {
    const days = daysUntil(job.deadline);
    const li = document.createElement("li");
    if (days < 0) li.classList.add("closed");

    const badge = document.createElement("span");
    badge.className = days >= 0 && days <= 3 ? "dday urgent" : "dday";
    badge.textContent = ddayLabel(days);

    const info = document.createElement("div");
    info.className = "info";
    const title = document.createElement("strong");
    title.textContent = job.company;
    const meta = document.createElement("span");
    meta.className = "meta";
    meta.textContent = `${job.position} · ${job.deadline}`;
    info.append(title, meta);

    li.append(badge, info);

    if (loggedIn) {
      const myApp = appByJobId[job.id];
      if (myApp && myApp.status === "interested") {
        // 관심 등록된 공고: 누르면 관심 해제
        const tagBtn = document.createElement("button");
        tagBtn.className = "tag tag-btn";
        tagBtn.textContent = "관심 등록됨";
        tagBtn.title = "눌러서 관심 해제";
        tagBtn.addEventListener("click", () => removeInterest(myApp.id));
        li.appendChild(tagBtn);
      } else if (myApp) {
        // 지원 이후 단계는 표시만
        const tag = document.createElement("span");
        tag.className = "tag";
        tag.textContent = STATUS_LABELS[myApp.status];
        li.appendChild(tag);
      } else if (days >= 0) {
        const btn = document.createElement("button");
        btn.textContent = "+ 관심";
        btn.addEventListener("click", () => addInterest(job.id));
        li.appendChild(btn);
      }
    }

    list.appendChild(li);
  }
}

// ---------- 버튼 연결 + 첫 화면 ----------

document.getElementById("login-btn").addEventListener("click", login);
document.getElementById("signup-btn").addEventListener("click", signup);
document.getElementById("logout-btn").addEventListener("click", logout);
document.getElementById("search-btn").addEventListener("click", loadJobs);
document.getElementById("create-job-btn").addEventListener("click", createJob);

document.getElementById("analyze-btn").addEventListener("click", analyzeJob);

if (localStorage.getItem(TOKEN_KEY)) {
  showLoggedIn();
} else {
  loadJobs();
}