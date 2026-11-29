/* Front page: search, Work / Honors / Service filters, sort (Name, Born, Died, year of any chosen honor or office), cards or table.
   DATA and GROUPS are written into the page by scripts/build_site.py. */
(function () {
  var state = { q: '', sel: { Work: [], Honors: [], Service: [] }, mode: { Work: 'any', Honors: 'any', Service: 'any' }, country: 'All', region: 'All', org: 'All', sort: 'name', dir: 1, view: 'cards',
                cols: { country: false, region: false }, hide: { Work: false, Honors: false, Service: false, Connections: false }, compact: false, open: {}, hideCards: { Work: false, Honors: false, Service: false, Connections: true } };
  try { var saved = JSON.parse(localStorage.getItem('register-view') || 'null'); if (saved) { state.view = saved.view || 'cards'; state.cols = saved.cols || state.cols; if (saved.hide) state.hide = saved.hide; if (saved.hideCards) state.hideCards = saved.hideCards; state.compact = !!saved.compact; } } catch (e) {}
  var $ = function (id) { return document.getElementById(id); };
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }

  function opts(sel, list, all) {
    sel.innerHTML = '<option value="All">' + all + '</option>' + list.map(function (x) { return '<option>' + esc(x) + '</option>'; }).join('');
  }
  function uniq(get) { var s = {}; DATA.forEach(function (p) { [].concat(get(p)).forEach(function (v) { if (v) s[v] = 1; }); }); return Object.keys(s).sort(); }

  // Work / Honors / Service filters: only choices someone actually has
  var have = {}; DATA.forEach(function (p) { ['Work', 'Honors', 'Service'].forEach(function (g) { p.wtd[g].forEach(function (c) { have[g + '|' + c] = 1; }); }); });
  var CHOICES = {};
  ['Work', 'Honors', 'Service'].forEach(function (g) {
    var box = document.querySelector('.grp[data-g="' + g + '"]'), pop = box.closest('details');
    CHOICES[g] = GROUPS[g].filter(function (c) { return have[g + '|' + c]; });
    box.innerHTML = CHOICES[g].map(function (c) {
      return '<label><input type="checkbox" data-c="' + esc(c) + '"> ' + esc(c) + '</label>';
    }).join('');
    Array.prototype.forEach.call(box.querySelectorAll('input'), function (i) {
      i.onchange = function () {
        var c = i.getAttribute('data-c');
        state.sel[g] = state.sel[g].filter(function (x) { return x !== c; });
        if (i.checked) state.sel[g].push(c);
        render();
      };
    });
    Array.prototype.forEach.call(pop.querySelectorAll('.mode button'), function (b) { b.onclick = function () { state.mode[g] = b.getAttribute('data-m'); render(); }; });
    pop.querySelector('.clr').onclick = function () { state.sel[g] = []; Array.prototype.forEach.call(box.querySelectorAll('input'), function (i) { i.checked = false; }); render(); };
  });

  // Show/Hide: which table columns are shown
  var HIDEABLE = ['Work', 'Honors', 'Service', 'Connections'];
  $('colsBox').innerHTML = HIDEABLE.map(function (c) { return '<label><input type="checkbox" data-col="' + c + '"> ' + c + '</label>'; }).join('');
  Array.prototype.forEach.call($('colsBox').querySelectorAll('input'), function (i) {
    i.onchange = function () { (state.view === 'cards' ? state.hideCards : state.hide)[i.getAttribute('data-col')] = !i.checked; render(); };
  });
  $('compact').onclick = function () { state.compact = !state.compact; render(); };

  $('q').oninput = function () { state.q = this.value; render(); };
  $('sortKey').onchange = function () { state.sort = this.value; render(); };
  $('sortDir').onclick = function () { state.dir = -state.dir; render(); };
  // Reset: clear search, every filter and its Any/All choice, and go back to Name, ascending (Cards/Table stays as is)
  $('reset').onclick = function () {
    state.q = ''; $('q').value = '';
    ['Work', 'Honors', 'Service'].forEach(function (g) { state.sel[g] = []; state.mode[g] = 'any'; });
    Array.prototype.forEach.call(document.querySelectorAll('.grp input'), function (i) { i.checked = false; });
    Array.prototype.forEach.call(document.querySelectorAll('details.pop[open]'), function (d) { d.open = false; });
    state.sort = 'name'; state.dir = 1;
    render();
  };
  Array.prototype.forEach.call(document.querySelectorAll('#viewSeg button'), function (b) {
    b.onclick = function () { state.view = b.getAttribute('data-v'); render(); };
  });

  function matches(p) {
    var ok = ['Work', 'Honors', 'Service'].every(function (g) {
      var want = state.sel[g]; if (!want.length) return true;
      var mine = p.wtd[g];
      return state.mode[g] === 'any' ? want.some(function (c) { return mine.indexOf(c) >= 0; }) : want.every(function (c) { return mine.indexOf(c) >= 0; });
    });
    if (!ok) return false;
    if (state.q && p.search.indexOf(state.q.toLowerCase()) < 0) return false;
    return true;
  }
  function nonWork() { return state.sel.Honors.concat(state.sel.Service); }
  function sortVal(p) {
    if (state.sort === 'name') return p.sort.toLowerCase();
    if (state.sort === 'born') return p.born;
    if (state.sort === 'died') return p.died;
    if (state.sort.indexOf('y:') === 0) return p.years[state.sort.slice(2)];
    return null;
  }
  function sorted(list) {
    return list.slice().sort(function (a, b) {
      var x = sortVal(a), y = sortVal(b), xn = x == null, yn = y == null;
      if (xn && yn) return a.sort.localeCompare(b.sort);
      if (xn) return 1; if (yn) return -1;
      var r = typeof x === 'number' ? x - y : String(x).localeCompare(String(y));
      return (r || a.sort.localeCompare(b.sort)) * state.dir;
    });
  }
  function syncSort() {
    var sk = $('sortKey'), picks = nonWork();
    var choices = [['name', 'Name'], ['born', 'Born'], ['died', 'Died']];
    picks.forEach(function (c) { choices.push(['y:' + c, 'Year: ' + c]); });
    if (state.sort.indexOf('y:') === 0 && picks.indexOf(state.sort.slice(2)) < 0) state.sort = 'name';
    sk.innerHTML = choices.map(function (c) { return '<option value="' + c[0] + '">' + esc(c[1]) + '</option>'; }).join('');
    sk.value = state.sort;
    $('sortDir').textContent = state.dir > 0 ? 'Ascending ↑' : 'Descending ↓';
    ['Work', 'Honors', 'Service'].forEach(function (g) {
      $('sum' + g).textContent = g + (state.sel[g].length ? ': ' + state.sel[g].join(state.mode[g] === 'any' ? ' or ' : ' and ') : '');
      Array.prototype.forEach.call(document.querySelectorAll('details[data-g="' + g + '"] .mode button'), function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-m') === state.mode[g])); });
    });
    Array.prototype.forEach.call(document.querySelectorAll('#viewSeg button'), function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-v') === state.view)); });
    Array.prototype.forEach.call(document.querySelectorAll('.controls .grp input'), function (i) {
      i.checked = state.sel[i.closest('.grp').getAttribute('data-g')].indexOf(i.getAttribute('data-c')) >= 0;
    });
    var hv = state.view === 'cards' ? state.hideCards : state.hide;
    Array.prototype.forEach.call($('colsBox').querySelectorAll('input'), function (i) { i.checked = !hv[i.getAttribute('data-col')]; });
    $('compact').hidden = state.view !== 'table';
    $('compact').setAttribute('aria-pressed', String(state.compact));
  }
  function tags(p, kind) {
    var list = p.tags.filter(function (t) { return kind === undefined || t[0] === kind; });
    if (!list.length) return '—';
    var out = list.map(function (t, i) { return '<span class="tag ' + t[0] + (kind !== undefined && i >= 2 ? ' x' : '') + '">' + esc(t[1]) + '</span>'; }).join('');
    if (kind !== undefined && list.length > 2) out += '<span class="tag more">+' + (list.length - 2) + '</span>';
    return '<span class="tags">' + out + '</span>';
  }
  function plain(p, kind) { return p.tags.filter(function (t) { return t[0] === kind; }).map(function (t) { return t[1]; }).join(', '); }
  // menu in the Work / Honors / Service / Connections header: the same choices as the filter buttons, plus Hide column
  function headMenu(c) {
    var g = c, n = state.sel[g] ? state.sel[g].length : 0, body = '';
    if (state.sel[g]) {
      body = '<div style="display:flex;justify-content:space-between;align-items:center"><b style="font-size:14px">' + g + '</b>' +
        '<span class="mode" style="display:flex;gap:4px">' + ['any', 'all'].map(function (m) {
          return '<button type="button" class="chip hm" data-g="' + g + '" data-m="' + m + '" aria-pressed="' + (state.mode[g] === m) + '" style="height:26px">' + (m === 'any' ? 'Any' : 'All') + '</button>'; }).join('') + '</span></div>' +
        '<div style="display:flex;flex-direction:column;gap:12px">' + CHOICES[g].map(function (x) {
          return '<label><input type="checkbox" class="hc" data-g="' + g + '" data-c="' + esc(x) + '"' + (state.sel[g].indexOf(x) >= 0 ? ' checked' : '') + '> ' + esc(x) + '</label>'; }).join('') + '</div>' +
        '<button type="button" class="chip hclr" data-g="' + g + '" style="align-self:flex-start;height:26px">Clear</button>';
    }
    body += '<button type="button" class="chip hide-col" data-col="' + c + '">Hide column</button>';
    return '<details class="pop" data-hg="' + c + '"><summary' + (n ? ' class="on"' : '') + '>' + c + (n ? ' (' + n + ')' : '') + '</summary><div class="panel">' + body + '</div></details>';
  }
  function drawCards(list) {
    var h = state.hideCards;
    $('grid').innerHTML = list.map(function (p) {
      var t = p.tags.filter(function (x) { return !((x[0] === 'hon' && h.Honors) || (x[0] === 'svc' && h.Service) || (x[0] === '' && h.Work)); });
      var tg = t.length ? '<span class="tags">' + t.map(function (x) { return '<span class="tag ' + x[0] + '">' + esc(x[1]) + '</span>'; }).join('') + '</span>' : '';
      var conn = (!h.Connections && p.orgs.length) ? '<span class="conn">' + p.orgs.map(function (o) { return esc(o.name); }).join(', ') + '</span>' : '';
      return '<a class="card" href="' + p.url + '"><span class="ph">' + (p.img ? '<img alt="" src="' + p.img + '">' : esc(p.init)) + '</span>' +
        '<span class="b"><span class="nm">' + esc(p.name) + '</span>' + (p.life ? '<span class="small mute">' + esc(p.life) + '</span>' : '') + tg + conn + '</span></a>';
    }).join('') || '<p class="mute">No one matches. Clear a filter.</p>';
  }
  function drawTable(list) {
    var openMenu = (document.querySelector('#table details.pop[open]') || { getAttribute: function () { return null; } }).getAttribute('data-hg');
    var cols = [['Name', 'name'], ['Born', 'born'], ['Died', 'died'], ['Work'], ['Honors'], ['Service'], ['Connections']].filter(function (c) { return !state.hide[c[0]]; });
    var head = cols.map(function (c) {
      if (!c[1]) return '<th scope="col">' + headMenu(c[0]) + '</th>';
      var on = state.sort === c[1], arrow = on ? (state.dir > 0 ? ' ↑' : ' ↓') : '';
      return '<th scope="col" aria-sort="' + (on ? (state.dir > 0 ? 'ascending' : 'descending') : 'none') + '"><button type="button" class="th-sort" data-s="' + c[1] + '">' + c[0] + '<span class="arr">' + arrow + '</span></button></th>';
    }).join('');
    var rows = list.map(function (p) {
      var orgs = p.orgs.map(function (o, i) { return '<span class="o' + (i >= 2 ? ' x' : '') + '">' + (i ? ', ' : '') + '<a href="' + o.url + '">' + esc(o.name) + '</a></span>'; });
      var conn = p.orgs.length ? '<span class="conn">' + orgs.join('') + (p.orgs.length > 2 ? ' <span class="tag more">+' + (p.orgs.length - 2) + '</span>' : '') + '</span>' : '—';
      var cell = {
        Name: ['<a href="' + p.url + '">' + esc(p.name) + '</a>', ''], Born: [p.born || '—', ''], Died: [p.died || '—', ''],
        Work: [tags(p, ''), plain(p, '')], Honors: [tags(p, 'hon'), plain(p, 'hon')], Service: [tags(p, 'svc'), plain(p, 'svc')],
        Connections: [conn, p.orgs.map(function (o) { return o.name; }).join(', ')] };
      return '<tr data-id="' + esc(p.id) + '"' + (state.open[p.id] ? ' class="open"' : '') + '>' + cols.map(function (c) {
        var x = cell[c[0]]; return '<td' + (state.compact && x[1] ? ' title="' + esc(x[1]) + '"' : '') + '>' + x[0] + '</td>'; }).join('') + '</tr>';
    }).join('');
    $('table').innerHTML = list.length ? '<table class="list' + (state.compact ? ' compact' : '') + '"><thead><tr>' + head + '</tr></thead><tbody>' + rows + '</tbody></table>' : '<p class="mute">No one matches. Clear a filter.</p>';
    if (openMenu) { var d = document.querySelector('#table details.pop[data-hg="' + openMenu + '"]'); if (d) d.open = true; }
  }
  function render() {
    syncSort();
    var list = sorted(DATA.filter(matches));
    $('count').textContent = list.length + ' of ' + DATA.length + ' people';
    $('grid').hidden = state.view !== 'cards'; $('table').hidden = state.view !== 'table';
    if (state.view === 'cards') drawCards(list); else drawTable(list);
    try { localStorage.setItem('register-view', JSON.stringify({ view: state.view, cols: state.cols, hide: state.hide, hideCards: state.hideCards, compact: state.compact })); } catch (e) {}
  }
  // click a column header to sort by it; click again to flip the direction
  $('table').addEventListener('click', function (ev) {
    var t = ev.target, b = t.closest('.th-sort');
    if (b) {
      var k = b.getAttribute('data-s');
      if (state.sort === k) state.dir = -state.dir; else { state.sort = k; state.dir = 1; }
      render(); return;
    }
    if (t.closest('.hm')) { var m = t.closest('.hm'); state.mode[m.getAttribute('data-g')] = m.getAttribute('data-m'); render(); return; }
    if (t.closest('.hclr')) { state.sel[t.closest('.hclr').getAttribute('data-g')] = []; render(); return; }
    if (t.closest('.hide-col')) { state.hide[t.closest('.hide-col').getAttribute('data-col')] = true; closeMenus(null); render(); return; }
    // compact rows: a click on a row (not on a link) opens or closes just that row
    var tr = t.closest('tbody tr');
    if (tr && state.compact && !t.closest('a')) {
      var id = tr.getAttribute('data-id');
      if (state.open[id]) delete state.open[id]; else state.open[id] = 1;
      tr.classList.toggle('open', !!state.open[id]);
    }
  });
  $('table').addEventListener('change', function (ev) {
    var i = ev.target.closest('.hc'); if (!i) return;
    var g = i.getAttribute('data-g'), c = i.getAttribute('data-c');
    state.sel[g] = state.sel[g].filter(function (x) { return x !== c; });
    if (i.checked) state.sel[g].push(c);
    render();
  });
  // menus close when you click anywhere outside them, or press Escape
  function closeMenus(except) {
    Array.prototype.forEach.call(document.querySelectorAll('details.pop[open]'), function (d) { if (d !== except) d.open = false; });
  }
  document.addEventListener('click', function (ev) { if (!ev.target.isConnected) return; closeMenus(ev.target.closest('details.pop')); });
  document.addEventListener('keydown', function (ev) { if (ev.key === 'Escape') closeMenus(null); });
  render();
})();
