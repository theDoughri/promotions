// Shared motion pieces. Everything is a tween on the caller's paused timeline,
// so any frame renders the same on its own.
window.Baggo = {
  LEAD: window.DATA.lead,

  // The app's own circular reveal, used as the scene transition.
  reveal(tl, el, x, y) {
    tl.fromTo(el, { clipPath: `circle(0px at ${x}px ${y}px)` },
      { clipPath: `circle(2300px at ${x}px ${y}px)`, duration: this.LEAD, ease: "power2.in" }, 0);
  },

  // "|" breaks a line, "*word*" takes the accent colour.
  caption(tl, el, key, at) {
    el.textContent = "";
    for (const line of window.DATA.copy[key].split("|")) {
      const row = el.appendChild(document.createElement("span"));
      row.className = "line";
      let em = false;
      for (const raw of line.trim().split(" ")) {
        if (raw.startsWith("*")) em = true;
        const word = row.appendChild(document.createElement("span"));
        word.className = em ? "word em" : "word";
        word.textContent = raw.replace(/\*/g, "");
        if (raw.endsWith("*")) em = false;
      }
    }
    const words = el.querySelectorAll(".word");
    tl.fromTo(words, { opacity: 0, filter: "blur(14px)", y: 34, scale: 0.94 },
      { opacity: 1, filter: "blur(0px)", y: 0, scale: 1, duration: 0.42, ease: "back.out(1.6)", stagger: 0.09 }, at);
  },

  // Touch effects from the app's own log: positions are logical points on a
  // 402-wide screen, times are seconds into the footage.
  touches(tl, layer, scene, width, offset) {
    const k = width / 402;
    const size = 46 * k;
    const make = (cls) => {
      const el = layer.appendChild(document.createElement("div"));
      el.className = cls;
      el.style.width = el.style.height = `${size}px`;
      el.style.margin = `${-size / 2}px 0 0 ${-size / 2}px`;
      return el;
    };
    for (const e of window.TOUCHES[scene]) {
      if (e.kind === "key") continue;
      const t = e.t + offset;
      const end = e.end + offset;
      const finger = make("finger");
      tl.set(finger, { x: e.x * k, y: e.y * k }, 0);
      tl.fromTo(finger, { opacity: 0, scale: 1.35 }, { opacity: 1, scale: 0.88, duration: 0.07, ease: "power2.out", immediateRender: false }, Math.max(0, t - 0.04));
      if (e.kind === "drag") {
        let last = t;
        for (let i = 2; i < e.path.length; i += 3) {
          const [pt, x, y] = e.path[i];
          const at = pt + offset;
          if (at <= last) continue;
          tl.to(finger, { x: x * k, y: y * k, duration: at - last, ease: "none" }, last);
          last = at;
        }
        tl.to(finger, { opacity: 0, scale: 1.1, duration: 0.09 }, end);
      } else {
        if (e.kind === "long") tl.to(finger, { scale: 1.5, duration: end - t, ease: "none" }, t);
        const ring = make("ripple");
        tl.set(ring, { x: e.x * k, y: e.y * k }, 0);
        tl.to(finger, { opacity: 0, scale: 1.05, duration: 0.1 }, end);
        tl.fromTo(ring, { opacity: 0.9, scale: 0.8 }, { opacity: 0, scale: 1.8, duration: 0.2, ease: "power2.out", immediateRender: false }, end);
      }
    }
  },

  // A phone that springs in, then turns slowly while it plays.
  float(tl, rig, duration, from, to) {
    tl.fromTo(rig, { y: 220, scale: 0.9, rotationY: from * 2.2, rotationX: 7 },
      { y: 0, scale: 1, rotationY: from, rotationX: 1.5, duration: 0.8, ease: "back.out(1.25)" }, 0);
    tl.to(rig, { rotationY: to, rotationX: -1, y: -16, duration: duration - 0.8, ease: "sine.inOut" }, 0.8);
  },
};
