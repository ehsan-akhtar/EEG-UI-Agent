import React, { useEffect, useRef } from 'react';
export default function SignalVisualization({ signal=[] }) {
  const ref = useRef(null);
  useEffect(() => {
    const c=ref.current; if(!c || signal.length<2) return;
    const ctx=c.getContext('2d'); const dpr=window.devicePixelRatio||1;
    const w=c.clientWidth, h=220; c.width=w*dpr; c.height=h*dpr; ctx.scale(dpr,dpr);
    ctx.clearRect(0,0,w,h); ctx.strokeStyle=getComputedStyle(document.documentElement).getPropertyValue('--accent').trim()||'#4CAF50'; ctx.lineWidth=2; ctx.beginPath();
    const min=Math.min(...signal), max=Math.max(...signal), span=Math.max(max-min,1e-9);
    signal.forEach((v,i)=>{const x=i/(signal.length-1)*w, y=h-(v-min)/span*h; i?ctx.lineTo(x,y):ctx.moveTo(x,y)}); ctx.stroke();
  }, [signal]);
  return <section className="card"><h3>Smoothed EEG</h3><canvas ref={ref} style={{width:'100%',height:220}} /></section>;
}
