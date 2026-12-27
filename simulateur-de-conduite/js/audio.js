'use strict';
/* Son synthétisé : moteur, pneus, vent, pluie, klaxon, clignotant, voix GPS */
G.audio = {
  on: true, voice: true,
  init() {
    if (this.ctx) { this.ctx.resume(); return; } const A = window.AudioContext || window.webkitAudioContext; if (!A) return; const x = this.ctx = new A(), m = this.master = x.createGain(); m.gain.value = .5; const cp = x.createDynamicsCompressor(); m.connect(cp).connect(x.destination);
    const nb = this.nb = x.createBuffer(1, x.sampleRate * 2, x.sampleRate), d = nb.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
    const noise = (type, f, q) => { const s = x.createBufferSource(); s.buffer = nb; s.loop = true; const b = x.createBiquadFilter(); b.type = type; b.frequency.value = f; b.Q.value = q; const g = x.createGain(); g.gain.value = 0; s.connect(b).connect(g).connect(m); s.start(); return { b, g }; };
    this.wind = noise('lowpass', 500, .3); this.tyre = noise('bandpass', 950, 5); this.roll = noise('lowpass', 180, .5); this.rain = noise('highpass', 2600, .3); this.intake = noise('bandpass', 400, 1.2);
    const eg = this.eg = x.createGain(); eg.gain.value = 0; const lp = this.lp = x.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 900; const sh = x.createWaveShaper(), cv = new Float32Array(512); for (let i = 0; i < 512; i++) cv[i] = Math.tanh((i / 256 - 1) * 2.6); sh.curve = cv; sh.connect(lp).connect(eg).connect(m);
    this.osc = [[.5, 'sawtooth', .5], [1, 'sawtooth', .5], [1.5, 'triangle', .3], [2, 'square', .16], [.25, 'sine', .5]].map(([k, t, g]) => { const o = x.createOscillator(), q = x.createGain(); o.type = t; q.gain.value = g; o.connect(q).connect(sh); o.start(); return { o, q, k }; });
    const sg = this.sir = x.createGain(); sg.gain.value = 0; const sl = x.createBiquadFilter(); sl.frequency.value = 1700; sl.connect(sg).connect(m); const so = this.sirO = x.createOscillator(); so.type = 'square'; so.frequency.value = 435; so.connect(sl); so.start();
    const h = this.horn = x.createGain(); h.gain.value = 0; h.connect(m); for (const f of [415, 520]) { const o = x.createOscillator(); o.type = 'sawtooth'; o.frequency.value = f; const l = x.createBiquadFilter(); l.frequency.value = 2100; o.connect(l).connect(h); o.start(); }
  },
  set(p, v, k = .05) { p.setTargetAtTime(v, this.ctx.currentTime, k); },
  update(v, thr, o) {
    if (!this.ctx) return; const c = v.c, s = Math.abs(v.vx), mute = !this.on || o.pause; this.set(this.master.gain, mute ? 0 : .5); const cyl = c.cyl || 4, f = c.ev ? 60 + s * 26 : Math.max(v.rpm, 500) / 60 * cyl / 2; for (const q of this.osc) this.set(q.o.frequency, Math.max(8, f * q.k * (c.ev ? 2 : 1)), .025); const lo = .35 + thr * .65, r = c.ev ? s / 40 : v.rpm / c.rl; this.set(this.eg.gain, o.foot ? 0 : (c.velo ? 0 : c.ev ? Math.min(.035, s * .003) : (.05 + .11 * r) * lo) * (c.sport ? 1.35 : 1) * (o.inside ? .75 : 1)); this.set(this.lp.frequency, (c.ev ? 900 : 260 + 2300 * r * lo + (c.sport ? 700 * r : 0)) * (o.inside ? .6 : 1)); this.set(this.intake.g.gain, c.ev ? 0 : thr * r * .05); this.set(this.intake.b.frequency, 200 + f * 2);
    this.set(this.wind.g.gain, Math.min(.16, s * s * .00011) * (o.inside ? .6 : 1)); this.set(this.roll.g.gain, Math.min(.3, s * .011) + (o.rough ? Math.min(.35, s * .05) : 0)); this.set(this.tyre.g.gain, v.slip * .2 * (o.rain ? .35 : 1)); this.set(this.tyre.b.frequency, 780 + v.slip * 320); this.set(this.rain.g.gain, o.rain ? (o.inside ? .05 : .075) : 0); this.set(this.horn.gain, o.horn ? .1 : 0, .01); this.set(this.sir.gain, (o.siren || 0) * (o.inside ? .05 : .075)); this.set(this.sirO.frequency, (o.t || 0) % 1.1 < .55 ? 435 : 580, .008);
  },
  blip(f, t = .03, g = .05, type = 'square') { if (!this.ctx || !this.on) return; const x = this.ctx, o = x.createOscillator(), q = x.createGain(); o.type = type; o.frequency.value = f; q.gain.setValueAtTime(g, x.currentTime); q.gain.exponentialRampToValueAtTime(.0001, x.currentTime + t); o.connect(q).connect(this.master); o.start(); o.stop(x.currentTime + t); },
  /* souffle de bruit filtré : sifflement du bras, impact, pas */
  burst(type, f0, f1, t, g, q = .8) { if (!this.ctx || !this.on) return; const x = this.ctx, n = x.currentTime, s = x.createBufferSource(), b = x.createBiquadFilter(), a = x.createGain(); s.buffer = this.nb; b.type = type; b.Q.value = q; b.frequency.setValueAtTime(f0, n); b.frequency.exponentialRampToValueAtTime(f1, n + t); a.gain.setValueAtTime(.0001, n); a.gain.exponentialRampToValueAtTime(g, n + t * .15); a.gain.exponentialRampToValueAtTime(.0001, n + t); s.connect(b).connect(a).connect(this.master); s.start(n, Math.random() * 1.5); s.stop(n + t + .02); },
  bell() { for (const d of [0, 130]) setTimeout(() => { this.blip(2350, .5, .09, 'sine'); this.blip(3720, .35, .04, 'sine'); }, d); },
  whoosh() { this.burst('bandpass', 500, 1500, .2, .1, 1.4); },
  thump(k) { this.burst('lowpass', 1700, 160, .13, Math.min(1.4, .55 + k * .3), .6); this.blip(105 - k * 14, .16, .4 + k * .12, 'sine'); },
  step(v) { this.burst('lowpass', 520, 140, .07, Math.min(.16, .03 + v * .013), .5); },
  crash(k) { this.blip(70, .35, Math.min(.9, .2 + k * .1), 'sawtooth'); this.blip(1900, .16, Math.min(.2, k * .03), 'square'); },
  say(t) { if (!this.voice || !this.on || !window.speechSynthesis) return; speechSynthesis.cancel(); const u = new SpeechSynthesisUtterance(t); u.lang = 'fr-FR'; u.rate = 1.08; const v = speechSynthesis.getVoices().find(q => q.lang.startsWith('fr')); if (v) u.voice = v; speechSynthesis.speak(u); }
};
