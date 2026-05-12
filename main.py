from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
import json
import random
import asyncio
from typing import Dict, List, Optional
from dataclasses import dataclass, field
import uuid

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

FRONTEND_HTML = r"""
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Bhabi Devar</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link href="https://fonts.googleapis.com/css2?family=Cinzel+Decorative:wght@700;900&family=Cinzel:wght@400;600;700&family=Lato:wght@300;400;700&display=swap" rel="stylesheet">
  <style>
    :root {
      --gold: #f3d37a;
      --gold2: #b9902f;
      --gold3: #ffe8a0;
      --deep: #07160d;
      --mid: #12351f;
      --felt: #1e5230;
      --red: #c72235;
      --glow: rgba(243,211,122,0.35);
      --card-w: 72px;
      --card-h: 100px;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }

    body {
      min-height: 100vh;
      font-family: 'Lato', sans-serif;
      color: #f7f1df;
      background: var(--deep);
      overflow: hidden;
    }

    /* ── Animated felt background ── */
    #bg {
      position: fixed; inset: 0; z-index: 0;
      background: radial-gradient(ellipse 80% 60% at 50% 40%, #1e5a30 0%, #12351f 55%, #07160d 100%);
      overflow: hidden;
    }
    #bg::before {
      content: '';
      position: absolute; inset: 0;
      background-image: repeating-linear-gradient(45deg, transparent, transparent 2px, rgba(0,0,0,.04) 2px, rgba(0,0,0,.04) 4px);
      animation: feltShift 20s linear infinite;
    }
    #bg::after {
      content: '';
      position: absolute; inset: -50%;
      background: radial-gradient(circle at 50% 50%, rgba(243,211,122,.06) 0%, transparent 60%);
      animation: bgPulse 4s ease-in-out infinite;
    }
    @keyframes feltShift { to { background-position: 100px 100px; } }
    @keyframes bgPulse { 0%,100%{opacity:.5;transform:scale(1)} 50%{opacity:1;transform:scale(1.1)} }

    .particle {
      position: fixed; border-radius: 50%; pointer-events: none;
      animation: floatUp linear infinite; opacity: 0; z-index: 1;
    }
    @keyframes floatUp {
      0%{opacity:0;transform:translateY(0) scale(0)} 10%{opacity:.6;transform:translateY(-10px) scale(1)}
      90%{opacity:.3} 100%{opacity:0;transform:translateY(-120vh) scale(.5)}
    }

    /* ── Layouts ── */
    #lobby, #game { position: relative; z-index: 2; }
    #lobby { min-height: 100vh; display: grid; place-items: center; padding: 24px; }

    .panel {
      width: min(460px, 96vw);
      border: 1px solid rgba(243,211,122,.4);
      background: rgba(5,18,10,.85);
      border-radius: 16px;
      padding: 32px 28px;
      box-shadow: 0 0 0 1px rgba(243,211,122,.08), 0 24px 60px rgba(0,0,0,.6), inset 0 1px 0 rgba(243,211,122,.15);
      backdrop-filter: blur(12px);
      animation: panelIn .6s cubic-bezier(.22,1,.36,1);
    }
    @keyframes panelIn { from{opacity:0;transform:translateY(30px) scale(.97)} to{opacity:1;transform:none} }

    h1 {
      font-family: 'Cinzel Decorative', serif;
      font-size: clamp(28px,7vw,52px);
      color: var(--gold);
      text-align: center;
      margin-bottom: 6px;
      text-shadow: 0 0 30px rgba(243,211,122,.5), 0 2px 4px rgba(0,0,0,.8);
      animation: titleGlow 3s ease-in-out infinite;
    }
    @keyframes titleGlow {
      0%,100%{text-shadow:0 0 30px rgba(243,211,122,.5),0 2px 4px rgba(0,0,0,.8)}
      50%{text-shadow:0 0 50px rgba(243,211,122,.9),0 0 80px rgba(243,211,122,.3),0 2px 4px rgba(0,0,0,.8)}
    }
    .subtitle {
      text-align: center; font-family: 'Cinzel', serif; font-size: 11px;
      letter-spacing: .25em; color: rgba(243,211,122,.5); margin-bottom: 28px; text-transform: uppercase;
    }
    h2 { font-family: 'Cinzel', serif; font-size: 15px; letter-spacing: .1em; color: var(--gold); text-align: center; margin-bottom: 20px; }

    label { display: block; margin: 14px 0 6px; color: rgba(247,241,223,.6); font-size: 11px; text-transform: uppercase; letter-spacing: .12em; }
    input {
      width: 100%; padding: 13px 16px;
      border: 1px solid rgba(243,211,122,.3); background: rgba(255,255,255,.06);
      color: #fff8e8; border-radius: 10px; outline: none; font: inherit; font-size: 15px;
      transition: border-color .2s, box-shadow .2s;
    }
    input:focus { border-color: rgba(243,211,122,.7); box-shadow: 0 0 0 3px rgba(243,211,122,.12); }

    .btn {
      width: 100%; margin-top: 14px; padding: 14px 18px;
      border: 0; border-radius: 10px; color: #1b1200; font-weight: 800; font-size: 14px;
      letter-spacing: .06em; font-family: 'Cinzel', serif;
      background: linear-gradient(135deg, #f3d37a 0%, #d4a83a 50%, #b9902f 100%);
      cursor: pointer; position: relative; overflow: hidden;
      transition: transform .15s, box-shadow .15s;
      box-shadow: 0 4px 16px rgba(185,144,47,.4), inset 0 1px 0 rgba(255,255,255,.3);
    }
    .btn::before { content:''; position:absolute; inset:0; background:linear-gradient(135deg,rgba(255,255,255,.25),transparent 50%); opacity:0; transition:opacity .2s; }
    .btn:hover { transform:translateY(-2px); box-shadow:0 8px 24px rgba(185,144,47,.5),inset 0 1px 0 rgba(255,255,255,.3); }
    .btn:hover::before { opacity:1; }
    .btn:active { transform:translateY(0); }
    .btn.secondary { color:var(--gold); background:rgba(243,211,122,.08); border:1px solid rgba(243,211,122,.35); box-shadow:none; }
    .btn.secondary:hover { background:rgba(243,211,122,.15); }

    .btn-ripple { position:absolute; border-radius:50%; background:rgba(255,255,255,.35); transform:scale(0); animation:ripple .5s linear; pointer-events:none; }
    @keyframes ripple { to{transform:scale(4);opacity:0} }

    .row { display:flex; gap:10px; align-items:center; }
    .hidden { display:none !important; }
    .error { color:#ff8d8d; min-height:20px; margin-top:12px; font-size:13px; text-align:center; animation:shake .3s; }
    @keyframes shake { 0%,100%{transform:translateX(0)} 25%{transform:translateX(-6px)} 75%{transform:translateX(6px)} }

    .code {
      margin:16px 0; padding:18px; border:1px dashed rgba(243,211,122,.5);
      border-radius:12px; text-align:center; color:var(--gold3);
      font-size:34px; font-weight:900; font-family:'Cinzel Decorative',serif;
      letter-spacing:.22em; text-shadow:0 0 20px rgba(243,211,122,.4);
      background:rgba(243,211,122,.04);
    }

    /* ── Game ── */
    #game { display:none; grid-template-rows:auto auto 1fr auto; height:100vh; }
    #game.active { display:grid; }

    #topbar {
      display:grid; grid-template-columns:1fr auto 1fr; gap:10px; align-items:center;
      padding:10px 18px; background:rgba(0,0,0,.5); border-bottom:1px solid rgba(243,211,122,.2);
      backdrop-filter:blur(8px); position:relative; z-index:10;
    }
    #title { font-family:'Cinzel Decorative',serif; color:var(--gold); font-size:14px; text-shadow:0 0 20px rgba(243,211,122,.4); }
    #status { text-align:center; color:var(--gold); font-family:'Cinzel',serif; font-weight:700; font-size:13px; letter-spacing:.06em; transition:all .3s; }
    #status.my-turn { color:#7fff7f; text-shadow:0 0 16px rgba(127,255,127,.5); animation:turnPulse 1s ease-in-out infinite; }
    @keyframes turnPulse { 0%,100%{opacity:1} 50%{opacity:.7} }
    #connection { text-align:right; color:rgba(247,241,223,.5); font-size:11px; }
    #muteBtn {
      background:rgba(243,211,122,.1); border:1px solid rgba(243,211,122,.2);
      color:var(--gold); border-radius:8px; padding:4px 10px; font-size:15px;
      cursor:pointer; transition:background .2s; margin-left:8px;
    }
    #muteBtn:hover { background:rgba(243,211,122,.2); }

    #players { display:flex; justify-content:center; gap:8px; flex-wrap:wrap; padding:10px 12px 6px; }
    .seat {
      min-width:110px; padding:8px 12px; border:1px solid rgba(243,211,122,.18);
      border-radius:10px; background:rgba(0,0,0,.28); text-align:center; font-size:12px;
      transition:all .35s; position:relative; overflow:hidden;
    }
    .seat::after { content:''; position:absolute; inset:0; background:linear-gradient(135deg,rgba(243,211,122,.06),transparent); opacity:0; transition:opacity .3s; }
    .seat.turn { border-color:var(--gold); box-shadow:0 0 22px rgba(243,211,122,.35),inset 0 0 20px rgba(243,211,122,.06); animation:seatPulse 1.5s ease-in-out infinite; }
    .seat.turn::after { opacity:1; }
    @keyframes seatPulse {
      0%,100%{box-shadow:0 0 22px rgba(243,211,122,.35),inset 0 0 20px rgba(243,211,122,.06)}
      50%{box-shadow:0 0 38px rgba(243,211,122,.55),inset 0 0 30px rgba(243,211,122,.12)}
    }
    .seat.played { border-color:rgba(120,220,140,.5); background:rgba(120,220,140,.06); }
    .seat.finished { opacity:.45; }
    .seat .sname { font-family:'Cinzel',serif; font-size:11px; font-weight:600; color:var(--gold3); }
    .seat .count { color:var(--gold); font-weight:800; font-size:16px; line-height:1.4; }
    .seat .badge { font-size:10px; color:rgba(247,241,223,.55); margin-top:2px; }

    #table { display:grid; grid-template-columns:minmax(0,1fr) min(300px,30vw); gap:12px; min-height:0; padding:10px 12px; }

    #desk {
      min-height:200px; border:2px solid rgba(243,211,122,.2); border-radius:18px;
      background:radial-gradient(ellipse at center, rgba(30,82,48,.9) 0%, rgba(18,53,31,.95) 100%);
      box-shadow:inset 0 0 40px rgba(0,0,0,.4), 0 0 0 1px rgba(243,211,122,.06);
      display:flex; align-items:center; justify-content:center; align-content:center;
      flex-wrap:wrap; gap:14px; padding:20px; overflow:auto; position:relative;
    }
    #desk::before { content:''; position:absolute; inset:8px; border:1px solid rgba(243,211,122,.06); border-radius:12px; pointer-events:none; }
    #desk.empty::after { content:"♠  ♥  ♦  ♣"; color:rgba(243,211,122,.1); font-size:22px; letter-spacing:10px; font-family:'Cinzel',serif; }

    .desk-card-wrap { display:flex; flex-direction:column; align-items:center; gap:5px; animation:dealIn .4s cubic-bezier(.22,1,.36,1); }
    @keyframes dealIn { from{opacity:0;transform:translateY(-35px) rotate(-10deg) scale(.75)} to{opacity:1;transform:none} }
    .played-by { font-size:10px; color:rgba(247,241,223,.65); font-family:'Cinzel',serif; }

    /* ── Desk card scaling: more cards = larger size ── */
    /* Applied dynamically via JS data attribute */
    #desk[data-pile="1"] .card  { --card-w:110px; --card-h:154px; font-size:1.35em; }
    #desk[data-pile="1"] .card .suit { font-size:44px; }
    #desk[data-pile="2"] .card  { --card-w:96px;  --card-h:134px; font-size:1.2em; }
    #desk[data-pile="2"] .card .suit { font-size:38px; }
    #desk[data-pile="3"] .card  { --card-w:86px;  --card-h:120px; font-size:1.1em; }
    #desk[data-pile="3"] .card .suit { font-size:34px; }
    #desk[data-pile="4"] .card  { --card-w:78px;  --card-h:108px; font-size:1em; }
    /* 5+ uses default card size */

    #log { overflow:auto; padding:10px 12px; border-radius:12px; background:rgba(0,0,0,.3); border:1px solid rgba(243,211,122,.1); font-size:11.5px; line-height:1.6; }
    .log-line { padding:4px 0; border-bottom:1px solid rgba(255,255,255,.04); animation:logIn .25s ease; }
    @keyframes logIn { from{opacity:0;transform:translateX(-8px)} to{opacity:1;transform:none} }
    .log-line:first-child { color:var(--gold3); }

    #handWrap { padding:10px 14px 16px; background:rgba(0,0,0,.5); border-top:1px solid rgba(243,211,122,.18); backdrop-filter:blur(8px); }
    #you { display:flex; justify-content:space-between; align-items:center; margin-bottom:8px; }
    #youName { font-family:'Cinzel',serif; font-size:13px; color:var(--gold); font-weight:700; }
    #turnHint { font-size:12px; color:rgba(247,241,223,.6); font-style:italic; transition:color .3s; }
    #turnHint.active { color:#7fff7f; font-style:normal; font-weight:700; }
    #hand { display:flex; gap:5px; min-height:112px; overflow-x:auto; align-items:flex-end; padding:8px 2px 12px; scrollbar-width:thin; scrollbar-color:rgba(243,211,122,.3) transparent; }

    /* ── Cards ── */
    .card {
      width:var(--card-w); height:var(--card-h); flex:0 0 auto;
      border:1px solid rgba(0,0,0,.3); border-radius:10px;
      background:linear-gradient(160deg,#fffdf5 0%,#f5ead8 100%);
      color:#1a1a1a; box-shadow:0 6px 18px rgba(0,0,0,.45),inset 0 1px 0 rgba(255,255,255,.8);
      position:relative; display:grid; grid-template-rows:auto 1fr auto;
      padding:5px 6px; user-select:none;
      transition:transform .2s cubic-bezier(.22,1,.36,1),box-shadow .2s, width .3s ease, height .3s ease;
      cursor:default;
    }
    .card::after { content:''; position:absolute; inset:3px; border:1px solid rgba(0,0,0,.06); border-radius:7px; pointer-events:none; }
    .card.red { color:#c72235; }
    .card.legal {
      transform:translateY(-14px);
      box-shadow:0 16px 32px rgba(0,0,0,.5), 0 0 0 3px var(--gold), 0 0 22px rgba(243,211,122,.5);
      cursor:pointer; animation:cardFloat 2s ease-in-out infinite;
    }
    @keyframes cardFloat { 0%,100%{transform:translateY(-14px)} 50%{transform:translateY(-18px)} }
    .card.legal:hover { transform:translateY(-22px) scale(1.06) !important; box-shadow:0 24px 44px rgba(0,0,0,.6),0 0 0 3px var(--gold3),0 0 34px rgba(243,211,122,.65); animation:none; }
    .card.disabled { opacity:.26; filter:grayscale(.5) blur(.3px); cursor:not-allowed; transform:none !important; animation:none !important; }
    .card.played-card { cursor:default; animation:none; }
    .rank { font-family:'Cinzel',serif; font-weight:700; font-size:12px; line-height:1.15; }
    .suit { font-size:28px; place-self:center; line-height:1; }
    .bottom { transform:rotate(180deg); }
    .card-deal { animation:handDeal .45s cubic-bezier(.22,1,.36,1) both; }
    @keyframes handDeal { from{opacity:0;transform:translateY(50px) scale(.8) rotate(12deg)} to{opacity:1;transform:none} }

    /* ── Overlay ── */
    #overlay { position:fixed; inset:0; z-index:100; background:rgba(0,0,0,.88); display:none; place-items:center; backdrop-filter:blur(8px); }
    #overlay.show { display:grid; }
    .modal { width:min(400px,92vw); background:rgba(5,18,10,.97); border:1px solid rgba(243,211,122,.4); border-radius:18px; padding:36px 32px; text-align:center; box-shadow:0 0 60px rgba(243,211,122,.2); animation:modalIn .4s cubic-bezier(.22,1,.36,1); }
    @keyframes modalIn { from{opacity:0;transform:scale(.82)} to{opacity:1;transform:none} }
    .modal h2 { font-family:'Cinzel Decorative',serif; font-size:22px; color:var(--gold); margin-bottom:16px; }
    .modal p { color:rgba(247,241,223,.75); margin-bottom:20px; line-height:1.7; }

    /* ── Toast ── */
    .toast {
      position:fixed; left:50%; top:70px; transform:translateX(-50%) translateY(-10px);
      opacity:0; pointer-events:none; transition:opacity .25s,transform .25s;
      background:rgba(5,18,10,.97); border:1px solid rgba(243,211,122,.4);
      color:var(--gold3); padding:10px 20px; border-radius:999px; z-index:50;
      font-family:'Cinzel',serif; font-size:13px;
      box-shadow:0 8px 28px rgba(0,0,0,.5); white-space:nowrap;
    }
    .toast.show { opacity:1; transform:translateX(-50%) translateY(0); }

    /* ── Suit break flash ── */
    #suitBreakFlash { position:fixed; inset:0; z-index:90; pointer-events:none; opacity:0; }
    #suitBreakFlash.fire { animation:breakFlash .9s ease-out forwards; background:radial-gradient(ellipse at center,rgba(200,30,30,.4) 0%,transparent 70%); }
    @keyframes breakFlash { 0%{opacity:0} 18%{opacity:1} 100%{opacity:0} }

    /* ── Confetti ── */
    .confetti-piece { position:fixed; pointer-events:none; z-index:200; border-radius:2px; animation:confettiFall linear forwards; }
    @keyframes confettiFall { 0%{opacity:1;transform:translateY(0) rotate(0deg)} 100%{opacity:0;transform:translateY(100vh) rotate(720deg)} }

    ::-webkit-scrollbar { width:5px; height:5px; }
    ::-webkit-scrollbar-track { background:transparent; }
    ::-webkit-scrollbar-thumb { background:rgba(243,211,122,.25); border-radius:10px; }

    @media(max-width:760px){
      body{overflow:auto}
      #game{min-height:100vh;height:auto}
      #table{grid-template-columns:1fr}
      #log{max-height:130px}
      :root{--card-w:56px;--card-h:82px}
      .suit{font-size:22px}
      #topbar{grid-template-columns:1fr;text-align:center}
      #connection{text-align:center}
    }
  </style>
</head>
<body>
  <div id="bg"></div>

  <script>
    for(let i=0;i<20;i++){
      const p=document.createElement('div');
      p.className='particle';
      p.style.cssText=`left:${Math.random()*100}%;bottom:${Math.random()*15}%;width:${Math.random()*3+1}px;height:${Math.random()*3+1}px;background:${Math.random()>.5?'#f3d37a':'#7fff7f'};animation-duration:${9+Math.random()*14}s;animation-delay:${Math.random()*10}s`;
      document.body.appendChild(p);
    }
  </script>

  <section id="lobby">
    <div class="panel">
      <h1>Bhabi Devar</h1>
      <p class="subtitle">The Classic Indian Card Game</p>

      <div id="nameStep">
        <h2>Welcome, Player</h2>
        <label for="nameInput">Your Name</label>
        <input id="nameInput" maxlength="20" autocomplete="off" placeholder="Enter your name…">
        <button class="btn" id="continueBtn">Continue →</button>
      </div>

      <div id="choiceStep" class="hidden">
        <h2>Hello, <span id="welcomeName" style="color:var(--gold3)"></span> !</h2>
        <button class="btn" id="createBtn">✦ Create Room</button>
        <label for="roomInput">Join Existing Room</label>
        <div class="row">
          <input id="roomInput" maxlength="6" autocomplete="off" placeholder="ROOM CODE">
          <button class="btn secondary" id="joinBtn" style="width:120px;margin-top:0">Join →</button>
        </div>
      </div>

      <div id="waitingStep" class="hidden">
        <h2>Room Ready</h2>
        <div class="code" id="roomCode"></div>
        <div id="waitingPlayers" style="text-align:center;color:rgba(247,241,223,.7);font-size:13px;margin:10px 0"></div>
        <button class="btn hidden" id="startBtn">⚡ Start Game</button>
        <p style="text-align:center;color:rgba(247,241,223,.4);font-size:12px;margin-top:12px">Share code · Need 2–4 players</p>
      </div>

      <div class="error" id="lobbyError"></div>
    </div>
  </section>

  <section id="game">
    <header id="topbar">
      <div id="title">Bhabi Devar</div>
      <div id="status">Waiting…</div>
      <div style="display:flex;align-items:center;justify-content:flex-end;gap:6px">
        <button id="muteBtn" title="Toggle sound">🔊</button>
        <div id="connection">offline</div>
      </div>
    </header>
    <div id="players"></div>
    <main id="table">
      <div id="desk" class="empty"></div>
      <div id="log"></div>
    </main>
    <footer id="handWrap">
      <div id="you"><span id="youName">You</span><span id="turnHint">Waiting…</span></div>
      <div id="hand"></div>
    </footer>
  </section>

  <div id="overlay"><div class="modal" id="modalContent"></div></div>
  <div class="toast" id="toast"></div>
  <div id="suitBreakFlash"></div>

  <script src="https://cdnjs.cloudflare.com/ajax/libs/tone/14.8.49/Tone.js"></script>
  <script>
  // ═══════════════════════════════════
  // AUDIO ENGINE
  // ═══════════════════════════════════
  let audioStarted=false, muted=false, bgStarted=false, bgLoop=null;

  async function ensureAudio(){
    if(!audioStarted){ await Tone.start(); audioStarted=true; }
  }

  function buildBgMusic(){
    if(bgStarted) return;
    const reverb=new Tone.Reverb({decay:3.5,wet:.45}).toDestination();
    const delay=new Tone.FeedbackDelay("8n",.18).connect(reverb);
    const melody=new Tone.PolySynth(Tone.Synth,{
      oscillator:{type:"triangle"},
      envelope:{attack:.05,decay:.35,sustain:.1,release:1.4},volume:-23
    }).connect(delay);
    const bass=new Tone.Synth({
      oscillator:{type:"sine"},
      envelope:{attack:.12,decay:.6,sustain:.15,release:1.2},volume:-30
    }).connect(reverb);
    const notes=["E3","G3","A3","B3","D4","E4","G4","A4","B4","A4","G4","E4","D4","B3","A3","G3"];
    const bassNotes=["A2","A2","E2","A2","G2","A2","A2","E2"];
    let mi=0,bi=0;
    bgLoop=new Tone.Sequence((time,step)=>{
      if(muted)return;
      if(step%2===0){ melody.triggerAttackRelease(notes[mi%notes.length],"8n",time,.3+Math.random()*.25); mi++; }
      if(step%4===0){ bass.triggerAttackRelease(bassNotes[bi%bassNotes.length],"4n",time,.45); bi++; }
    },[0,1,2,3,4,5,6,7],"8n");
    Tone.getTransport().bpm.value=88;
    bgLoop.start(0);
    Tone.getTransport().start();
    bgStarted=true;
  }

  function sfxClick(){
    if(muted)return;
    const s=new Tone.Synth({oscillator:{type:"triangle"},envelope:{attack:.001,decay:.06,sustain:0,release:.04},volume:-22}).toDestination();
    s.triggerAttackRelease("G5","64n");
    setTimeout(()=>s.dispose(),300);
  }
  function sfxCardPlay(){
    if(muted)return;
    const n=new Tone.NoiseSynth({noise:{type:"white"},envelope:{attack:.001,decay:.07,sustain:0,release:.04},volume:-16}).toDestination();
    const f=new Tone.Filter(3200,"bandpass").toDestination();
    n.connect(f); n.triggerAttackRelease("32n");
    setTimeout(()=>{n.dispose();f.dispose();},300);
  }
  function sfxCardDeal(){
    if(muted)return;
    const s=new Tone.Synth({oscillator:{type:"sawtooth"},envelope:{attack:.001,decay:.1,sustain:0,release:.08},volume:-26}).toDestination();
    s.triggerAttackRelease("C5","32n");
    setTimeout(()=>s.dispose(),400);
  }

  // ─── SUIT BREAK SOUND ──────────────────────────────────────────────────────
  // Called directly whenever suit_broken flag arrives in state — guaranteed to fire.
  function sfxSuitBreak(){
    if(muted)return;
    ensureAudio().then(()=>{
      try {
        const crash=new Tone.NoiseSynth({noise:{type:"pink"},envelope:{attack:.01,decay:.9,sustain:.1,release:.6},volume:-9}).toDestination();
        const dist=new Tone.Distortion(.65).toDestination();
        crash.connect(dist); crash.triggerAttackRelease("4n");
        const stab=new Tone.PolySynth(Tone.Synth).toDestination();
        stab.set({volume:-14,oscillator:{type:"sawtooth"},envelope:{attack:.01,decay:.6,sustain:0,release:.4}});
        stab.triggerAttackRelease(["C3","Eb3","Gb3"],"8n");
        setTimeout(()=>{crash.dispose();dist.dispose();stab.dispose();},2200);
      } catch(e){ console.warn("sfxSuitBreak error",e); }
    });
  }

  function sfxPickup(){
    if(muted)return;
    const s=new Tone.PolySynth(Tone.Synth).toDestination();
    s.set({volume:-19,oscillator:{type:"sine"},envelope:{attack:.05,decay:.55,sustain:0,release:.35}});
    s.triggerAttackRelease(["A2","C3","Eb3"],"4n");
    setTimeout(()=>s.dispose(),1600);
  }
  function sfxJoin(){
    if(muted)return;
    const s=new Tone.Synth({oscillator:{type:"triangle"},envelope:{attack:.01,decay:.2,sustain:.1,release:.3},volume:-17}).toDestination();
    ["C5","E5","G5"].forEach((n,i)=>setTimeout(()=>s.triggerAttackRelease(n,"16n"),i*100));
    setTimeout(()=>s.dispose(),1000);
  }
  function sfxYourTurn(){
    if(muted)return;
    const s=new Tone.Synth({oscillator:{type:"triangle"},envelope:{attack:.01,decay:.18,sustain:.05,release:.22},volume:-19}).toDestination();
    ["G4","B4"].forEach((n,i)=>setTimeout(()=>s.triggerAttackRelease(n,"16n"),i*130));
    setTimeout(()=>s.dispose(),800);
  }
  function sfxGameStart(){
    if(muted)return;
    const s=new Tone.PolySynth(Tone.Synth).toDestination();
    s.set({volume:-12,oscillator:{type:"sawtooth"},envelope:{attack:.02,decay:.3,sustain:.2,release:.7}});
    [["C4","G4"],["F4","A4"],["G4","B4"],["C5","E5","G5"]].forEach((ch,i)=>setTimeout(()=>s.triggerAttackRelease(ch,"8n"),i*190));
    setTimeout(()=>s.dispose(),2200);
  }
  function sfxWin(){
    if(muted)return;
    const s=new Tone.PolySynth(Tone.Synth).toDestination();
    s.set({volume:-12,oscillator:{type:"triangle"},envelope:{attack:.02,decay:.4,sustain:.3,release:.9}});
    [["C4","E4","G4"],["E4","G4","B4"],["G4","B4","D5"],["C5","E5","G5"]].forEach((ch,i)=>setTimeout(()=>s.triggerAttackRelease(ch,"8n"),i*210));
    setTimeout(()=>s.dispose(),2500);
  }

  document.getElementById('muteBtn').addEventListener('click',()=>{
    muted=!muted;
    document.getElementById('muteBtn').textContent=muted?'🔇':'🔊';
    if(bgStarted){ if(muted)Tone.getTransport().pause(); else Tone.getTransport().start(); }
  });

  // Button ripple + audio boot
  document.addEventListener('click',async e=>{
    const btn=e.target.closest('.btn,button');
    if(!btn)return;
    await ensureAudio();
    if(!bgStarted&&!muted)buildBgMusic();
    sfxClick();
    const rect=btn.getBoundingClientRect();
    const r=document.createElement('span');
    r.className='btn-ripple';
    const size=Math.max(rect.width,rect.height);
    r.style.cssText=`width:${size}px;height:${size}px;left:${e.clientX-rect.left-size/2}px;top:${e.clientY-rect.top-size/2}px`;
    btn.appendChild(r);
    setTimeout(()=>r.remove(),600);
  });

  function fireConfetti(count=70){
    const colors=['#f3d37a','#ff6b6b','#51cf66','#74c0fc','#f06595','#ffe066','#a9e34b'];
    for(let i=0;i<count;i++){
      const c=document.createElement('div');
      c.className='confetti-piece';
      c.style.cssText=`left:${Math.random()*100}vw;top:-10px;background:${colors[Math.floor(Math.random()*colors.length)]};width:${6+Math.random()*10}px;height:${6+Math.random()*10}px;border-radius:${Math.random()>.5?'50%':'2px'};animation-duration:${2+Math.random()*3}s;animation-delay:${Math.random()*.9}s`;
      document.body.appendChild(c);
      setTimeout(()=>c.remove(),5500);
    }
  }

  // ═══════════════════════════════════
  // GAME STATE
  // ═══════════════════════════════════
  const SESSION_KEY="bhabiDevarPy";
  const suitSymbol={spades:"♠",hearts:"♥",diamonds:"♦",clubs:"♣"};
  const redSuits=new Set(["hearts","diamonds"]);
  let ws=null,pollTimer=null,roomId=null,playerId=null,playerName="",isHost=false;
  let lastVersion=-1,latestState=null,busyPlay=false,wasMyTurn=false,prevLogLen=0;

  // Track previous suit-broken event version to avoid replaying on re-render
  let lastSuitBrokenVersion = -1;

  const $=id=>document.getElementById(id);
  const api=p=>`${location.origin}${p}`;
  const wsUrl=p=>`${location.origin.replace(/^http/,"ws")}${p}`;
  const sameCard=(a,b)=>a&&b&&a.suit===b.suit&&a.rank===b.rank;

  function toast(msg,ms=2200){
    const el=$("toast");
    el.textContent=msg; el.classList.add("show");
    clearTimeout(el._t); el._t=setTimeout(()=>el.classList.remove("show"),ms);
  }
  function saveSession(){sessionStorage.setItem(SESSION_KEY,JSON.stringify({roomId,playerId,playerName,isHost,savedAt:Date.now()}));}
  function loadSession(){try{const r=sessionStorage.getItem(SESSION_KEY);if(!r)return null;const s=JSON.parse(r);if(Date.now()-s.savedAt>7200000)return null;return s;}catch{return null;}}
  function showLobbyError(msg){$("lobbyError").textContent=msg;}
  function setConnection(t){$("connection").textContent=t;}
  async function fetchJson(path,opts){const r=await fetch(api(path),opts);return r.json();}

  async function refreshState(force=false){
    if(!roomId||!playerId)return;
    try{const s=await fetchJson(`/state/${roomId}/${playerId}`,{cache:"no-store"});if(!s.error)renderState(s,force);}
    catch{setConnection("retrying…");}
  }
  function startPolling(){if(pollTimer)return;pollTimer=setInterval(()=>refreshState(false),1200);}
  function stopPolling(){clearInterval(pollTimer);pollTimer=null;}

  function connectWebSocket(){
    if(ws){ws.onclose=null;ws.close();}
    ws=new WebSocket(wsUrl(`/ws/${roomId}/${playerId}`));
    ws.onopen=()=>{setConnection("● live");startPolling();refreshState(true);};
    ws.onmessage=e=>{
      const m=JSON.parse(e.data);
      if(m.type==="state")renderState(m.data,false);
      if(m.type==="error")toast("⚠ "+m.message);
      if(m.type==="ping")send({type:"pong"});
    };
    ws.onerror=()=>setConnection("error");
    ws.onclose=()=>{setConnection("reconnecting…");setTimeout(()=>{if(roomId&&playerId)connectWebSocket();},900);};
  }

  function send(payload){
    if(ws&&ws.readyState===WebSocket.OPEN)ws.send(JSON.stringify(payload));
    else connectWebSocket();
    setTimeout(()=>refreshState(true),150);
    setTimeout(()=>refreshState(true),550);
  }

  function cardElement(card,classes="",onClick=null,dealDelay=0){
    const el=document.createElement("div");
    el.className=`card ${redSuits.has(card.suit)?"red":""} ${classes}`;
    if(dealDelay>0)el.style.animationDelay=`${dealDelay}ms`;
    el.innerHTML=`<div class="rank">${card.rank}<br>${suitSymbol[card.suit]}</div><div class="suit">${suitSymbol[card.suit]}</div><div class="rank bottom">${card.rank}<br>${suitSymbol[card.suit]}</div>`;
    if(onClick)el.addEventListener("click",onClick);
    return el;
  }

  function renderState(state,force){
    if(!force&&state.version<=lastVersion)return;
    const isNew=state.version>lastVersion;
    lastVersion=state.version; latestState=state; busyPlay=false;

    if(!state.game_started){renderWaiting(state);return;}

    $("lobby").classList.add("hidden");
    $("game").classList.add("active");
    saveSession();

    const me=state.players.find(p=>p.id===playerId);
    const isMyTurn=state.current_player_id===playerId&&!me?.finished;
    const justMyTurn=isMyTurn&&!wasMyTurn&&isNew;
    wasMyTurn=isMyTurn;

    if(justMyTurn){sfxYourTurn();toast("🎯 Your turn!");}

    // ── SUIT BREAK: driven by state flag, not log parsing ──
    // suit_broken_version is set by server on every suit break event (unique per break)
    if(isNew && state.suit_broken_version && state.suit_broken_version !== lastSuitBrokenVersion){
      lastSuitBrokenVersion = state.suit_broken_version;
      sfxSuitBreak();
      const fl=$("suitBreakFlash");
      fl.classList.remove("fire"); void fl.offsetWidth; fl.classList.add("fire");
      toast("💥 Suit Broken!");
    }

    // Scan latest log entries for OTHER audio events (pickup, card play, deal)
    if(isNew&&state.log.length>prevLogLen){
      const newLines=state.log.slice(prevLogLen);
      for(const line of newLines){
        if(line.includes("💔")){ sfxPickup(); }
        else if(line.includes("🃏")&&!justMyTurn){ sfxCardPlay(); }
        else if(line.includes("▶️")&&line.includes("leads with")){ sfxCardDeal(); }
      }
      prevLogLen=state.log.length;
    }
    if(!isNew)prevLogLen=state.log.length;

    if(state.game_over&&isNew){sfxWin();fireConfetti();showGameOver(state);}

    $("status").textContent=isMyTurn?"⚡ Your Turn":`${state.current_player_name||"…"}'s turn`;
    $("status").className=isMyTurn?"my-turn":"";
    $("youName").textContent=`You: ${playerName}`;
    $("turnHint").textContent=me?.finished?"✅ You finished":(isMyTurn?"Click a highlighted card":"Waiting for others…");
    $("turnHint").className=isMyTurn?"active":"";

    renderPlayers(state);
    renderDesk(state);
    renderHand(state,me,isMyTurn);
    renderLog(state);
  }

  function renderWaiting(state){
    $("waitingPlayers").innerHTML=state.players.map(p=>`<div style="padding:3px 0">${p.id===playerId?`<strong style="color:var(--gold3)">${p.name} (You)</strong>`:p.name}</div>`).join("");
    $("startBtn").classList.toggle("hidden",!isHost||state.players.length<2);
  }

  function renderPlayers(state){
    const c=$("players"); c.innerHTML="";
    for(const p of state.players){
      const s=document.createElement("div");
      s.className=["seat",state.current_player_id===p.id?"turn":"",state.played_this_round?.includes(p.id)?"played":"",p.finished?"finished":""].filter(Boolean).join(" ");
      s.innerHTML=`<div class="sname">${p.name}${p.id===playerId?" ★":""}</div><div class="count">${p.card_count}</div><div class="badge">${p.finished?`#${p.finish_rank} Done`:"cards"}</div>`;
      c.appendChild(s);
    }
  }

  function renderDesk(state){
    const desk=$("desk"); desk.innerHTML="";
    const pile=state.current_pile||[];
    desk.classList.toggle("empty",pile.length===0);

    // ── Scale cards based on pile size (1 card = biggest, 4+ = normal) ──
    const pileAttr = Math.min(pile.length, 5); // cap at 5 for CSS attribute selector
    desk.setAttribute("data-pile", pile.length > 0 ? pileAttr : "");

    pile.forEach(entry=>{
      const p=state.players.find(p=>p.id===entry.player_id);
      const wrap=document.createElement("div"); wrap.className="desk-card-wrap";
      wrap.appendChild(cardElement(entry.card,"played-card"));
      const by=document.createElement("div"); by.className="played-by"; by.textContent=p?p.name:"?";
      wrap.appendChild(by); desk.appendChild(wrap);
    });
  }

  function renderHand(state,me,isMyTurn){
    const hand=$("hand"); hand.innerHTML="";
    const legal=state.legal_cards||[];
    (me?.hand||[]).forEach((card,i)=>{
      const isLegal=isMyTurn&&legal.some(lc=>sameCard(lc,card));
      hand.appendChild(cardElement(card,`card-deal ${isLegal?"legal":"disabled"}`,isLegal?()=>playCard(card):null,i*40));
    });
  }

  function renderLog(state){
    const log=$("log");
    const atBottom=log.scrollHeight-log.scrollTop<log.clientHeight+40;
    log.innerHTML=(state.log||[]).map(l=>`<div class="log-line">${l}</div>`).join("");
    if(atBottom)log.scrollTop=log.scrollHeight;
  }

  function playCard(card){
    if(busyPlay)return; busyPlay=true;
    sfxCardPlay();
    send({type:"play_card",card});
  }

  function showGameOver(state){
    const order=state.winner_order||[];
    const rows=order.map((pid,i)=>{
      const p=state.players.find(p=>p.id===pid);
      const icon=i===0?"🏆":i===order.length-1?"😂":"🥈";
      return `${icon} ${p?p.name:"?"}`;
    }).join("<br>");
    $("modalContent").innerHTML=`<h2>Game Over!</h2><p>${rows}</p><p style="color:rgba(247,241,223,.5);font-size:12px;margin-top:8px">Last player is the Bhabi 😂</p><button class="btn" onclick="restartGame()">↺ Play Again</button>`;
    $("overlay").classList.add("show");
  }
  window.restartGame=()=>{ $("overlay").classList.remove("show"); send({type:"restart"}); };

  async function createRoom(){
    showLobbyError(""); await ensureAudio();
    if(!bgStarted&&!muted)buildBgMusic();
    const data=await fetchJson("/create-room",{method:"POST"});
    roomId=data.room_id; isHost=true; await joinRoom(roomId);
  }

  async function joinRoom(code=$("roomInput").value.trim().toUpperCase()){
    showLobbyError("");
    if(!code){showLobbyError("Enter a room code.");return;}
    const data=await fetchJson(`/join-room/${code}`,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({name:playerName||"Player"})});
    if(data.error){showLobbyError(data.error);return;}
    roomId=data.room_id; playerId=data.player_id; lastVersion=-1;
    saveSession(); sfxJoin();
    $("choiceStep").classList.add("hidden"); $("waitingStep").classList.remove("hidden");
    $("roomCode").textContent=roomId;
    connectWebSocket(); startPolling(); refreshState(true);
  }

  function continueWithName(){
    const name=$("nameInput").value.trim();
    if(!name){showLobbyError("Please enter your name.");return;}
    playerName=name;
    $("nameStep").classList.add("hidden"); $("choiceStep").classList.remove("hidden");
    $("welcomeName").textContent=playerName; showLobbyError("");
  }

  $("continueBtn").addEventListener("click",continueWithName);
  $("nameInput").addEventListener("keydown",e=>{if(e.key==="Enter")continueWithName();});
  $("createBtn").addEventListener("click",createRoom);
  $("joinBtn").addEventListener("click",()=>joinRoom());
  $("roomInput").addEventListener("input",e=>{e.target.value=e.target.value.toUpperCase().replace(/[^A-Z0-9]/g,"");});
  $("roomInput").addEventListener("keydown",e=>{if(e.key==="Enter")joinRoom();});
  $("startBtn").addEventListener("click",async()=>{
    await ensureAudio();
    if(!bgStarted&&!muted)buildBgMusic();
    sfxGameStart();
    send({type:"start_game"});
  });
  document.addEventListener("visibilitychange",()=>{if(!document.hidden)refreshState(true);});

  const session=loadSession();
  if(session?.roomId&&session?.playerId){
    roomId=session.roomId; playerId=session.playerId;
    playerName=session.playerName; isHost=session.isHost;
    $("nameStep").classList.add("hidden"); $("choiceStep").classList.add("hidden");
    $("waitingStep").classList.remove("hidden"); $("roomCode").textContent=roomId;
    connectWebSocket(); startPolling(); refreshState(true);
  }
  </script>
</body>
</html>
"""

