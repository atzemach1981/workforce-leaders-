(function () {
  var root = document.getElementById('papaya-lp');
  var $ = function (id) { return root.querySelector('#' + id); };
  /* each page sets window.PAGE = { type: 'home' | 'cat' | 'profile', base: '' or '../', cat, id } (see scripts/build_site.py) */
  var PAGE = window.PAGE || { type: 'home', base: '' }, BASE = PAGE.base || '';
  function catUrl(k) { return BASE + 'category/' + k + '.html'; }
  function leaderUrl(id) { return BASE + 'leader/' + id + '.html'; }

  /* ---- motion helpers ---- */
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var hasIO = 'IntersectionObserver' in window && !reduce;
  function countTo(el, to, suffix) {
    suffix = suffix || '';
    if (reduce) { el.textContent = to + suffix; return; }
    var start = null, dur = 900;
    el._tick = (el._tick || 0) + 1; var id = el._tick;
    el.textContent = '0' + suffix;
    function step(t) {
      if (id !== el._tick) return;
      if (start === null) start = t;
      var k = Math.min((t - start) / dur, 1), e = 1 - Math.pow(1 - k, 3);
      el.textContent = Math.round(to * e) + suffix;
      if (k < 1) requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
  }
  var cardIO = null;
  if (hasIO) {
    root.classList.add('has-io');
    cardIO = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add('in'); cardIO.unobserve(en.target); } });
    }, { rootMargin: '0px 0px -40px 0px', threshold: 0.05 });
  }
  /* ---- carousel (right-to-left; list rendered twice for a seamless loop) ---- */
  /* carousel: a hand-picked set of people (ids from assets/leaders.js) */
  var FEATURED_IDS = ['hayden-brown', 'josh-bersin', 'jennifer-morgan', 'jacqui-canney', 'kelly-jones', 'nathalie-scardino', 'josh-reeves'];
  var featured = (function () {
    var L = window.LEADERS || {}, pool = {};
    function add(list) { (list || []).forEach(function (p) { if (!pool[p.id]) pool[p.id] = p; }); }
    add(L.global); add(L.rising); add(L.watchlist);
    Object.keys(L.aiops || {}).forEach(function (k) { add(L.aiops[k]); });
    var list = FEATURED_IDS.map(function (id) { return pool[id]; }).filter(Boolean);
    Object.keys(pool).sort().forEach(function (id) {  /* top up with people who have a photo */
      if (list.length < 8 && pool[id].photo && list.indexOf(pool[id]) < 0) list.push(pool[id]);
    });
    return list;
  })();
  var track = $('peopleTrack');
  function tile(p, hidden) {
    var d = document.createElement('a');
    d.className = 'person';
    d.href = leaderUrl(p.id);
    if (hidden) { d.setAttribute('aria-hidden', 'true'); d.tabIndex = -1; } else d.setAttribute('aria-label', p.name + ', ' + p.company);
    d.innerHTML = '<div class="photo">' + (p.photo ? '<img src="' + p.photo + '" alt="">' : '') + '</div>' +
      '<div class="caption"><strong>' + p.name + '</strong><span>' + p.company + '</span></div>';
    return d;
  }
  if (track) [false, true].forEach(function (h) { featured.forEach(function (p) { track.appendChild(tile(p, h)); }); });

  var bm = $('bigMark');
  if (bm) { if ('IntersectionObserver' in window) new IntersectionObserver(function (en, o) { if (en[0].isIntersecting) { bm.classList.add('in'); o.disconnect(); } }, { threshold: .35 }).observe(bm); else bm.classList.add('in'); }

  /* ---- directory ---- */
  var categories = [
    { key: 'global', label: 'Global Workforce & Contingent Leaders', count: 51 },
    { key: 'aiops', label: 'AI & People Operations', count: 340 },
    { key: 'rising', label: 'Rising Stars & Disruptors', count: 54 },
    { key: 'watchlist', label: 'Workforce Leaders Watchlist', count: 57 }
  ];
  var regions = [
    { key: 'global', label: 'Global', count: 51 }, { key: 'israel', label: 'Israel', count: 57 },
    { key: 'apac', label: 'APAC', count: 60 }, { key: 'neurope', label: 'Northern Europe', count: 66 },
    { key: 'gcc', label: 'GCC', count: 51 }, { key: 'latam', label: 'Latin America', count: 55 }
  ];
  /* data comes from assets/leaders.js (generated from the spreadsheet) */
  var D = window.LEADERS || { global: [], rising: [], watchlist: [], aiops: {} };
  var byCat = { global: D.global || [], rising: D.rising || [], watchlist: D.watchlist || [] };
  var aiops = D.aiops || {};
  regions.forEach(function (r) { r.count = (aiops[r.key] || []).length; });
  categories.forEach(function (c) {
    c.count = c.key === 'aiops' ? regions.reduce(function (n, r) { return n + r.count; }, 0) : (byCat[c.key] || []).length;
  });

  var CATINFO = {
    global: { tag: 'Setting the standard for borderless, contingent workforces.', desc: 'These leaders run workforce models that span countries, entities and employment types, and are asked to keep them compliant, fast and human at the same time.\n\nThe work that earns a place here is structural: global hiring that holds up outside the home market, contingent talent treated as core strategy, and operations that stay legible as headcount scales.' },
    aiops: { tag: 'Rebuilding how people teams plan, pay and manage with AI.', desc: 'AI is moving from pilot to practice in HR. These are the operators, researchers and executives putting it into real people operations, region by region.\n\nBrowse by region to see who is shaping the shift in your market.' },
    rising: { tag: 'The newer voices challenging how global hiring gets done.', desc: 'Founders, operators and thinkers who are early in their influence and already changing the conversation about work, talent and pay.' },
    watchlist: { tag: 'The names we are watching as workforce strategy shifts.', desc: 'People whose public work on workforce strategy, contingent talent and AI in HR makes them worth following, even where they are not yet on the main lists.' }
  };
  var NAVLABEL = { global: 'Global Leaders', aiops: 'AI & People Ops', rising: 'Rising Stars', watchlist: 'Watchlist' };
  var navEl = $('navLinks');
  navEl.innerHTML = '<div class="dd" id="dd"><button class="dd-btn" id="ddBtn" type="button" aria-haspopup="true" aria-expanded="false">Categories<svg viewBox="0 0 12 8" width="12" height="8" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M1 1.5l5 5 5-5"/></svg></button>' +
    '<div class="dd-panel" role="menu">' + categories.map(function (c) {
      return '<a role="menuitem" href="' + catUrl(c.key) + '" data-k="' + c.key + '"><strong>' + esc(c.label) + '</strong><span>' + esc((CATINFO[c.key] || {}).tag || '') + '</span></a>';
    }).join('') + '</div></div>';
  var dd = $('dd'), ddBtn = $('ddBtn');
  function setDd(o) { dd.classList.toggle('open', o); ddBtn.setAttribute('aria-expanded', o ? 'true' : 'false'); }
  ddBtn.addEventListener('click', function () { setDd(!dd.classList.contains('open')); });
  dd.addEventListener('mouseenter', function () { setDd(true); });
  dd.addEventListener('mouseleave', function () { setDd(false); });
  dd.addEventListener('click', function (e) { if (e.target.closest('.dd-panel a')) setDd(false); });
  document.addEventListener('click', function (e) { if (!dd.contains(e.target)) setDd(false); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') { setDd(false); } });
  function markNav() {
    var on = PAGE.type === 'cat';
    [].forEach.call(navEl.querySelectorAll('.dd-panel a'), function (a) { a.classList.toggle('active', on && a.getAttribute('data-k') === state.cat); });
  }
  var state = { cat: PAGE.cat || 'global', region: 'global' };
  if (PAGE.type === 'cat' && state.cat === 'aiops') {
    var hr = decodeURIComponent(location.hash.replace('#', ''));
    if (regions.some(function (r) { return r.key === hr; })) state.region = hr;
  }
  function esc(s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;'); }

  /* profile ids (name slugs) that get the "New" badge; add the ids of recent additions here */
  var NEW = [];
  function buildList(cat, region) {
    var title, list;
    if (cat === 'aiops') {
      var r = regions.filter(function (x) { return x.key === region; })[0];
      title = 'AI & People Operations — ' + r.label; list = aiops[region] || [];
    } else {
      var c = categories.filter(function (x) { return x.key === cat; })[0];
      title = c.label; list = byCat[cat] || [];
    }
    list.forEach(function (p) { p.isNew = NEW.indexOf(p.id) > -1; });
    return { title: title, count: list.length, list: list };
  }

  /* every real profile, for search */
  var ALL = null;
  function allProfiles() {
    if (ALL) return ALL;
    var seen = {}; ALL = [];
    categories.forEach(function (c) {
      (c.key === 'aiops' ? regions : [{ key: 'global' }]).forEach(function (r) {
        buildList(c.key, r.key).list.forEach(function (p) {
          if (seen[p.id]) return;
          seen[p.id] = 1; ALL.push(p);
        });
      });
    });
    return ALL;
  }

  /* ---- category page: honoree cards (each card is a link to that person's own page) ---- */
  function render() {
    var rg = $('regions'); if (!rg) return;
    var isAi = state.cat === 'aiops';
    rg.className = 'regions' + (isAi ? ' show' : '');
    rg.innerHTML = regions.map(function (r) {
      return '<button class="region' + (r.key === state.region ? ' active' : '') + '" aria-pressed="' + (r.key === state.region) + '" data-region="' + r.key + '">' + esc(r.label) + '</button>';
    }).join('');
    var data = buildList(state.cat, state.region), count = data.count, list = data.list;
    $('dirTitle').innerHTML = esc(data.title).replace(/^Global Workforce /, 'Global Workforce<br>').replace(/^AI &amp; People /, 'AI &amp; People<br>').replace(/^Workforce Leaders /, 'Workforce Leaders<br>');
    var ci = CATINFO[state.cat] || {};
    var ni = (categories.map(function (c) { return c.key; }).indexOf(state.cat) + 1) % categories.length;
    [].forEach.call(root.querySelectorAll('.next-cat'), function (a) { a.href = catUrl(categories[ni].key); });
    $('catTag').textContent = ci.tag || ''; $('catDesc').textContent = ci.desc || '';
    countTo($('dirCount'), count, count === 1 ? ' Honoree' : ' Honorees');
    $('cards').innerHTML = list.map(function (p) {
      return '<a class="card" href="' + leaderUrl(p.id) + '" aria-label="' + esc(p.name) + '"><div class="photo">' + (p.isNew ? '<span class="badge-new">New</span>' : '') + (p.photo ? '<img src="' + BASE + p.photo + '" alt="" loading="lazy" decoding="async">' : '<span class="initials">' + esc(p.name.split(' ').map(function (w) { return w[0]; }).join('').slice(0, 2)) + '</span>') + '<div class="ov"><div class="ov-t"><strong>' + esc(p.name) + '</strong><span>' + esc([p.title, p.company].filter(Boolean).join(', ')) + '</span></div><svg class="ov-go" viewBox="0 0 60 60" width="26" height="26" fill="none" stroke="currentColor" stroke-width="2.4" aria-hidden="true"><path d="M2 58L58 2M6 2h52v52"/></svg></div></div></a>';
    }).join('');
    if (cardIO) {
      $('cards').querySelectorAll('.card').forEach(function (c, n) {
        c.style.setProperty('--d', (n % 4) * 70 + 'ms');
        cardIO.observe(c);
      });
    }
  }
  if (PAGE.type === 'cat') {
    render();
    $('regions').addEventListener('click', function (e) {
      var b = e.target.closest('[data-region]'); if (!b) return;
      state.region = b.getAttribute('data-region'); render();
      try { history.replaceState(null, '', '#' + state.region); } catch (e) {}
    });
  }

  /* ---- search: results drop down under the field and link to each person's page ---- */
  var sWrap = $('searchWrap'), sBtn = $('searchBtn'), sInput = $('q'), sRes = $('searchRes');
  function showRes(on) { sRes.classList.toggle('show', on); }
  function setSearchOpen(open) {
    sWrap.classList.toggle('open', open);
    sBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
    sInput.tabIndex = open ? 0 : -1;
    if (open) sInput.focus(); else showRes(false);
  }
  function runSearch(v) {
    var t = v.toLowerCase().trim();
    if (!t) { sRes.innerHTML = ''; showRes(false); return; }
    var hits = allProfiles().filter(function (p) { return (p.name + ' ' + p.company + ' ' + p.title).toLowerCase().indexOf(t) > -1; });
    sRes.innerHTML = hits.length
      ? hits.slice(0, 8).map(function (p) { return '<a href="' + leaderUrl(p.id) + '"><strong>' + esc(p.name) + '</strong><span>' + esc([p.title, p.company].filter(Boolean).join(', ')) + '</span></a>'; }).join('') + (hits.length > 8 ? '<p class="sr-more">+ ' + (hits.length - 8) + ' more. Keep typing to narrow down.</p>' : '')
      : '<p class="sr-empty">No profiles match your search.</p>';
    showRes(true);
  }
  sBtn.addEventListener('mousedown', function (e) { e.preventDefault(); });  /* keep focus so blur does not close then reopen */
  sBtn.addEventListener('click', function () {
    if (!sWrap.classList.contains('open')) setSearchOpen(true);
    else if (!sInput.value) setSearchOpen(false); else sInput.focus();
  });
  sInput.addEventListener('blur', function () { if (!sInput.value) setSearchOpen(false); });
  sInput.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') { sInput.value = ''; runSearch(''); setSearchOpen(false); sBtn.focus(); }
    if (e.key === 'Enter') { var a = sRes.querySelector('a'); if (a) location.href = a.href; }
  });
  var qTimer;
  sInput.addEventListener('input', function () { var v = this.value; clearTimeout(qTimer); qTimer = setTimeout(function () { runSearch(v); }, 120); });
  document.addEventListener('click', function (e) { if (!e.target.closest('.nav-search')) showRes(false); });
  sInput.addEventListener('focus', function () { if (sInput.value.trim()) showRes(true); });

  /* ---- profile page: share + copy link ---- */
  var copyBtn = $('copyLink');
  if (copyBtn) (function () {
    var url = location.href.split('#')[0], name = copyBtn.getAttribute('data-title'), caption = copyBtn.getAttribute('data-caption') || name;
    var NETS = {
      linkedin: { label: 'LinkedIn', go: 'https://www.linkedin.com/sharing/share-offsite/?url=' + encodeURIComponent(url) },
      instagram: { label: 'Instagram', go: 'https://www.instagram.com/' },
      facebook: { label: 'Facebook', go: 'https://www.facebook.com/sharer/sharer.php?u=' + encodeURIComponent(url) }
    };
    var m = document.createElement('div');
    m.className = 'sh-modal'; m.hidden = true;
    m.innerHTML = '<div class="sh-box" role="dialog" aria-modal="true" aria-labelledby="shT"><button class="sh-x" type="button" aria-label="Close">&times;</button>' +
      '<h2 id="shT">Share profile</h2><div class="sh-tabs" role="tablist"></div>' +
      '<div class="sh-panel"><h3></h3><p class="sh-note"></p><textarea class="sh-text" rows="4" aria-label="Post text"></textarea>' +
      '<div class="sh-act"><button class="sh-go" type="button"></button><button class="sh-copy" type="button">Copy text &amp; link</button></div></div></div>';
    document.getElementById('papaya-lp').appendChild(m);
    var tabs = m.querySelector('.sh-tabs'), cur = 'linkedin', ta = m.querySelector('.sh-text'), goB = m.querySelector('.sh-go'), cpB = m.querySelector('.sh-copy');
    Object.keys(NETS).forEach(function (k) {
      var t = document.createElement('button'); t.type = 'button'; t.setAttribute('role', 'tab'); t.dataset.k = k; t.textContent = NETS[k].label; tabs.appendChild(t);
    });
    function pick(k) {
      cur = k;
      [].forEach.call(tabs.children, function (t) { t.classList.toggle('on', t.dataset.k === k); t.setAttribute('aria-selected', t.dataset.k === k); });
      m.querySelector('h3').textContent = NETS[k].label + ' post';
      m.querySelector('.sh-note').textContent = k === 'instagram' ? 'Instagram has no web share link. Open Instagram, then paste the copied text and link into your post or story.' : 'Edit the text if you like, then share the link.';
      ta.value = caption;
      goB.textContent = (k === 'instagram' ? 'Open ' : 'Share link on ') + NETS[k].label;
    }
    function copy(txt, btn, label) {
      function ok() { btn.textContent = 'Copied'; setTimeout(function () { btn.innerHTML = label; }, 1600); }
      if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(txt).then(ok, ok);
      else { var t = document.createElement('textarea'); t.value = txt; document.body.appendChild(t); t.select(); try { document.execCommand('copy'); } catch (e) {} document.body.removeChild(t); ok(); }
    }
    function open() { m.hidden = false; pick(cur); m.querySelector('.sh-x').focus(); }
    function close() { m.hidden = true; copyBtn.focus(); }
    copyBtn.addEventListener('click', open);
    tabs.addEventListener('click', function (e) { if (e.target.dataset.k) pick(e.target.dataset.k); });
    goB.addEventListener('click', function () {
      window.open(NETS[cur].go, '_blank', 'noopener,noreferrer');
    });
    cpB.addEventListener('click', function () { copy(ta.value + '\n' + url, cpB, 'Copy text &amp; link'); });
    m.addEventListener('click', function (e) { if (e.target === m || e.target.closest('.sh-x')) close(); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && !m.hidden) close(); });
  })();

  /* ---- home: category rows, each links to its own page ---- */
  var rowsEl = $('catsList');
  function faces(key) {
    var pool = key === 'aiops' ? [].concat.apply([], regions.map(function (r) { return aiops[r.key] || []; })) : (byCat[key] || []);
    return pool.filter(function (p) { return p.photo; }).slice(0, 3);
  }
  var ARROW = '<svg viewBox="0 0 60 60" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M2 58L58 2M6 2h52v52"/></svg>';
  var TAGS = { global: CATINFO.global.tag, aiops: CATINFO.aiops.tag, rising: CATINFO.rising.tag, watchlist: CATINFO.watchlist.tag };
  if (rowsEl) {
    rowsEl.innerHTML = categories.map(function (c, i) {
      return '<div class="row' + (i === 0 ? ' active' : '') + '" data-key="' + c.key + '"><span class="row-n">0' + (i + 1) + '</span><h3 class="row-t">' + esc(c.label) + '</h3>' +
        '<div class="row-faces">' + faces(c.key).map(function (p) { return '<span class="face"><img src="' + p.photo + '" alt="" loading="lazy"></span>'; }).join('') + '</div>' +
        '<div class="row-info"><p>' + esc(TAGS[c.key]) + '</p><strong>' + c.count + ' Honorees</strong></div>' +
        '<a class="row-go" href="' + catUrl(c.key) + '" aria-label="Open ' + esc(c.label) + '">' + ARROW + '</a></div>';
    }).join('');
    /* digit-grid animation is clipped to the active (gradient) card only */
    var gridBg = root.querySelector('.cats-bg'), activeRow = rowsEl.firstElementChild;
    var clipGrid = function (row) {
      activeRow = row; var t0 = performance.now();
      (function f() {
        var b = gridBg.getBoundingClientRect(), r = activeRow.getBoundingClientRect();
        gridBg.style.clipPath = 'inset(' + (r.top - b.top) + 'px ' + (b.right - r.right) + 'px ' + (b.bottom - r.bottom) + 'px ' + (r.left - b.left) + 'px)';
        if (performance.now() - t0 < 1100) requestAnimationFrame(f);
      })();
    };
    var setActive = function (row) { [].forEach.call(rowsEl.children, function (r) { r.classList.toggle('active', r === row); }); clipGrid(row); };
    window.addEventListener('resize', function () { clipGrid(activeRow); });
    clipGrid(activeRow);
    var hoverT;
    rowsEl.addEventListener('mouseover', function (e) {
      var r = e.target.closest('.row'); if (!r || r === activeRow) { clearTimeout(hoverT); return; }
      clearTimeout(hoverT); hoverT = setTimeout(function () { setActive(r); }, 110);
    });
    rowsEl.addEventListener('mouseleave', function () { clearTimeout(hoverT); });
    rowsEl.addEventListener('focusin', function (e) { var r = e.target.closest('.row'); if (r) setActive(r); });
    rowsEl.addEventListener('click', function (e) { var r = e.target.closest('.row'); if (r && !e.target.closest('a')) location.href = catUrl(r.getAttribute('data-key')); });
  }

  /* hero button -> categories */
  var heroBtn = root.querySelector('.hero-btn');
  if (heroBtn) heroBtn.addEventListener('click', function (e) {
    e.preventDefault();
    $('cats').scrollIntoView({ behavior: 'smooth', block: 'start' });
  });

  /* sticky filters: line + soft shadow once they are pinned */
  var filters = root.querySelector('.filters');
  /* scroll progress line */
  var prog = $('scrollProgress'), progTick = false;
  function updateProgress() {
    progTick = false;
    var r = root.getBoundingClientRect(), max = r.height - window.innerHeight;
    var p = max > 0 ? Math.min(Math.max(-r.top / max, 0), 1) : 0;
    prog.style.transform = 'scaleX(' + p + ')';
  }
  function queueProgress() { if (!progTick) { progTick = true; requestAnimationFrame(updateProgress); } }
  window.addEventListener('scroll', queueProgress, { passive: true });
  window.addEventListener('resize', queueProgress);
  updateProgress();
  var catGrid = root.querySelector('.cat-bg');
  function checkStuck() {
    if (!filters || !catGrid) return;
    var fr = filters.getBoundingClientRect();
    filters.classList.toggle('stuck', fr.top <= 64);
    /* while the digit grid is still behind the bar, keep the bar fully transparent so the animation shows */
    filters.classList.toggle('over-grid', catGrid.getBoundingClientRect().bottom > fr.bottom);
  }
  window.addEventListener('scroll', checkStuck, { passive: true }); checkStuck();
  /* ---- hero background: faint grid of cells with shifting digits (very low opacity, pauses off-screen) ---- */
  function heroGrid(id) {
    var cv = $(id); if (!cv || !cv.getContext) return;
    var ctx = cv.getContext('2d'), hero = cv.parentNode;
    var CELL = 56, DIGITS = ['0', '1', '01', '10', '7', '3', '4', '6', '502', '2026', '00', '11', 'A', 'F', '9'];
    var W = 0, H = 0, cols = 0, rows = 0, active = [], raf = 0, last = 0, visible = true, dpr = 1;
    function rand(a, b) { return a + Math.random() * (b - a); }
    function pick() { return DIGITS[Math.floor(Math.random() * DIGITS.length)]; }
    function spawn() {
      active.push({ c: Math.floor(Math.random() * cols), r: Math.floor(Math.random() * rows),
        age: 0, dur: rand(3, 6), tick: 0, every: rand(0.25, 0.6), d: pick(), a: rand(0.5, 1) });
    }
    function size() {
      dpr = Math.min(window.devicePixelRatio || 1, 2);
      W = hero.clientWidth; H = hero.clientHeight;
      cv.width = W * dpr; cv.height = H * dpr; ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      cols = Math.ceil(W / CELL); rows = Math.ceil(H / CELL);
      active = [];
      var n = Math.round(cols * rows * 0.08);
      for (var i = 0; i < n; i++) { spawn(); active[i].age = rand(0, active[i].dur); }
    }
    function grid() {
      ctx.strokeStyle = 'rgba(255,255,255,0.05)'; ctx.lineWidth = 1; ctx.beginPath();
      for (var x = 0; x <= cols; x++) { ctx.moveTo(x * CELL + .5, 0); ctx.lineTo(x * CELL + .5, H); }
      for (var y = 0; y <= rows; y++) { ctx.moveTo(0, y * CELL + .5); ctx.lineTo(W, y * CELL + .5); }
      ctx.stroke();
    }
    function draw(dt) {
      ctx.clearRect(0, 0, W, H);
      grid();
      ctx.font = '600 15px ui-monospace, SFMono-Regular, Menlo, Consolas, monospace';
      ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      var target = Math.round(cols * rows * 0.08);
      for (var i = active.length - 1; i >= 0; i--) {
        var k = active[i];
        k.age += dt; k.tick += dt;
        if (k.tick >= k.every) { k.tick = 0; k.d = pick(); }
        if (k.age >= k.dur) { active.splice(i, 1); continue; }
        var env = Math.sin(Math.PI * (k.age / k.dur)) * k.a;      /* fade in, fade out */
        ctx.fillStyle = 'rgba(255,57,36,' + (0.10 * env) + ')';
        ctx.fillRect(k.c * CELL + 1, k.r * CELL + 1, CELL - 1, CELL - 1);
        ctx.fillStyle = 'rgba(252,238,255,' + (0.35 * env) + ')';
        ctx.fillText(k.d, k.c * CELL + CELL / 2, k.r * CELL + CELL / 2);
      }
      while (active.length < target) spawn();
    }
    function loop(ts) {
      if (!visible) { raf = 0; return; }
      var dt = last ? Math.min((ts - last) / 1000, 0.1) : 0; last = ts;
      draw(dt); raf = requestAnimationFrame(loop);
    }
    size(); draw(0);
    if (reduce) return;                       /* reduced motion: static frame only */
    window.addEventListener('resize', function () { size(); draw(0); });
    if ('IntersectionObserver' in window) {
      new IntersectionObserver(function (en) {
        visible = en[0].isIntersecting;
        if (visible && !raf) { last = 0; raf = requestAnimationFrame(loop); }
      }).observe(hero);
    }
    raf = requestAnimationFrame(loop);
  }
  heroGrid('heroBg'); heroGrid('catBg'); heroGrid('rowsBg');  /* about: wipe in from left to right */
  if (cardIO) {
    var wipeIO = new IntersectionObserver(function (en) {
      en.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); wipeIO.unobserve(e.target); } });
    }, { threshold: 0.25 });
    [].forEach.call(root.querySelectorAll('.wipe'), function (el) { wipeIO.observe(el); });
  }
  /* about: paragraph wipes in line by line (lines are measured, so it follows the real wrapping) */
  if (cardIO && $('aboutText')) {
    var aboutP = $('aboutText'), aboutHTML = aboutP.innerHTML, aboutW = 0;
    function buildLines() {
      aboutP.innerHTML = aboutHTML;
      aboutW = aboutP.clientWidth;
      var words = [];
      (function walk(node, now) {
        [].slice.call(node.childNodes).forEach(function (n) {
          if (n.nodeType === 3) {
            var frag = document.createDocumentFragment();
            n.textContent.split(/(\s+)/).forEach(function (t) {
              if (!t) return;
              if (/^\s+$/.test(t)) { frag.appendChild(document.createTextNode(' ')); return; }
              var w = document.createElement('span'); w.textContent = t; w.setAttribute('data-now', now ? '1' : '0');
              words.push(w); frag.appendChild(w);
            });
            node.replaceChild(frag, n);
          } else if (n.nodeType === 1) walk(n, now || n.classList.contains('now'));
        });
      })(aboutP, false);
      var lines = [], top = null;
      words.forEach(function (w) {
        if (top === null || Math.abs(w.offsetTop - top) > 4) { lines.push([]); top = w.offsetTop; }
        lines[lines.length - 1].push(w);
      });
      aboutP.innerHTML = '';
      lines.forEach(function (ws, i) {
        var ln = document.createElement('span'); ln.className = 'ln'; ln.style.setProperty('--i', i);
        ws.forEach(function (w, k) {
          var item = document.createElement('span'); item.textContent = w.textContent;
          if (w.getAttribute('data-now') === '1') item.className = 'now';
          if (k) ln.appendChild(document.createTextNode(' '));
          ln.appendChild(item);
        });
        aboutP.appendChild(ln);
      });
    }
    (document.fonts && document.fonts.ready ? document.fonts.ready : Promise.resolve()).then(buildLines);
    var aboutT;
    window.addEventListener('resize', function () {
      clearTimeout(aboutT);
      aboutT = setTimeout(function () { if (aboutP.parentNode.clientWidth && aboutP.clientWidth !== aboutW) buildLines(); }, 200);
    });
    var lineIO = new IntersectionObserver(function (en) {
      en.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); lineIO.unobserve(e.target); } });
    }, { threshold: 0.25 });
    lineIO.observe(aboutP);
  }

  /* ---- Nominate for 2027 form: posts to the HubSpot Forms API (ids in assets/nominate-config.js) ---- */
  var nf = $('nomForm');
  if (nf) {
    var CFG = window.NOMINATE || {}, msg = $('nomMsg'), sub = $('nomSubmit');
    nf.addEventListener('submit', function (e) {
      e.preventDefault();
      var bad = [];
      [].forEach.call(nf.querySelectorAll('[required]'), function (f) {
        var ok = f.type === 'checkbox' ? f.checked : f.value.trim() && (f.type !== 'email' || /^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(f.value.trim()));
        f.classList.toggle('bad', !ok); if (!ok) bad.push(f);
      });
      var li = nf.elements.nominee_linkedin;
      if (li.value.trim() && !/^https?:\/\//i.test(li.value.trim())) { li.classList.add('bad'); bad.push(li); }
      if (bad.length) { msg.className = 'nom-msg err'; msg.textContent = 'Please complete the highlighted fields.'; bad[0].focus(); return; }
      if (nf.elements.website.value) return;                       /* honeypot: bots fill this */
      if (!CFG.portalId || !CFG.formId) { msg.className = 'nom-msg err'; msg.textContent = 'This form is not connected yet.'; return; }
      var names = nf.elements.your_name.value.trim().split(/\s+/), fields = [];
      function add(n, v) { if (v && String(v).trim()) fields.push({ name: n, value: String(v).trim() }); }
      add('firstname', names[0]); add('lastname', names.slice(1).join(' '));
      ['email', 'company', 'nominee_name', 'nominee_title', 'nominee_company', 'nominee_linkedin', 'nominee_category', 'nominee_reason'].forEach(function (n) { add(n, nf.elements[n].value); });
      sub.disabled = true; msg.className = 'nom-msg'; msg.textContent = 'Sending...';
      fetch('https://api.hsforms.com/submissions/v3/integration/submit/' + CFG.portalId + '/' + CFG.formId, {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ fields: fields, context: { pageUri: location.href, pageName: document.title }, legalConsentOptions: { consent: { consentToProcess: true, text: nf.querySelector('.chk').textContent.trim() } } })
      }).then(function (r) { if (!r.ok) throw new Error(r.status); nf.classList.add('sent'); })
        .catch(function () { sub.disabled = false; msg.className = 'nom-msg err'; msg.textContent = 'Something went wrong. Please try again in a moment.'; });
    });
    nf.addEventListener('input', function (e) { e.target.classList.remove('bad'); });
  }

  /* iframe auto-height for WP embed */
  function postH() { try { parent.postMessage({ type: 'iframeHeight', height: document.documentElement.scrollHeight }, '*'); } catch (e) {} }
  window.addEventListener('load', postH); window.addEventListener('resize', postH);
})();
