import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { api, Resume } from "../api/client";
import TiltCard from "../components/TiltCard";
import Waveform from "../components/Waveform";
import ScoreReadout from "../components/ScoreReadout";

export default function UploadResume() {
  const navigate = useNavigate();
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [role, setRole] = useState("");
  const [jobDescription, setJobDescription] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<Resume | null>(null);
  const [candidateId, setCandidateId] = useState<number | null>(null);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!file) {
      setError("Please attach a resume file (PDF or DOCX).");
      return;
    }
    setLoading(true);
    setError(null);
    try {
      const candidate = await api.createCandidate({ name, email, role_applied: role });
      const resume = await api.uploadResume(candidate.id, jobDescription, file);
      setResult(resume);
      setCandidateId(candidate.id);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Something went wrong");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div>
      <Waveform />
      <h1>Add a candidate</h1>
      <p className="subtitle">Upload a resume to get an automatic fit score against the job description.</p>

      <TiltCard>
        <form onSubmit={handleSubmit}>
          <label>Candidate name</label>
          <input type="text" value={name} onChange={(e) => setName(e.target.value)} required />

          <label>Email</label>
          <input type="email" value={email} onChange={(e) => setEmail(e.target.value)} required />

          <label>Role applied for</label>
          <input type="text" value={role} onChange={(e) => setRole(e.target.value)} required />

          <label>Job description</label>
          <textarea value={jobDescription} onChange={(e) => setJobDescription(e.target.value)} required />

          <label>Resume file (PDF or DOCX)</label>
          <input
            type="file"
            accept=".pdf,.docx"
            onChange={(e) => setFile(e.target.files?.[0] || null)}
            required
          />

          <button type="submit" disabled={loading}>
            {loading ? "Analyzing..." : "Upload and analyze"}
          </button>
          {error && <p className="error-text">{error}</p>}
        </form>
      </TiltCard>

      {result && (
        <TiltCard>
          <h2>Fit analysis</h2>
          <div className="score-grid">
            <ScoreReadout value={result.fit_score} label="Fit score" accent="violet" />
          </div>
          <p style={{ marginTop: 20, color: "var(--text-secondary)", fontSize: 14, lineHeight: 1.6 }}>
            {result.fit_summary}
          </p>
          <p style={{ marginTop: 12, fontSize: 14 }}>
            <strong style={{ color: "var(--text-primary)" }}>Skills detected: </strong>
            <span style={{ color: "var(--text-secondary)" }}>
              {result.parsed_json.skills.join(", ") || "None detected"}
            </span>
          </p>
          <button onClick={() => navigate("/interview", { state: { candidateId, jobDescription } })}>
            Start interview
          </button>
        </TiltCard>
      )}
    </div>
  );
}
