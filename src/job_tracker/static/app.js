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
  document.getElementById("auth-section").hidden = true;
  document.getElementById("user-section").hidden = false;
  document.getElementById("user-email").textContent = localStorage.getItem(EMAIL_KEY);
  loadJobs();
  loadApplications();  
}

function showLoggedOut() {
  document.getElementById("auth-section").hidden = false;
  document.getElementById("user-section").hidden = true;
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

async function addInterest(jobId) {
  const res = await fetch("/applications", {
    method: "POST",
    headers: { "Content-Type": "application/json", ...authHeaders() },
    body: JSON.stringify({ job_id: jobId }),
  });

  if (handleUnauthorized(res)) return;

  if (res.status === 201) {
    alert("관심 공고에 추가했어요");
  } else if (res.status === 409) {
    alert("이미 추가한 공고예요");
  } else {
    alert("추가하지 못했어요");
  }
}

async function loadApplications() {
  const res = await fetch("/applications", { headers: authHeaders() });
  if (handleUnauthorized(res)) return;
  const applications = await res.json();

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

  if (applications.length === 0) {
    list.innerHTML = "<li>관심 등록한 공고가 없습니다</li>";
    return;
  }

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
        if (app.status === "interested") {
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

async function loadJobs() {
  const company = document.getElementById("search").value.trim();
  const url = company ? `/jobs?company=${encodeURIComponent(company)}` : "/jobs";

  const res = await fetch(url);
  const jobs = await res.json();

  const list = document.getElementById("job-list");
  list.innerHTML = "";

  if (jobs.length === 0) {
    list.innerHTML = "<li>공고가 없습니다</li>";
    return;
  }

    for (const job of jobs) {
    const li = document.createElement("li");
    li.textContent = `${job.company} | ${job.position} | 마감 ${job.deadline} `;

    if (localStorage.getItem(TOKEN_KEY)) {
      const btn = document.createElement("button");
      btn.textContent = "관심";
      btn.addEventListener("click", () => addInterest(job.id));
      li.appendChild(btn);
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

if (localStorage.getItem(TOKEN_KEY)) {
  showLoggedIn();
} else {
  loadJobs();
}