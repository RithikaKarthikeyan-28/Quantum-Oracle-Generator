import React from "react";

export const EducationalPanel: React.FC<{ algorithm: "Deutsch-Jozsa" | "Bernstein-Vazirani" }> = ({
  algorithm,
}) => {
  const summary =
    algorithm === "Deutsch-Jozsa"
      ? "Learn more about Deutsch–Jozsa"
      : "Learn more about Bernstein–Vazirani";

  const description =
    algorithm === "Deutsch-Jozsa"
      ? "Determines whether a black-box Boolean function is constant (same output on all inputs) or balanced (0 on half, 1 on half) in 1 oracle query instead of up to 2^(n-1) + 1 classical queries. Under ideal simulation, measuring all zeros indicates constant; any nonzero bitstring indicates balanced. See the Docs page for full technical details."
      : "Recovers a hidden n-bit secret string s from f(x) = s · x mod 2 in 1 oracle query instead of n classical queries. Under ideal simulation, measurement outputs s directly (even with 1 shot). See the Docs page for full technical details.";

  return (
    <div style={{ marginTop: "1rem" }}>
      <details className="accordion">
        <summary>{summary}</summary>
        <div className="accordion-body">{description}</div>
      </details>
    </div>
  );
};
