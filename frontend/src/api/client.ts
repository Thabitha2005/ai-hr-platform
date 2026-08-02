const BASE_URL = "https://ai-hr-platform-1.onrender.com";

async function handle<T>(res: Response): Promise<T> {
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body.detail || `Request failed with status ${res.status}`);
  }
  return res.json();
}

export interface Candidate {
  id: number;
  name: string;
  email: string;
  role_applied: string;
}

export interface Resume {
  id: number;
  candidate_id: number;
  parsed_json: { skills: string[]; email: string | null; word_count: number };
  fit_score: number;
  fit_summary: string;
}

export interface DashboardRow {
  candidate_id: number;
  name: string;
  role_applied: string;
  fit_score: number | null;
  communication_score: number | null;
  technical_score: number | null;
  status: string | null;
}

export const api = {
  createCandidate: (data: { name: string; email: string; role_applied: string }) =>
    fetch(`${BASE_URL}/candidates`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(data),
    }).then((r) => handle<Candidate>(r)),

  uploadResume: (candidateId: number, jobDescription: string, file: File) => {
    const form = new FormData();
    form.append("candidate_id", String(candidateId));
    form.append("job_description", jobDescription);
    form.append("file", file);
    return fetch(`${BASE_URL}/resumes/upload`, { method: "POST", body: form }).then((r) =>
      handle<Resume>(r)
    );
  },

  startInterview: (candidateId: number, jobDescription: string) =>
    fetch(`${BASE_URL}/interview/start`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ candidate_id: candidateId, job_description: jobDescription }),
    }).then((r) => handle<{ session_id: number; first_question: string }>(r)),

  submitAnswer: (sessionId: number, answer: string) =>
    fetch(`${BASE_URL}/interview/answer`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ session_id: sessionId, answer }),
    }).then((r) => handle<{ next_question: string | null; is_complete: boolean }>(r)),

  getDashboard: () => fetch(`${BASE_URL}/dashboard/candidates`).then((r) => handle<DashboardRow[]>(r)),
};
