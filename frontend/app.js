(() => {
  "use strict";
  const $ = (id) => document.getElementById(id);
  const T = {
    te: {
      tagline: "మీ వ్యవసాయ సహాయకుడు – వరి పంట కోసం", welcome: "నమస్కారం! నేను కిసాన్‌వాయిస్, మీ వ్యవసాయ నేస్తం. మీ వరి పంటలో ఏ సమస్య ఉందో మాట్లాడి లేదా టైప్ చేసి చెప్పండి. నేను కొన్ని ప్రశ్నలు అడిగి, అర్థమయ్యే సలహా ఇస్తాను.",
      placeholder: "ఇక్కడ మీ ప్రశ్న టైప్ చేయండి", send: "పంపండి", micIdle: "మాట్లాడటానికి మైక్ నొక్కండి", micOn: "వింటున్నాను… ఆపడానికి మళ్లీ నొక్కండి",
      micLabel: "మాట్లాడండి", micStop: "ఆపండి", thinking: "ఆలోచిస్తున్నాను…", demoBadge: "డెమో – నమూనా సమాధానం, నిజమైన AI కాదు", play: "వినండి", stop: "ఆపండి",
      autoplay: "సమాధానాన్ని చదివి వినిపించు", reset: "కొత్త సంభాషణ", lang: "భాష", online: "", offline: "సర్వర్‌కు కనెక్ట్ కాలేకపోయాము. టైపింగ్ ఇంకా పనిచేస్తుంది; ఇంటర్నెట్ చూసి మళ్లీ ప్రయత్నించండి.",
      noSR: "ఈ బ్రౌజర్‌లో వాయిస్ ఇన్‌పుట్ లేదు. దయచేసి టైప్ చేయండి (Chrome ఉపయోగిస్తే మంచిది).", denied: "మైక్రోఫోన్ అనుమతి ఇవ్వలేదు. బ్రౌజర్ సెట్టింగ్‌లలో అనుమతించండి, లేదా టైప్ చేయండి.",
      noSpeech: "మీ మాట వినబడలేదు. మళ్లీ ప్రయత్నించండి లేదా టైప్ చేయండి.", srLang: "ఈ పరికరంలో తెలుగు వాయిస్ ఇన్‌పుట్‌కు మద్దతు లేదు. టైప్ చేయండి లేదా English ఎంచుకోండి.",
      srOther: "వాయిస్ ఇన్‌పుట్‌లో సమస్య వచ్చింది. టైప్ చేయండి.", secure: "వాయిస్ ఇన్‌పుట్‌కు HTTPS లేదా localhost అవసరం. టైప్ చేయవచ్చు.",
      noTts: "ఈ బ్రౌజర్‌లో మాటల రూపంలో వినిపించే సదుపాయం లేదు. టెక్స్ట్ చదవండి.", noVoice: "ఈ పరికరంలో తెలుగు వాయిస్ ఇన్‌స్టాల్ కాలేదు, కాబట్టి సమాధానం వినిపించలేను. టెక్స్ట్ చదవండి.",
      netErr: "ఇంటర్నెట్ లేదా సర్వర్ సమస్య. దయచేసి మళ్లీ ప్రయత్నించండి.", goDemo: "డెమోకు మారండి", sources: "ఆధారాలు (ధృవీకరించని నమూనా నోట్స్)", mode: "మోడ్", demoBtn: "డెమో", liveBtn: "లైవ్ AI", empty: "ముందు ఏదైనా చెప్పండి లేదా టైప్ చేయండి."
    },
    en: {
      tagline: "Your farming companion – for rice crops", welcome: "Hello! I'm KisanVoice, your farming companion. Tell me about any problem in your rice crop by speaking or typing. I'll ask a few questions and then give simple, careful guidance.",
      placeholder: "Type your question here", send: "Send", micIdle: "Tap the microphone and speak", micOn: "Listening… tap again to stop",
      micLabel: "Speak", micStop: "Stop", thinking: "Thinking…", demoBadge: "DEMO – sample reply, not live AI", play: "Listen", stop: "Stop",
      autoplay: "Read replies aloud", reset: "New conversation", lang: "Language", online: "", offline: "Cannot reach the server. Typing still works; check your connection and try again.",
      noSR: "Voice input is not available in this browser. Please type instead (Chrome works best).", denied: "Microphone permission was denied. Allow it in browser settings, or type instead.",
      noSpeech: "I did not hear anything. Please try again or type.", srLang: "Voice input is not supported for this language on this device. Type, or choose another language.",
      srOther: "Voice input had a problem. Please type instead.", secure: "Voice input needs HTTPS or localhost. You can still type.",
      noTts: "Spoken replies are not supported in this browser. Please read the text.", noVoice: "No voice for this language is installed on this device, so I can't read the reply aloud. Please read the text.",
      netErr: "Network or server problem. Please try again.", goDemo: "Switch to demo", sources: "Reference notes used (unverified placeholders)", mode: "Mode", demoBtn: "Demo", liveBtn: "Live AI", empty: "Please say or type something first."
    }
  };
  const LOC = { te: "te-IN", en: "en-IN" };
  const S = { lang: "te", mode: "demo", log: [{ welcome: true, role: "assistant" }], busy: false, listening: false, speaking: -1, cfg: null };
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  const synth = "speechSynthesis" in window ? window.speechSynthesis : null;
  const t = (k) => T[S.lang][k];
  let rec = null;

  function setStatus(msg, isErr) { const el = $("status"); el.textContent = msg || ""; el.classList.toggle("err", !!isErr); }
  function notice(msg) { S.log.push({ role: "sys", text: msg }); render(); }

  function applyStrings() {
    document.documentElement.lang = S.lang;
    $("tagline").textContent = t("tagline"); $("input").placeholder = t("placeholder"); $("inputLabel").textContent = t("placeholder");
    $("send").textContent = t("send"); $("autoplayLabel").textContent = t("autoplay"); $("reset").textContent = t("reset");
    $("langLabel").textContent = t("lang"); $("modeGroup").setAttribute("aria-label", t("mode"));
    $("modeDemo").textContent = t("demoBtn"); $("modeLive").textContent = t("liveBtn");
    $("modeDemo").setAttribute("aria-pressed", S.mode === "demo"); $("modeLive").setAttribute("aria-pressed", S.mode === "live");
    updateMic(); renderChips();
  }
  function updateMic() {
    const m = $("mic");
    m.classList.toggle("on", S.listening); m.setAttribute("aria-pressed", S.listening);
    m.setAttribute("aria-label", S.listening ? t("micStop") : t("micLabel"));
    $("micHint").textContent = S.listening ? t("micOn") : t("micIdle");
    $("send").disabled = S.busy; m.disabled = S.busy;
  }
  function renderChips() {
    const box = $("chips"); box.textContent = "";
    const list = S.cfg && S.cfg.suggestions ? S.cfg.suggestions[S.lang] : [];
    if (S.log.filter((m) => m.role === "user").length) return;
    (list || []).forEach((q) => { const b = document.createElement("button"); b.type = "button"; b.className = "chip"; b.textContent = q; b.onclick = () => send(q); box.appendChild(b); });
  }

  function render() {
    const chat = $("chat"); chat.textContent = "";
    S.log.forEach((m, i) => {
      const d = document.createElement("div");
      if (m.role === "sys") {
        d.className = "msg sys"; d.textContent = m.text;
        if (m.code === "ai_not_configured") {
          const row = document.createElement("div"); row.className = "tools";
          const b = document.createElement("button"); b.type = "button"; b.className = "pill"; b.textContent = t("goDemo"); b.onclick = () => setMode("demo"); row.appendChild(b); d.appendChild(row);
        }
      } else {
        d.className = "msg " + (m.role === "user" ? "user" : "ai");
        if (m.demo) { const b = document.createElement("div"); b.className = "badge"; b.textContent = t("demoBadge"); d.appendChild(b); }
        const p = document.createElement("div"); p.textContent = m.welcome ? t("welcome") : m.text; d.appendChild(p);
        if (m.role === "assistant") {
          const row = document.createElement("div"); row.className = "tools";
          const b = document.createElement("button"); b.type = "button"; b.className = "pill";
          const on = S.speaking === i; b.textContent = (on ? "⏹ " : "🔊 ") + (on ? t("stop") : t("play"));
          b.setAttribute("aria-label", (on ? t("stop") : t("play")) + ": " + (m.welcome ? t("welcome") : m.text).slice(0, 40));
          b.onclick = () => toggleSpeak(i); row.appendChild(b); d.appendChild(row);
          if (m.sources && m.sources.length) { const s = document.createElement("div"); s.className = "src"; s.textContent = t("sources") + ": " + m.sources.map((x) => x.title).join("; "); d.appendChild(s); }
        }
      }
      chat.appendChild(d);
    });
    if (S.busy) { const ty = document.createElement("div"); ty.className = "msg ai typing"; ty.setAttribute("role", "status"); ty.setAttribute("aria-label", t("thinking")); ty.innerHTML = "<i></i><i></i><i></i>"; chat.appendChild(ty); }
    chat.scrollTop = chat.scrollHeight; renderChips();
  }

  // ---------- speech output ----------
  function pickVoice() { if (!synth) return null; return synth.getVoices().find((v) => v.lang.toLowerCase().replace("_", "-").startsWith(S.lang)) || null; }
  function stopSpeak() { if (synth) synth.cancel(); S.speaking = -1; }
  function toggleSpeak(i) {
    if (S.speaking === i) { stopSpeak(); render(); return; }
    speak(i, true);
  }
  function speak(i, explicit) {
    const m = S.log[i]; const text = m.welcome ? t("welcome") : m.text;
    if (!synth) { if (explicit) notice(t("noTts")); return; }
    const voice = pickVoice();
    if (!voice && S.lang === "te") { if (explicit || !speak.warned) { speak.warned = true; notice(t("noVoice")); } return; }
    synth.cancel();
    const u = new SpeechSynthesisUtterance(text); u.lang = LOC[S.lang]; if (voice) u.voice = voice; u.rate = 0.92;
    u.onend = u.onerror = () => { if (S.speaking === i) { S.speaking = -1; render(); } };
    S.speaking = i; render(); synth.speak(u);
  }

  // ---------- speech input ----------
  function toggleMic() {
    if (S.listening) { rec && rec.stop(); return; }
    if (!SR) return notice(t("noSR"));
    if (!window.isSecureContext) return notice(t("secure"));
    stopSpeak();
    rec = new SR(); rec.lang = LOC[S.lang]; rec.interimResults = true; rec.continuous = false; rec.maxAlternatives = 1;
    let finalText = "", err = "";
    rec.onresult = (e) => { let interim = ""; for (let i = e.resultIndex; i < e.results.length; i++) { const r = e.results[i]; if (r.isFinal) finalText += r[0].transcript; else interim += r[0].transcript; } $("input").value = (finalText + interim).trim(); };
    rec.onerror = (e) => { err = e.error || "error"; };
    rec.onend = () => {
      S.listening = false; updateMic();
      const text = (finalText || $("input").value).trim();
      if (err === "not-allowed" || err === "service-not-allowed") return notice(t("denied"));
      if (err === "language-not-supported") return notice(t("srLang"));
      if (err === "no-speech") return notice(t("noSpeech"));
      if (err && err !== "aborted") return notice(t("srOther"));
      if (!text) return notice(t("empty"));
      $("input").value = ""; send(text);
    };
    try { rec.start(); S.listening = true; updateMic(); } catch (e) { notice(t("srOther")); }
  }

  // ---------- chat ----------
  async function send(text) {
    text = (text || "").trim();
    if (!text) return setStatus(t("empty"));
    if (S.busy) return;
    setStatus(""); stopSpeak();
    S.log.push({ role: "user", text }); S.busy = true; render(); updateMic();
    const messages = S.log.filter((m) => !m.welcome && (m.role === "user" || m.role === "assistant")).map((m) => ({ role: m.role, content: m.text }));
    try {
      const r = await fetch("/api/chat", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ messages, language: S.lang, mode: S.mode }) });
      let data = {}; try { data = await r.json(); } catch (_) { /* non-JSON */ }
      if (!r.ok) { const e = data.error || {}; S.log.push({ role: "sys", text: e.message || t("netErr"), code: e.code }); }
      else { S.log.push({ role: "assistant", text: data.reply, demo: !!data.demo, sources: data.sources }); S.busy = false; render(); updateMic(); if ($("autoplay").checked) speak(S.log.length - 1, false); return; }
      setStatus("");
    } catch (_) { S.log.push({ role: "sys", text: t("netErr") }); checkHealth(); }
    S.busy = false; render(); updateMic();
  }

  function setMode(mode) { S.mode = mode; applyStrings(); }
  async function checkHealth() {
    try { const r = await fetch("/api/health", { cache: "no-store" }); if (!r.ok) throw 0; setStatus(""); return true; }
    catch (_) { setStatus(t("offline"), true); return false; }
  }

  async function init() {
    $("lang").value = S.lang;
    $("lang").onchange = (e) => { stopSpeak(); S.lang = e.target.value; if (rec && S.listening) rec.abort(); applyStrings(); render(); };
    $("modeDemo").onclick = () => setMode("demo"); $("modeLive").onclick = () => setMode("live");
    $("send").onclick = () => { const v = $("input").value; $("input").value = ""; send(v); };
    $("input").addEventListener("keydown", (e) => { if (e.key === "Enter" && !e.isComposing) { e.preventDefault(); $("send").click(); } });
    $("mic").onclick = toggleMic;
    $("reset").onclick = () => { stopSpeak(); if (rec && S.listening) rec.abort(); S.log = [{ welcome: true, role: "assistant" }]; setStatus(""); render(); };
    if (synth) { synth.onvoiceschanged = () => {}; synth.getVoices(); }
    applyStrings(); render();
    if (await checkHealth()) {
      try { const r = await fetch("/api/config"); S.cfg = await r.json(); S.mode = S.cfg.default_mode || "demo"; applyStrings(); render(); } catch (_) { /* keep defaults */ }
    }
  }
  init();
})();
