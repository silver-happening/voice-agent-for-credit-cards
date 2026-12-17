// download menu
const dlb = document.getElementById('dlbtn'), dlm = document.getElementById('dlmenu');
dlb.addEventListener('click', e => { e.stopPropagation(); const o = dlm.classList.toggle('open'); dlb.setAttribute('aria-expanded', o); });
document.addEventListener('click', e => { if (!dlm.contains(e.target)) { dlm.classList.remove('open'); dlb.setAttribute('aria-expanded', false); } });
document.addEventListener('keydown', e => { if (e.key === 'Escape') dlm.classList.remove('open'); });

// use-case tabs and vertical filters
let curTab = 't0', curV = 'all';
function applyFilter() {
  const panel = document.getElementById(curTab);
  panel.querySelectorAll('.uc').forEach(c => c.classList.toggle('hide', curV !== 'all' && !c.classList.contains(curV)));
  // only show filter chips that have cards in this tab
  document.querySelectorAll('.fchip').forEach(f => {
    const v = f.dataset.v;
    f.style.display = (v === 'all' || panel.querySelector('.uc.' + v)) ? '' : 'none';
  });
}
document.querySelectorAll('.tab').forEach(b => b.addEventListener('click', () => {
  document.querySelectorAll('.tab').forEach(x => x.classList.toggle('on', x === b));
  document.querySelectorAll('.panel').forEach(p => p.classList.toggle('on', p.id === b.dataset.tab));
  curTab = b.dataset.tab;
  if (!document.getElementById(curTab).querySelector('.uc.' + curV)) curV = 'all';
  document.querySelectorAll('.fchip').forEach(x => x.classList.toggle('on', x.dataset.v === curV));
  applyFilter();
}));
document.querySelectorAll('.fchip').forEach(b => b.addEventListener('click', () => {
  curV = b.dataset.v;
  document.querySelectorAll('.fchip').forEach(x => x.classList.toggle('on', x === b));
  applyFilter();
}));
applyFilter();

if (document.getElementById('vbars')) {
// value chart with Low / Base / High switch
const fmt = n => (n < 0 ? '−' : '') + '₹' + Math.abs(n).toLocaleString('en-IN') + ' Cr';
const vb = document.getElementById('vbars');
const rowsV = VALUE.slice(0, -1);
const maxV = Math.max(...rowsV.flatMap(r => r.v.map(Math.abs)));
vb.innerHTML = rowsV.map(r => `<div class="v-row"><div class="v-name">${r.n}<small>${r.w}</small></div><div class="v-track"><div class="v-fill${r.v[0] < 0 ? ' neg' : ''}"></div></div><div class="v-val"></div></div>`).join('');
function setScen(s) {
  vb.querySelectorAll('.v-row').forEach((el, i) => {
    const v = rowsV[i].v[s];
    el.querySelector('.v-fill').style.width = (Math.abs(v) / maxV * 100) + '%';
    el.querySelector('.v-val').textContent = fmt(v);
  });
  document.getElementById('vtotal').textContent = fmt(VALUE[VALUE.length - 1].v[s]);
  document.querySelectorAll('.seg button').forEach(b => b.classList.toggle('on', +b.dataset.s === s));
}
document.querySelectorAll('.seg button').forEach(b => b.addEventListener('click', () => setScen(+b.dataset.s)));
setScen(1);

// year-by-year ramp: base bar with low-high band
const rp = document.getElementById('ramp');
const maxR = Math.max(...RAMP[2]);
rp.innerHTML = RAMP[1].map((b, i) => {
  const lo = RAMP[0][i], hi = RAMP[2][i];
  return `<div class="r-col"><div class="r-range" style="height:${hi / maxR * 100}%;bottom:0"></div>
    <div class="r-base" style="height:${b / maxR * 100}%"><span class="r-val">${b.toLocaleString('en-IN')}</span></div>
    <span class="r-lab">FY${27 + i}</span></div>`;
}).join('');

}

