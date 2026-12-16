// The whole video as one paused GSAP timeline: every frame is a pure function of time.
(() => {
  const M = window.META, TOUCH = window.TOUCHES;
  const world = document.getElementById("world");
  const tl = gsap.timeline({ paused: true });
  const FADE = 0.45;
  const el = (tag, cls, parent, text) => {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text) e.textContent = text;
    (parent || world).appendChild(e);
    return e;
  };
  // The persistent shell (brand, chapter dots) is filled once; the scene groups carry the rest.
  const dots = document.getElementById("dots");
  dots.className = "dots";
  document.getElementById("chapter-no").remove();
  const dotEls = M.chapters.map(() => el("div", "dot", dots));
  const brand = document.getElementById("brand");
  for (const id of ["left", "caption", "stage", "eyebrow", "title", "desc", "intro", "outro"]) {
    const e = document.getElementById(id);
    if (e) e.remove();
  }
  // Shell fades with the content scenes only (not intro/outro).
  const content = M.scenes.filter((s) => !s.kind);
  const shellOn = content[0].start, shellOff = content[content.length - 1].start + content[content.length - 1].duration;
  gsap.set([brand, dots], { opacity: 0 });
  tl.to([brand, dots], { opacity: 1, duration: FADE }, shellOn);
  tl.to([brand, dots], { opacity: 0, duration: FADE }, shellOff - FADE);
  M.scenes.forEach((s, idx) => {
    const a = s.start, b = s.start + s.duration;
    if (s.kind === "intro" || s.kind === "outro") {
      const g = el("div", "center");
      el("img", "tile", g).src = "assets/branding/app_icon.png";
      const mark = el("div", "mark", g); mark.innerHTML = "Bag<b>go</b>";
      if (s.kind === "intro") {
        el("div", "sub", g, "App Review & Functionality Demonstration");
        el("div", "slogan", g, M.slogan);
        el("div", "note", g, s.caption);
      } else {
        el("div", "slogan", g, M.slogan);
        const p = el("div", "pillars", g);
        M.pillars.forEach((t) => el("span", "", p, t));
        const l = el("div", "links", g);
        l.innerHTML = "https://baggo.dev<br>Support: hello@baggo.dev";
      }
      if (s.kind === "outro") tl.fromTo(g, { opacity: 0 }, { opacity: 1, duration: FADE }, a);
      else gsap.set(g, { opacity: 1 });
      tl.to(g.querySelector(".tile"), { scale: 1.06, duration: b - a, ease: "sine.inOut" }, a + 1);
      tl.fromTo(g.querySelector(".tile"), { scale: 0.6, rotation: -8 }, { scale: 1, rotation: 0, duration: 0.8, ease: "back.out(1.6)" }, a);
      tl.fromTo(g.querySelectorAll(".mark,.sub,.slogan,.pillars,.note,.links"), { y: 28, opacity: 0 },
        { y: 0, opacity: 1, duration: 0.5, ease: "power3.out", stagger: 0.22 }, a + (s.kind === "intro" ? 0.2 : 0.4));
      if (s.kind === "intro") {
        const p = el("div", "pillars", g);
        M.pillars.forEach((t) => el("span", "", p, t));
        tl.fromTo(p, { y: 28, opacity: 0 }, { y: 0, opacity: 1, duration: 0.5 }, a + 1.6);
      }
      if (s.kind === "intro") tl.to(g, { opacity: 0, duration: FADE }, b - FADE);
      return;
    }
    const g = el("div", "scene");
    const left = el("div", "left", g);
    el("div", "eyebrow", left, s.pillar ? `Pillar · ${s.chapter}` : "Feature");
    el("div", "title", left, s.title);
    el("div", "desc", left, s.desc);
    el("div", "caption", g, s.caption);
    const two = s.clips.length > 1;
    const w = two ? 330 : 440, h = w * 874 / 402, pad = 12;
    const lefts = two ? [880, 1300] : [1260];
    const top = Math.round((1080 - h - 2 * pad) / 2);
    s.clips.forEach((c, i) => {
      const x = lefts[i];
      const ph = el("div", "phone", g);
      Object.assign(ph.style, { left: x + "px", top: top + "px", width: w + 2 * pad + "px", height: h + 2 * pad + "px" });
      el("div", "hole", ph);
      const v = document.getElementById("v-" + c);
      Object.assign(v.style, { left: x + pad + "px", top: top + pad + "px", width: w + "px", height: h + "px", borderRadius: w * 0.145 + "px" });
      const layer = el("div", "touchlayer");
      Object.assign(layer.style, { left: x + pad + "px", top: top + pad + "px", width: w + "px", height: h + "px", borderRadius: w * 0.145 + "px" });
      for (const e of [v, layer]) tl.fromTo(e, { opacity: 0 }, { opacity: 1, duration: FADE }, a);
      for (const e of [v, layer]) tl.to(e, { opacity: 0, duration: FADE }, b - FADE);
      // Touch indicators from the app's own touch log.
      const k = w / 402, size = 46 * k;
      const make = (cls) => {
        const d = el("div", cls, layer);
        d.style.width = d.style.height = size + "px";
        d.style.margin = `${-size / 2}px 0 0 ${-size / 2}px`;
        return d;
      };
      for (const e of TOUCH[c]) {
        const t = a + e.t, end = a + (e.end ?? e.t + 0.09);
        const finger = make("finger");
        tl.set(finger, { x: e.x * k, y: e.y * k }, 0);
        tl.fromTo(finger, { opacity: 0, scale: 1.35 }, { opacity: 1, scale: 0.88, duration: 0.07, ease: "power2.out", immediateRender: false }, Math.max(0, t - 0.04));
        if (e.kind === "drag" && e.path) {
          let last = t;
          for (let j = 2; j < e.path.length; j += 3) {
            const [pt, x, y] = e.path[j], at = a + pt;
            if (at <= last) continue;
            tl.to(finger, { x: x * k, y: y * k, duration: at - last, ease: "none" }, last);
            last = at;
          }
          tl.to(finger, { opacity: 0, scale: 1.1, duration: 0.09 }, end);
        } else {
          if (e.kind === "long") tl.to(finger, { scale: 1.5, duration: Math.max(0.05, end - t), ease: "none" }, t);
          const ring = make("ripple");
          tl.set(ring, { x: e.x * k, y: e.y * k }, 0);
          tl.to(finger, { opacity: 0, scale: 1.05, duration: 0.1 }, end);
          tl.fromTo(ring, { opacity: 0.9, scale: 0.8 }, { opacity: 0, scale: 1.8, duration: 0.2, ease: "power2.out", immediateRender: false }, end);
        }
      }
    });
    tl.fromTo(g, { opacity: 0 }, { opacity: 1, duration: FADE }, a);
    tl.fromTo(left, { x: -40 }, { x: 0, duration: 0.7, ease: "power3.out" }, a);
    tl.fromTo(g.querySelector(".caption"), { y: 24, opacity: 0 }, { y: 0, opacity: 1, duration: 0.6, ease: "power3.out" }, a + 0.5);
    tl.to(g, { opacity: 0, duration: FADE }, b - FADE);
    // Chapter dots follow the scene.
    const ci = M.chapters.indexOf(s.chapter);
    dotEls.forEach((d, i) => tl.set(d, { className: i === ci ? "dot on" : "dot" }, a));
    el("div", "chapter-no", g, `${ci + 1} / ${M.chapters.length}  ·  ${s.chapter}`);
  });
  window.__timelines = window.__timelines || {};
  window.__timelines["main"] = tl;
})();
