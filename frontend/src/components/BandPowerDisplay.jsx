import React from 'react';
export default function BandPowerDisplay({ bands={}, compact=false }) {
  const rows = Object.entries(bands);
  const max = Math.max(1e-9, ...rows.map(([,v]) => v));
  const shown = compact && rows.length ? [rows.reduce((a,b)=>a[1]>b[1]?a:b)] : rows;
  return <section className="card"><h3>Band power</h3>{shown.map(([name,value]) => <div className="band" key={name}><span>{name}</span><div className="bar"><i style={{width:`${Math.min(100, value/max*100)}%`}} /></div><small>{value.toFixed(2)}</small></div>)}</section>;
}
