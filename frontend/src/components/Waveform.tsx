const BAR_COUNT = 48;

export default function Waveform({ className = "" }: { className?: string }) {
  const bars = Array.from({ length: BAR_COUNT }, (_, i) => i);

  return (
    <div className={`waveform ${className}`} aria-hidden="true">
      {bars.map((i) => {
        const seed = Math.sin(i * 12.9898) * 43758.5453;
        const height = 20 + Math.abs(seed % 1) * 60;
        const delay = (i % 12) * 0.09;
        const duration = 1.6 + (i % 5) * 0.25;
        return (
          <span
            key={i}
            className="waveform-bar"
            style={{
              height: `${height}%`,
              animationDelay: `${delay}s`,
              animationDuration: `${duration}s`,
            }}
          />
        );
      })}
    </div>
  );
}
