import { useState } from "react";
import { useLocation, useNavigate } from "react-router-dom";
import { api } from "../api/client";
import TiltCard from "../components/TiltCard";
import Waveform from "../components/Waveform";

interface Turn {
  question: string;
  answer?: string;
}

export default function Interview() {
  const location = useLocation() as { state?: { candidateId?: number; jobDescription?: string } };
  const navigate = useNavigate();
  const candidateId = location.state?.candidateId;
  const jobDescription = location.state?.jobDescription;

  const [sessionId, setSessionId] = useState<number | null>(null);
  const [turns, setTurns] = useState<Turn[]>([]);
  const [currentAnswer, setCurrentAnswer] = useState("");
  const [isComplete, setIsComplete] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleStart() {
    if (!candidateId || !jobDescription) {
      setError("Missing candidate context. Please upload a resume first.");
      return;
    }
    setLoading(true);
    setError(null);
    try {
      const { session_id, first_question } = await api.startInterview(candidateId, jobDescription);
      setSessionId(session_id);
      setTurns([{ question: first_question }]);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not start interview");
    } finally {
      setLoading(false);
    }
  }

  async function handleSubmitAnswer() {
    if (!sessionId || !currentAnswer.trim()) return;
    setLoading(true);
    setError(null);
    try {
      const updatedTurns = [...turns];
      updatedTurns[updatedTurns.length - 1].answer = currentAnswer;
      setTurns(updatedTurns);
      setCurrentAnswer("");

      const { next_question, is_complete } = await api.submitAnswer(sessionId, currentAnswer);
      if (is_complete || !next_question) {
        setIsComplete(true);
      } else {
        setTurns([...updatedTurns, { question: next_question }]);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not submit answer");
    } finally {
      setLoading(false);
    }
  }

  if (!candidateId) {
    return (
      <div className="card">
        <p>No candidate selected. Please upload a resume first.</p>
        <button onClick={() => navigate("/")}>Go to upload</button>
      </div>
    );
  }

  return (
    <div>
      <Waveform />
      <h1>Interview</h1>
      <p className="subtitle">
        Text-first interview loop &mdash; swap in STT/TTS around this same flow to add voice.
      </p>

      {!sessionId && (
        <TiltCard>
          <button onClick={handleStart} disabled={loading}>
            {loading ? "Starting..." : "Start interview"}
          </button>
        </TiltCard>
      )}

      {sessionId && (
        <TiltCard glow={false}>
          {turns.map((turn, idx) => (
            <div className="chat-turn" key={idx}>
              <div className="chat-question">{turn.question}</div>
              {turn.answer && <div className="chat-answer">{turn.answer}</div>}
            </div>
          ))}

          {!isComplete ? (
            <>
              <label>Your answer</label>
              <textarea
                value={currentAnswer}
                onChange={(e) => setCurrentAnswer(e.target.value)}
                placeholder="Type the candidate's answer here..."
              />
              <button onClick={handleSubmitAnswer} disabled={loading || !currentAnswer.trim()}>
                {loading ? "Submitting..." : "Submit answer"}
              </button>
            </>
          ) : (
            <>
              <p><strong>Interview complete.</strong> Communication score has been calculated.</p>
              <button onClick={() => navigate("/dashboard")}>View dashboard</button>
            </>
          )}
          {error && <p className="error-text">{error}</p>}
        </TiltCard>
      )}
    </div>
  );
}
