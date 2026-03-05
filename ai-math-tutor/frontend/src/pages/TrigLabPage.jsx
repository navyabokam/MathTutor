import { useMemo, useState } from "react";
import AppShell from "../components/AppShell";

function formatValue(value) {
  if (!Number.isFinite(value)) {
    return "∞";
  }
  return value.toFixed(4);
}

function TrigLabPage() {
  const [angle, setAngle] = useState(45);

  const trig = useMemo(() => {
    const radians = (angle * Math.PI) / 180;
    const sinValue = Math.sin(radians);
    const cosValue = Math.cos(radians);
    const tanValue = Math.abs(cosValue) < 0.000001 ? Infinity : Math.tan(radians);

    return {
      sinValue: formatValue(sinValue),
      cosValue: formatValue(cosValue),
      tanValue: formatValue(tanValue),
    };
  }, [angle]);

  return (
    <AppShell>
      <div className="trig-stack">
        <section className="card">
          <h2 className="section-title">📐 Trig Lab</h2>
          <p className="trig-subtext">
            Move the angle and watch values update live like a real EdTech app.
          </p>

          <div className="trig-slider-row">
            <label htmlFor="trig-angle" className="trig-angle-label">Angle θ: {angle}°</label>
            <input
              id="trig-angle"
              type="range"
              min="0"
              max="89"
              value={angle}
              className="trig-range"
              onChange={(event) => setAngle(Number(event.target.value))}
            />
          </div>

          <div className="trig-grid">
            <div className="trig-value-card">
              <h3>sin θ</h3>
              <p>{trig.sinValue}</p>
            </div>
            <div className="trig-value-card">
              <h3>cos θ</h3>
              <p>{trig.cosValue}</p>
            </div>
            <div className="trig-value-card">
              <h3>tan θ</h3>
              <p>{trig.tanValue}</p>
            </div>
          </div>

          <div className="trig-svg-wrap">
            <svg width="320" height="220" viewBox="0 0 320 220" xmlns="http://www.w3.org/2000/svg">
              <line x1="50" y1="180" x2="260" y2="180" stroke="#111827" strokeWidth="2.5" />
              <line x1="50" y1="180" x2="50" y2="40" stroke="#111827" strokeWidth="2.5" />
              <line x1="50" y1="40" x2="260" y2="180" stroke="#111827" strokeWidth="2.5" />
              <text x="38" y="36" fontSize="18" fontWeight="700">A</text>
              <text x="36" y="200" fontSize="18" fontWeight="700">B</text>
              <text x="264" y="200" fontSize="18" fontWeight="700">C</text>
              <text x="88" y="202" fontSize="13" fill="#065f46">Adjacent</text>
              <text x="8" y="118" fontSize="13" fill="#1e3a8a">Opposite</text>
              <text x="150" y="102" fontSize="13" fill="#7c2d12">Hypotenuse</text>
              <path d="M 76 180 A 26 26 0 0 1 67 161" fill="none" stroke="#4f46e5" strokeWidth="2" />
              <text x="82" y="168" fontSize="13" fill="#4f46e5">θ = {angle}°</text>
            </svg>
          </div>
        </section>

        <section className="card">
          <h3 className="section-title">🧪 Interactive Tools</h3>
          <p className="trig-subtext">Use these tools to explore triangles and trig visually.</p>

          <div className="tool-grid">
            <div className="tool-card">
              <h4>GeoGebra</h4>
              <iframe
                title="GeoGebra Trigonometry"
                src="https://www.geogebra.org/classic?embed"
                loading="lazy"
                className="tool-frame"
              />
            </div>
            <div className="tool-card">
              <h4>Desmos</h4>
              <iframe
                title="Desmos Graphing Calculator"
                src="https://www.desmos.com/calculator?embed"
                loading="lazy"
                className="tool-frame"
              />
            </div>
          </div>
        </section>
      </div>
    </AppShell>
  );
}

export default TrigLabPage;