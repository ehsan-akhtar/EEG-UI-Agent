import React, { useEffect, useMemo, useRef, useState } from 'react';
import eegStream from './services/eegStream';
import { themes } from './services/themes';
import CognitiveLoadIndicator from './components/CognitiveLoadIndicator';
import BandPowerDisplay from './components/BandPowerDisplay';
import SignalVisualization from './components/SignalVisualization';

const makeBatch = (mode='medium', n=256, fs=250) => {
  const freqs = mode==='low' ? [[10,2],[6,1]] : mode==='high' ? [[22,2],[38,1.4],[10,.4]] : [[10,1],[18,1.4],[6,.7]];
  return Array.from({length:n}, (_,i) => freqs.reduce((s,[f,a])=>s+a*Math.sin(2*Math.PI*f*i/fs),0)+(Math.random()-.5)*1.2);
};

export default function App(){
  const [connected,setConnected]=useState(false), [running,setRunning]=useState(false), [load,setLoad]=useState('low'), [confidence,setConfidence]=useState(0), [bands,setBands]=useState({}), [signal,setSignal]=useState([]), [latency,setLatency]=useState(0), [error,setError]=useState('');
  const timer=useRef(null); const theme=themes[load]||themes.low;
  useEffect(()=>{
    document.documentElement.style.setProperty('--accent',theme.accent);
  },[theme]);
  useEffect(()=>{
    eegStream.connect({connect:()=>setConnected(true), disconnect:()=>setConnected(false), prediction:(p)=>{setLoad(p.load_level);setConfidence(p.confidence);setBands(p.band_power||{});setSignal(p.smoothed_signal||[]);setLatency(p.processing_time_ms||0);}, error:(e)=>setError(e.message||'WebSocket error')});
    return()=>{clearInterval(timer.current);eegStream.disconnect()};
  },[]);
  useEffect(()=>{ if(!running){clearInterval(timer.current);return;} clearInterval(timer.current); timer.current=setInterval(()=>eegStream.sendBatch(makeBatch(['low','medium','high'][Math.floor(Date.now()/7000)%3])), theme.updateMs); return()=>clearInterval(timer.current); },[running,theme.updateMs]);
  const gridStyle=useMemo(()=>({gridTemplateColumns:`repeat(${theme.columns}, minmax(0,1fr))`}),[theme.columns]);
  return <main>
    <header><div><span className="eyebrow">EEG-UI-AGENT</span><h1>Adaptive cognitive interface</h1><p>Real-time signal processing, ML classification, and load-responsive UI.</p></div><button onClick={()=>setRunning(v=>!v)}>{running?'■ Stop Simulation':'▶ Start Simulation'}</button></header>
    <div className="status"><span className={connected?'dot on':'dot'} />{connected?'Backend connected':'Backend disconnected'}<span>Processing {latency.toFixed(1)} ms</span></div>
    {error && <div className="error">{error}</div>}
    <CognitiveLoadIndicator load={load} confidence={confidence}/>
    <div className="grid" style={gridStyle}>
      {load!=='high' && <SignalVisualization signal={signal}/>}<BandPowerDisplay bands={bands} compact={load==='high'}/>
      {load==='low' && <section className="card"><h3>System info</h3><p>250 Hz · 256 sample window</p><p>Butterworth → Kalman → FFT → Random Forest</p><p>Theme: {theme.label}</p></section>}
    </div>
  </main>;
}
