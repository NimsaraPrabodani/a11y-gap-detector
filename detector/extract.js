() => {
  const parse = s => {
    const m = s.match(/rgba?\(([^)]+)\)/);
    if (!m) return [0, 0, 0, 0];
    const p = m[1].split(/[,\/ ]+/).filter(Boolean).map(parseFloat);
    return [p[0], p[1], p[2], p.length > 3 ? p[3] : 1];
  };
  const over = (t, b) => [0, 1, 2].map(i => t[i] * t[3] + b[i] * (1 - t[3])).concat([1]);

  let n = 0;
  document.querySelectorAll('*').forEach(el => el.setAttribute('data-a11y-id', String(n++)));

  const id = el => el.getAttribute('data-a11y-id');
  const box = el => { const r = el.getBoundingClientRect();
    return { x: r.left + scrollX, y: r.top + scrollY, w: r.width, h: r.height }; };
  const visible = el => { const cs = getComputedStyle(el), r = el.getBoundingClientRect();
    return cs.display !== 'none' && cs.visibility !== 'hidden' && r.width > 0 && r.height > 0; };
  const snip = el => el.outerHTML.replace(/ data-a11y-id="\d+"/g, '').slice(0, 300);

  const effBg = el => {
    const layers = []; let complex = false;
    for (let e = el; e; e = e.parentElement) {
      const cs = getComputedStyle(e);
      if (cs.backgroundImage !== 'none') complex = true;
      const c = parse(cs.backgroundColor);
      if (c[3] > 0) layers.push(c);
      if (c[3] >= 1) break;
    }
    let bg = [255, 255, 255, 1];
    for (let i = layers.length - 1; i >= 0; i--) bg = over(layers[i], bg);
    return { bg, complex };
  };

  const accName = el => {
    const al = el.getAttribute('aria-label'); if (al && al.trim()) return al.trim();
    const lb = el.getAttribute('aria-labelledby');
    if (lb) { const t = lb.split(/\s+/).map(i => (document.getElementById(i) || {}).textContent || '').join(' ').trim(); if (t) return t; }
    if (el.labels && el.labels.length) { const t = [...el.labels].map(l => l.textContent.trim()).join(' ').trim(); if (t) return t; }
    if (!['INPUT', 'SELECT', 'TEXTAREA'].includes(el.tagName)) {
      const t = (el.innerText || el.textContent || '').trim(); if (t) return t;
      const img = el.querySelector('img[alt]'); if (img && img.alt.trim()) return img.alt.trim();
    }
    if (el.tagName === 'INPUT' && ['button', 'submit', 'reset'].includes(el.type) && el.value) return el.value;
    const ti = el.getAttribute('title'); if (ti && ti.trim()) return ti.trim();
    return '';
  };

  const out = { text: [], images: [], interactive: [], headings: [], fields: [], named: [], page: {} };

  document.body.querySelectorAll('*').forEach(el => {
    if (['SCRIPT', 'STYLE', 'NOSCRIPT'].includes(el.tagName) || !visible(el)) return;
    const own = [...el.childNodes].filter(x => x.nodeType === 3 && x.textContent.trim())
      .map(x => x.textContent.trim()).join(' ');
    if (!own) return;
    const cs = getComputedStyle(el), { bg, complex } = effBg(el);
    out.text.push({ id: id(el), text: own.slice(0, 60), fg: over(parse(cs.color), bg), bg, complex,
      size: parseFloat(cs.fontSize), bold: (parseInt(cs.fontWeight) || 400) >= 700, bbox: box(el), html: snip(el) });
  });

  document.querySelectorAll('img').forEach(el => { if (!visible(el)) return;
    out.images.push({ id: id(el), alt: el.getAttribute('alt'), role: el.getAttribute('role'),
      hidden: el.getAttribute('aria-hidden') === 'true', bbox: box(el), html: snip(el) }); });

  document.querySelectorAll('a[href], button, input:not([type=hidden]), select, textarea, [role=button]').forEach(el => {
    if (!visible(el)) return;
    out.interactive.push({ id: id(el), bbox: box(el), html: snip(el),
      inline: el.tagName === 'A' && getComputedStyle(el).display === 'inline' }); });

  document.querySelectorAll('h1,h2,h3,h4,h5,h6').forEach(el => { if (!visible(el)) return;
    out.headings.push({ id: id(el), level: +el.tagName[1], text: el.textContent.trim(), bbox: box(el), html: snip(el) }); });

  document.querySelectorAll('input:not([type=hidden]):not([type=submit]):not([type=button]):not([type=reset]):not([type=image]), select, textarea')
    .forEach(el => { if (!visible(el)) return;
      out.fields.push({ id: id(el), name: accName(el), bbox: box(el), html: snip(el) }); });

  document.querySelectorAll('a[href], button, [role=button]').forEach(el => { if (!visible(el)) return;
    out.named.push({ id: id(el), tag: el.tagName.toLowerCase(), name: accName(el), bbox: box(el), html: snip(el) }); });

  out.page = { lang: (document.documentElement.getAttribute('lang') || '').trim(), title: document.title.trim() };
  return out;
}