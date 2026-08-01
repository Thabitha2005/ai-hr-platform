import { useEffect, useState } from "react";

export default function ScoreReadout({
  value,
  label,
  accent = "violet",
}: {
  value: number | null;
  label: string;
  accent?: "violet" | "amber" | "mint";
}) {
  const [display, setDisplay] = useState(0);

  useEffect(() => {
    if (value === null) return;
    const start = performance.now();
    const duration = 900;

    function tick(now: number) {
      const progress = Math.min((now - start) / duration, 1);
      const eased = 1 - Math.pow(1 - progress, 3);
      setDisplay((value ?? 0) * eased);
      if (progress < 1) requestAnimationFrame(tick);
    }
    requestAnimationFrame(tick);
  }, [value]);

  return (
    <div className={`score-readout accent-${accent}`}>
      <div className="score-readout-value">
        {value === null ? "—" : Math.round(display)}
        {value !== null && <span className="score-readout-max">/100</span>}
      </div>
      <div className="score-readout-label">{label}</div>
    </div>
  );
}