// open an appendix panel when linked to
function openHash() { const el = document.querySelector(location.hash); if (el && el.tagName === 'DETAILS') el.open = true; }
addEventListener('hashchange', openHash);

// highlight the section in view
const navLinks = [...document.querySelectorAll('.nav a')];
const io = new IntersectionObserver(es => es.forEach(e => {
  if (e.isIntersecting) navLinks.forEach(a => a.classList.toggle('on', a.getAttribute('href') === '#' + e.target.id));
}), { rootMargin: '-45% 0px -50% 0px' });
document.querySelectorAll('section.sec').forEach(s => io.observe(s));

// score popup on the section 3 chart: hover to peek, click to pin
(function () {
  const pop = document.getElementById('pop');
  if (!pop) return;
  const card = pop.parentElement;
  const rows = [...card.querySelectorAll('.bar-row')];
  let pinned = null, cur = null, hideT = null;
  function build(i) {
    const d = SCORES[i];
    let sum = 0;
    const qs = d.q.map((m, k) => {
      const c = m * QW[k] / 100; sum += c;
      const dots = [1, 2, 3, 4, 5].map(n => `<i class="${n <= m ? 'f' : ''}"></i>`).join('');
      return `<div class="pq"><span class="pq-t">${QT[k]}</span><span class="pq-d">${dots}</span><span class="pq-m">${m}/5 × ${QW[k]}% = <b>${c.toFixed(2)}</b></span></div>`;
    }).join('');
    return `<div class="pop-h"><div><b>${d.name}</b><span class="tag ${d.chosen ? 'on' : ''}">${d.chosen ? 'Chosen' : 'Not chosen'}</span></div><span class="pop-s">${sum.toFixed(2)}<small>/5</small></span></div>
      ${qs}
      <div class="pq pq-total"><span class="pq-t">Total score</span><span></span><span class="pq-m"><b>${sum.toFixed(2)}</b></span></div>
      <p class="pop-why"><b>Outcome:</b> ${d.outcome === 'Selected' ? 'Selected as one of the top five' : d.outcome}</p>
      <p class="pop-note">Each mark runs from 1 to 5 and is a judgement, based on research into the unit's goals and how well AI fits. For Customer risk, 5 means safest. Each mark is multiplied by its weight and the results are added. With equal weights the top four stay the same.</p>`;
  }
  function show(i) {
    clearTimeout(hideT);
    cur = i;
    pop.innerHTML = build(i);
    const row = rows[i];
    rows.forEach(r => r.classList.toggle('act', r === row));
    pop.classList.add('show');
    const ph = pop.offsetHeight;
    const rb = row.getBoundingClientRect();
    const below = innerHeight - rb.bottom - 16, above = rb.top - 80;
    let top = row.offsetTop + row.offsetHeight + 8;
    if (below < ph && above > below) top = row.offsetTop - ph - 8;
    pop.style.top = top + 'px';
  }
  function hide() { pop.classList.remove('show'); rows.forEach(r => r.classList.remove('act')); cur = null; }
  function later() { clearTimeout(hideT); if (pinned === null) hideT = setTimeout(hide, 180); }
  rows.forEach((r, i) => {
    r.addEventListener('mouseenter', () => { if (pinned === null) show(i); });
    r.addEventListener('mouseleave', later);
    r.addEventListener('focus', () => { if (pinned === null) show(i); });
    r.addEventListener('click', e => { e.stopPropagation(); if (pinned === i) { pinned = null; hide(); } else { pinned = i; show(i); } });
    r.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); r.click(); } });
  });
  pop.addEventListener('mouseenter', () => clearTimeout(hideT));
  pop.addEventListener('mouseleave', later);
  pop.addEventListener('click', e => e.stopPropagation());
  document.addEventListener('click', () => { pinned = null; hide(); });
  document.addEventListener('keydown', e => { if (e.key === 'Escape') { pinned = null; hide(); } });
})();
