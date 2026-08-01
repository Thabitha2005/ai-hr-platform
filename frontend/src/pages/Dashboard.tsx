import { useEffect, useState } from "react";
import { api, DashboardRow } from "../api/client";
import TiltCard from "../components/TiltCard";
import Waveform from "../components/Waveform";

export default function Dashboard() {
  const [rows, setRows] = useState<DashboardRow[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .getDashboard()
      .then(setRows)
      .catch((err) => setError(err instanceof Error ? err.message : "Failed to load dashboard"))
      .finally(() => setLoading(false));
  }, []);

  return (
    <div>
      <Waveform />
      <h1>Recruiter dashboard</h1>
      <p className="subtitle">Candidates ranked by combined fit, communication, and technical score.</p>

      <TiltCard glow={false}>
        {loading && <p>Loading...</p>}
        {error && <p className="error-text">{error}</p>}
        {!loading && !error && rows.length === 0 && <p>No candidates yet. Upload a resume to get started.</p>}

        {!loading && rows.length > 0 && (
          <table>
            <thead>
              <tr>
                <th>Name</th>
                <th>Role</th>
                <th>Fit</th>
                <th>Communication</th>
                <th>Technical</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              {rows.map((row) => (
                <tr key={row.candidate_id}>
                  <td>{row.name}</td>
                  <td>{row.role_applied}</td>
                  <td>{row.fit_score ?? "-"}</td>
                  <td>{row.communication_score ?? "-"}</td>
                  <td>{row.technical_score ?? "-"}</td>
                  <td>
                    <span className={`badge ${row.status}`}>{row.status?.replace("_", " ")}</span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </TiltCard>
    </div>
  );
}