# ─── Card constants ───────────────────────────────────────────────────────────
SUITS = ["spades", "hearts", "diamonds", "clubs"]
RANKS = ["2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K", "A"]
RANK_ORDER = {r: i for i, r in enumerate(RANKS)}

def card_value(card): return RANK_ORDER[card["rank"]]
def make_deck():
    deck=[{"suit":s,"rank":r} for s in SUITS for r in RANKS]
    random.shuffle(deck); return deck

@dataclass
class Player:
    id: str; name: str
    hand: List[dict] = field(default_factory=list)
    finished: bool = False; finish_rank: Optional[int] = None

@dataclass
class Room:
    id: str
    players: List[Player] = field(default_factory=list)
    game_started: bool = False; version: int = 0
    current_suit: Optional[str] = None
    current_pile: List[dict] = field(default_factory=list)
    desk_pile: List[dict] = field(default_factory=list)
    current_player_index: int = 0
    current_round_order: List[str] = field(default_factory=list)
    played_this_round: List[str] = field(default_factory=list)
    seat_order: List[str] = field(default_factory=list)
    finish_count: int = 0; game_over: bool = False
    winner_order: List[str] = field(default_factory=list)
    waiting_for_start: bool = True; spade_ace_holder: Optional[str] = None
    phase: str = "waiting_first_card"
    log: List[str] = field(default_factory=list)
    max_players: int = 4
    # New: monotonically-increasing version stamp set every time a suit is broken.
    # The frontend compares this against its last seen value to fire the sound exactly once.
    suit_broken_version: int = 0

