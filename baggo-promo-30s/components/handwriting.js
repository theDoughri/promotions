// A single-stroke hand: just the letters the paper list needs, drawn stroke by
// stroke with the pen tip following the ink. Units: baseline 0, capitals -88.
(function () {
  const GLYPHS = {
    M: [70, ["M2,0 C6,-30 10,-70 14,-88 C20,-70 26,-46 33,-32 C40,-50 48,-74 54,-88 C57,-60 58,-28 60,0"]],
    i: [24, ["M8,-48 C8,-30 5,-10 9,-2 C11,2 16,-2 19,-8", "M10,-70 L12,-66"]],
    l: [24, ["M8,-88 C7,-60 4,-20 8,-6 C10,2 17,-1 21,-8"]],
    k: [44, ["M8,-90 C7,-60 5,-30 5,0", "M34,-50 C26,-38 14,-28 7,-24 C18,-24 24,-8 38,0"]],
    E: [54, ["M44,-86 C30,-88 16,-87 10,-86 C9,-60 7,-30 7,-2 C20,0 34,-1 46,-3", "M9,-46 C20,-47 28,-46 36,-47"]],
    g: [46, ["M34,-42 C26,-54 6,-48 5,-28 C4,-8 26,-6 34,-26", "M36,-50 C36,-24 38,6 32,22 C24,36 8,30 6,20"]],
    s: [38, ["M31,-45 C24,-54 8,-50 9,-40 C10,-30 32,-26 31,-13 C30,1 12,4 4,-6"]],
    B: [54, ["M9,-86 C9,-58 7,-28 7,0", "M9,-85 C34,-94 46,-76 36,-62 C30,-52 18,-48 10,-47 C38,-52 50,-30 40,-14 C33,-3 18,0 7,-1"]],
    r: [34, ["M8,-50 C9,-32 8,-16 7,0", "M8,-30 C12,-45 22,-54 32,-47"]],
    e: [42, ["M6,-24 C18,-25 34,-28 33,-38 C32,-52 7,-52 5,-27 C3,-4 24,4 36,-10"]],
    a: [48, ["M33,-42 C26,-54 6,-48 5,-24 C4,-2 26,-2 33,-24", "M35,-50 C34,-30 32,-8 36,-3 C38,0 42,-3 44,-8"]],
    d: [48, ["M33,-40 C26,-52 6,-46 5,-23 C4,-1 26,-1 33,-24", "M37,-90 C36,-60 33,-18 36,-5 C38,0 43,-3 45,-8"]],
    A: [60, ["M3,0 C12,-30 22,-66 30,-88 C38,-62 46,-30 54,0", "M14,-30 C24,-31 34,-31 44,-30"]],
    p: [44, ["M9,-50 C9,-20 7,10 6,32", "M9,-36 C16,-54 38,-54 38,-30 C38,-6 18,2 8,-10"]],
    C: [54, ["M48,-74 C40,-92 12,-90 7,-52 C2,-14 24,6 48,-12"]],
    o: [42, ["M24,-48 C10,-50 3,-34 5,-20 C8,2 34,2 36,-24 C38,-44 28,-50 20,-46"]],
    f: [34, ["M34,-82 C28,-94 16,-88 15,-68 C14,-40 13,-16 12,0", "M3,-48 C12,-49 20,-49 30,-50"]],
  };
  const NS = "http://www.w3.org/2000/svg";
  const SPEED = 720; // glyph units a second: a quick, ordinary hand

  window.Handwriting = function (tl, svg, pen, words, at, duration) {
    let seed = 7;
    const wobble = (n) => ((seed = (seed * 16807) % 2147483647) / 2147483647 - 0.5) * n;
    const strokes = [];
    let time = 0;
    words.forEach((word, row) => {
      let x = 92;
      const y = 210 + row * 112;
      for (const ch of word) {
        const [advance, paths] = GLYPHS[ch];
        const g = svg.appendChild(document.createElementNS(NS, "g"));
        const s = 0.86;
        const dy = wobble(5);
        g.setAttribute("transform", `translate(${x},${y + dy}) rotate(${wobble(4)}) skewX(-7) scale(${s})`);
        for (const d of paths) {
          const path = g.appendChild(document.createElementNS(NS, "path"));
          path.setAttribute("d", d);
          const length = path.getTotalLength();
          path.style.strokeDasharray = `${length} ${length + 20}`;
          path.style.strokeDashoffset = length;
          path.style.opacity = 0;
          const matrix = g.transform.baseVal.consolidate().matrix;
          const point = (l) => {
            const p = path.getPointAtLength(l);
            return [matrix.a * p.x + matrix.c * p.y + matrix.e, matrix.b * p.x + matrix.d * p.y + matrix.f];
          };
          const take = Math.max(0.07, length / SPEED);
          strokes.push({ path, length, point, from: time, to: time + take });
          time += take + 0.05;
        }
        x += (advance + 5) * s;
      }
      time += 0.22; // down to the next line
    });

    const render = (t) => {
      let tip = strokes[0].point(0);
      let lifted = true;
      for (let i = 0; i < strokes.length; i++) {
        const s = strokes[i];
        const done = Math.min(1, Math.max(0, (t - s.from) / (s.to - s.from)));
        s.path.style.opacity = done > 0 ? 1 : 0;
        s.path.style.strokeDashoffset = s.length * (1 - done);
        if (t >= s.from) {
          tip = s.point(s.length * done);
          lifted = done >= 1;
          const next = strokes[i + 1];
          if (done >= 1 && next && t < next.from) {
            const k = (t - s.to) / (next.from - s.to);
            const b = next.point(0);
            tip = [tip[0] + (b[0] - tip[0]) * k, tip[1] + (b[1] - tip[1]) * k];
          }
        }
      }
      pen.setAttribute("transform", `translate(${tip[0]},${tip[1] - (lifted ? 7 : 0)})`);
    };
    const clock = { t: 0 };
    render(0);
    tl.fromTo(clock, { t: 0 }, { t: duration, duration, ease: "none", onUpdate: () => render(clock.t) }, at);
  };
})();
