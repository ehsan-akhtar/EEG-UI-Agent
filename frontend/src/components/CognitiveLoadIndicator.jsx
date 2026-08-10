import React from 'react';
export default function CognitiveLoadIndicator({ load='low', confidence=0 }) {
  return <section className="card hero"><div className={`orb ${load}`} /><div><h2>{load.toUpperCase()} cognitive load</h2><p>{Math.round(confidence*100)}% confidence</p></div></section>;
}