rooms: Dict[str, Room] = {}
connections: Dict[str, Dict[str, WebSocket]] = {}

def active_players(room): return [p for p in room.players if not p.finished]
def get_player(room, pid): return next((p for p in room.players if p.id==pid), None)
def sort_hand(hand):
    so={"spades":0,"hearts":1,"diamonds":2,"clubs":3}
    return sorted(hand, key=lambda c:(so[c["suit"]],RANK_ORDER[c["rank"]]))
def find_player_index(room, pid): return next((i for i,p in enumerate(room.players) if p.id==pid), -1)

def next_active_index_after(room, from_index):
    n=len(room.players); idx=(from_index+1)%n
    for _ in range(n):
        if not room.players[idx].finished: return idx
        idx=(idx+1)%n
    return from_index

def next_active_in_seat_order_after(room, pid):
    n=len(room.seat_order)
    try: sp=room.seat_order.index(pid)
    except ValueError: return next_active_index_after(room, find_player_index(room,pid))
    for i in range(1,n+1):
        cpid=room.seat_order[(sp+i)%n]; p=get_player(room,cpid)
        if p and not p.finished: return find_player_index(room,cpid)
    return find_player_index(room,pid)

def next_pending_in_round(room, after_pid):
    pending=[pid for pid in room.current_round_order if pid not in room.played_this_round]
    if not pending: return room.current_player_index
    try: pos=room.current_round_order.index(after_pid)
    except ValueError: pos=-1
    n=len(room.current_round_order)
    for i in range(1,n+1):
        c=room.current_round_order[(pos+i)%n]
        if c in pending: return find_player_index(room,c)
    return room.current_player_index

