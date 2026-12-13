// Real catalog pictures drifting beside the phone, each at its own depth.
window.Baggo.floaters = (tl, layer, sources, from, to, spots) => {
  const places = spots || [
    [24, 640, 215, -10], [850, 760, 205, 9], [44, 1130, 190, 8],
    [846, 1260, 215, -8], [20, 1540, 200, -6], [858, 1620, 190, 10],
  ];
  sources.slice(0, places.length).forEach((src, i) => {
    const [x, y, size, tilt] = places[i];
    const holder = layer.appendChild(document.createElement("div"));
    holder.className = "floater";
    holder.style.cssText = `left:${x}px;top:${y}px;width:${size}px;height:${size}px`;
    holder.setAttribute("data-layout-allow-overflow", "");
    const img = holder.appendChild(document.createElement("img"));
    img.src = src;
    img.alt = "";
    const at = from + i * 0.07;
    const side = x < 540 ? -1 : 1;
    tl.fromTo(holder, { opacity: 0, scale: 0.4, x: -side * 150, y: 60, rotation: tilt * 3 },
      { opacity: 1, scale: 1, x: 0, y: 0, rotation: tilt, duration: 0.55, ease: "back.out(1.5)", immediateRender: true }, at);
    tl.to(holder, { y: -36 - (i % 3) * 18, duration: Math.max(0.2, to - at - 0.55), ease: "none" }, at + 0.55);
    tl.to(holder, { opacity: 0, scale: 0.8, x: side * 120, duration: 0.22, ease: "power2.in" }, to);
  });
};