def add_log(room, msg):
    room.version+=1; room.log.append(msg)
    if len(room.log)>200: room.log=room.log[-200:]

def get_legal_cards(room, player):
    if room.phase=="waiting_first_card": return [c for c in player.hand if c["suit"]=="spades" and c["rank"]=="A"]
    if room.phase=="round_resolved": return list(player.hand)
    if room.phase=="round_in_progress":
        if not room.current_suit: return list(player.hand)
        sc=[c for c in player.hand if c["suit"]==room.current_suit]
        return sc if sc else list(player.hand)
    return list(player.hand)

def round_complete(room):
    return bool(room.current_round_order) and all(pid in room.played_this_round for pid in room.current_round_order)

def start_game(room):
    deck=make_deck(); n=len(room.players)
    for i,p in enumerate(room.players):
        p.hand=sort_hand(deck[i::n]); p.finished=False; p.finish_rank=None
    room.finish_count=0; room.game_over=False; room.winner_order=[]
    room.current_pile=[]; room.desk_pile=[]; room.played_this_round=[]
    room.current_round_order=[]; room.seat_order=[p.id for p in room.players]
    room.current_suit=None; room.waiting_for_start=True
    room.game_started=True; room.phase="waiting_first_card"
    room.suit_broken_version=0
    for i,p in enumerate(room.players):
        for c in p.hand:
            if c["suit"]=="spades" and c["rank"]=="A":
                room.spade_ace_holder=p.id; room.current_player_index=i
                add_log(room,f"🃏 Game started! {p.name} has Ace of Spades."); return
    add_log(room,"Error: Ace of Spades not found!")

def begin_round(room, leader_index):
    active_ids={p.id for p in active_players(room)}
    n=len(room.seat_order); lpid=room.players[leader_index].id
    try: sp=room.seat_order.index(lpid)
    except ValueError: sp=0
    ordered=[]
    for i in range(n):
        pid=room.seat_order[(sp+i)%n]
        if pid in active_ids: ordered.append(pid)
    room.current_round_order=ordered; room.played_this_round=[]
    room.current_pile=[]; room.current_suit=None
    room.phase="round_in_progress"; room.current_player_index=leader_index

def resolve_round(room):
    pile=room.current_pile
    if not pile: return
    suit_cards=[e for e in pile if e["card"]["suit"]==room.current_suit]
    all_followed=len(suit_cards)==len(pile)
    if all_followed:
        best=max(suit_cards,key=lambda e:card_value(e["card"]))
        winner=get_player(room,best["player_id"])
        add_log(room,f"✅ All followed! {winner.name} wins with {best['card']['rank']} of {room.current_suit}.")
        next_leader_idx=find_player_index(room,best["player_id"])
    else:
        if suit_cards:
            best=max(suit_cards,key=lambda e:card_value(e["card"]))
            loser=get_player(room,best["player_id"])
            loser.hand.extend([e["card"] for e in pile]); loser.hand=sort_hand(loser.hand)
            add_log(room,f"💔 Suit broken! {loser.name} picks up {len(pile)} cards (had highest {room.current_suit}: {best['card']['rank']}).")
        first_breaker=next((e for e in pile if e["card"]["suit"]!=room.current_suit),None)
        if first_breaker:
            bpid=first_breaker["player_id"]
            add_log(room,f"▶️ Next round starts after {get_player(room,bpid).name}.")
            next_leader_idx=next_active_in_seat_order_after(room,bpid)
        else:
            next_leader_idx=next_active_index_after(room,room.current_player_index)
        add_log(room,f"🎯 {room.players[next_leader_idx].name} leads next round.")
    room.current_pile=[]; room.played_this_round=[]; room.current_round_order=[]
    room.current_suit=None; room.phase="round_resolved"
    check_finish(room)
    if not room.game_over:
        if room.players[next_leader_idx].finished:
            next_leader_idx=next_active_in_seat_order_after(room,room.players[next_leader_idx].id)
        room.current_player_index=next_leader_idx

def check_finish(room):
    changed=True
    while changed:
        changed=False
        for p in room.players:
            if not p.finished and len(p.hand)==0:
                room.finish_count+=1; p.finished=True; p.finish_rank=room.finish_count
                room.winner_order.append(p.id)
                add_log(room,f"🏆 {p.name} finished #{room.finish_count}!"); changed=True
    still=active_players(room)
    if len(still)<=1:
        room.game_over=True
        if still:
            loser=still[0]; loser.finished=True; loser.finish_rank=len(room.players)
            room.winner_order.append(loser.id); add_log(room,f"😂 {loser.name} is the BHABI!")
        add_log(room,"🎮 Game Over!")

def play_card(room, player_id, card):
    player=get_player(room,player_id)
    if not player: return False,"Player not found"
    if room.game_over: return False,"Game is over"
    if room.players[room.current_player_index].id!=player_id: return False,"Not your turn"
    if card not in player.hand: return False,"Card not in hand"
    if card not in get_legal_cards(room,player): return False,"Illegal card"
    player.hand.remove(card); player.hand=sort_hand(player.hand)

    if room.phase=="waiting_first_card":
        room.waiting_for_start=False; room.phase="round_in_progress"
        try: sp=room.seat_order.index(player_id)
        except ValueError: sp=0
        ordered,seen=[],set()
        for i in range(len(room.seat_order)):
            pid=room.seat_order[(sp+i)%len(room.seat_order)]; p=get_player(room,pid)
            if pid not in seen and p and (not p.finished or pid==player_id):
                seen.add(pid); ordered.append(pid)
        room.current_round_order=ordered; room.played_this_round=[player_id]
        room.current_suit="spades"; room.current_pile=[{"player_id":player_id,"card":card}]
        room.desk_pile=list(room.current_pile)
        add_log(room,f"🚀 {player.name} opens with Ace of Spades!")
        if round_complete(room): resolve_round(room)
        else: room.current_player_index=next_pending_in_round(room,player_id)

    elif room.phase=="round_resolved":
        room.desk_pile=[]; begin_round(room,find_player_index(room,player_id))
        room.current_suit=card["suit"]; room.current_pile=[{"player_id":player_id,"card":card}]
        room.desk_pile=list(room.current_pile); room.played_this_round=[player_id]
        add_log(room,f"▶️ {player.name} leads with {card['rank']} of {card['suit']}.")
        if round_complete(room): resolve_round(room)
        else: room.current_player_index=next_pending_in_round(room,player_id)

    elif room.phase=="round_in_progress":
        broken=card["suit"]!=room.current_suit
        if broken:
            # ── Increment suit_broken_version so every client detects this unique break ──
            room.suit_broken_version += 1
            add_log(room,f"💥 {player.name} breaks suit with {card['rank']} of {card['suit']}!")
        else:
            add_log(room,f"🃏 {player.name} plays {card['rank']} of {card['suit']}.")
        room.current_pile.append({"player_id":player_id,"card":card})
        room.desk_pile=list(room.current_pile); room.played_this_round.append(player_id)
        if broken:
            remaining=[pid for pid in room.current_round_order if pid not in room.played_this_round]
            if remaining: add_log(room,f"🛑 Round ends — {len(remaining)} player(s) skip.")
            room.played_this_round=list(room.current_round_order); resolve_round(room)
        elif round_complete(room): resolve_round(room)
        else: room.current_player_index=next_pending_in_round(room,player_id)

    check_finish(room)
    return True,""

def room_to_state(room, for_player_id):
    cur=room.players[room.current_player_index] if room.players else None
    req=get_player(room,for_player_id)
    legal=[]
    if req and cur and cur.id==for_player_id and not req.finished: legal=get_legal_cards(room,req)
    return {
        "room_id":room.id,"version":room.version,"game_started":room.game_started,
        "game_over":room.game_over,"winner_order":room.winner_order,
        "waiting_for_start":room.waiting_for_start,"spade_ace_holder":room.spade_ace_holder,
        "current_suit":room.current_suit,"current_pile":room.desk_pile,
        "played_this_round":room.played_this_round,"current_round_order":room.current_round_order,
        "legal_cards":legal,"current_player_id":cur.id if cur else None,
        "current_player_name":cur.name if cur else None,"phase":room.phase,"your_id":for_player_id,
        # Pass suit_broken_version so clients can detect each unique suit-break event
        "suit_broken_version": room.suit_broken_version,
        "players":[{"id":p.id,"name":p.name,"card_count":len(p.hand),"finished":p.finished,
                    "finish_rank":p.finish_rank,"hand":p.hand if p.id==for_player_id else []} for p in room.players],
        "log":room.log[-30:],
    }

async def broadcast_state(room):
    for pid,ws in list(connections.get(room.id,{}).items()):
        try: await ws.send_json({"type":"state","data":room_to_state(room,pid)})
        except Exception as e: print(f"broadcast error {pid}: {e}")

async def send_to_player(room, player_id):
    ws=connections.get(room.id,{}).get(player_id)
    if not ws: return
    try: await ws.send_json({"type":"state","data":room_to_state(room,player_id)})
    except Exception as e: print(f"send_to_player error: {e}")

async def send_error(ws, msg):
    try: await ws.send_json({"type":"error","message":msg})
    except: pass

@app.get("/", response_class=HTMLResponse)
async def index(): return HTMLResponse(FRONTEND_HTML)

@app.post("/create-room")
async def create_room():
    rid=str(uuid.uuid4())[:6].upper()
    while rid in rooms: rid=str(uuid.uuid4())[:6].upper()
    rooms[rid]=Room(id=rid); connections[rid]={}
    return {"room_id":rid}

@app.get("/room/{room_id}")
async def get_room(room_id: str):
    room=rooms.get(room_id.upper())
    if not room: return {"error":"Room not found"}
    return {"room_id":room.id,"player_count":len(room.players),"max_players":room.max_players,"game_started":room.game_started}

@app.get("/state/{room_id}/{player_id}")
async def get_state(room_id: str, player_id: str):
    room=rooms.get(room_id.upper())
    if not room: return {"error":"Room not found"}
    if not get_player(room,player_id): return {"error":"Player not found"}
    return room_to_state(room,player_id)

@app.post("/join-room/{room_id}")
async def join_room(room_id: str, body: dict):
    rid=room_id.upper(); room=rooms.get(rid)
    if not room: return {"error":"Room not found"}
    if room.game_started: return {"error":"Game already started"}
    if len(room.players)>=room.max_players: return {"error":"Room is full"}
    name=body.get("name","Player")[:20]; pid=str(uuid.uuid4())[:8]
    room.players.append(Player(id=pid,name=name))
    add_log(room,f"✅ {name} joined.")
    return {"player_id":pid,"player_name":name,"room_id":rid}

@app.websocket("/ws/{room_id}/{player_id}")
async def websocket_endpoint(ws: WebSocket, room_id: str, player_id: str):
    await ws.accept()
    rid=room_id.upper(); room=rooms.get(rid)
    if not room: await send_error(ws,"Room not found"); await ws.close(); return
    player=get_player(room,player_id)
    if not player: await send_error(ws,"Player not found"); await ws.close(); return
    if rid not in connections: connections[rid]={}
    old=connections[rid].get(player_id)
    if old and old is not ws:
        try: await old.close()
        except: pass
    connections[rid][player_id]=ws
    try: await ws.send_json({"type":"state","data":room_to_state(room,player_id)})
    except Exception as e: print(f"Init send failed {player_id}: {e}"); return
    try:
        while True:
            try: raw=await asyncio.wait_for(ws.receive_text(),timeout=30.0)
            except asyncio.TimeoutError:
                try: await ws.send_json({"type":"ping"})
                except: break
                continue
            try: data=json.loads(raw)
            except: continue
            t=data.get("type")
            if t=="pong": continue
            elif t=="ping":
                try: await ws.send_json({"type":"pong"})
                except: break
            elif t=="request_state": await send_to_player(room,player_id)
            elif t=="start_game":
                if room.game_started: await send_error(ws,"Already started"); continue
                if len(room.players)<2: await send_error(ws,"Need 2+ players"); continue
                start_game(room); await broadcast_state(room)
            elif t=="play_card":
                card=data.get("card")
                if not card: await send_error(ws,"No card"); continue
                ok,err=play_card(room,player_id,card)
                if not ok: await send_error(ws,err); await send_to_player(room,player_id)
                else: await broadcast_state(room)
            elif t=="restart":
                if room.game_over: start_game(room); await broadcast_state(room)
            elif t=="chat":
                msg=data.get("message","")[:200]
                add_log(room,f"💬 {player.name}: {msg}"); await broadcast_state(room)
    except WebSocketDisconnect: pass
    except Exception as e: print(f"WS error {player_id}: {e}")
    finally:
        if connections.get(rid,{}).get(player_id) is ws:
            connections.get(rid,{}).pop(player_id,None)
