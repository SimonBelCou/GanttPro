/*
 * Affichage : barre du haut, chiffres, alertes, liste, grille, légende.
 * Tout est reconstruit à chaque modification (déterministe, < 100 ms pour 1 000 tâches).
 * Appelle : I18n.t()
 * Appelée par : 190 fonctions (usage général)
 */
const t = (k, p) => I18n.t(k, p);
/**
 * Numéro du jour courant.
 * Appelle : Dates.todayDn()
 * Appelée par : listContext(), renderGantt(), statusOf()
 */
const today = () => Dates.todayDn();

let staticLang = '';
/**
 * Traduit les textes fixes du gabarit, seulement quand la langue a changé.
 * Appelle : I18n.getLang(), t()
 * Appelée par : renderAll()
 */
function applyStaticTexts() {
  // Les textes du gabarit ne changent qu'avec la langue : inutile de les réécrire à chaque affichage.
  if (staticLang === I18n.getLang()) return;
  staticLang = I18n.getLang();
  document.documentElement.lang = I18n.getLang();
  for (const el of document.querySelectorAll('[data-i18n]')) el.textContent = t(el.dataset.i18n);
  for (const el of document.querySelectorAll('[data-i18n-label]')) el.setAttribute('aria-label', t(el.dataset.i18nLabel));
}

/**
 * Durée affichée d'un élément : « jalon », ou un nombre de jours ouvrés (calculé pour une récapitulative).
 * Appelle : t()
 * Appelée par : buildPrintGantt(), renderGantt(), Tooltip.lines()
 */
function durText(task, r) {
  if (task.type === 'milestone') return t('dur.milestone');
  const d = task.type === 'summary' ? (r && !r.empty ? r.d : 0) : task.dur;
  return t('dur.days', { count: d });
}
/**
 * Prédécesseurs affichés dans la liste, avec type de lien et délai.
 * Appelle : t()
 * Appelée par : buildPrintGantt(), clipboardTsv(), listRow(), Tooltip.lines()
 */
function depsText(task) {
  return task.deps.map(d => d.id + (d.type !== 'FS' || d.lag ? ' ' + t('link.short.' + d.type) + (d.lag ? (d.lag > 0 ? '+' : '') + d.lag : '') : '')).join(', ');
}
/**
 * Ressources affichées dans la liste, avec leur pourcentage s'il n'est pas de 100 %.
 * Appelle : resById()
 * Appelée par : buildPrintGantt(), listRow(), Tooltip.lines()
 */
function resText(task) {
  return task.assign.map(a => { const r = resById(a.res); return r ? r.name + (a.units !== 100 ? ' ' + a.units + ' %' : '') : ''; }).filter(Boolean).join(', ');
}

/**
 * Tâches en conflit et en avertissement, pour les marquer en texte (EF-18, EF-30).
 * Appelle : aucune
 * Appelée par : buildPrintGantt(), renderAll()
 */
function flags() {
  const conflict = new Set(), warn = new Set();
  if (App.sched) {
    for (const c of App.sched.conflicts) c.tasks.forEach(id => conflict.add(id));
    for (const w of App.sched.warnings) warn.add(w.task);
  }
  return { conflict, warn };
}

/**
 * Met à jour la barre du haut : nom du projet, date de début, zoom, boutons.
 * Appelle : $(), I18n.getLang(), setText(), Settings.get(), t()
 * Appelée par : renderAll()
 */
function renderTopbar() {
  const p = App.project;
  const label = $('project-label');
  setText(label, `${p.emoji} ${p.name}`);
  label.setAttribute('aria-label', t('top.project', { name: p.name }));
  label.title = p.name; // nom complet visible au survol : l'étiquette peut être tronquée (10-base.css)
  const start = $('project-start');
  if (document.activeElement !== start) start.value = p.projectStart;
  setText($('zoom-level'), t('top.zoom', { pct: App.zoom }));
  $('btn-undo').disabled = !App.undo.length;
  $('btn-redo').disabled = !App.redo.length;
  const theme = Settings.get('theme') || DEFAULT_THEME;
  setText($('btn-theme'), t('top.theme', { theme: t('theme.' + theme) }));
  const lang = $('btn-lang');
  setText(lang, t('top.lang'));
  lang.setAttribute('lang', I18n.getLang() === 'fr' ? 'en' : 'fr');
  lang.setAttribute('aria-label', t('top.langLabel'));
  const n = App.sched ? App.sched.conflicts.length + App.sched.warnings.length : 0;
  const badge = $('btn-alerts');
  badge.hidden = n === 0;
  setText(badge, App.sched && App.sched.conflicts.length ? t('top.conflicts', { count: App.sched.conflicts.length }) : t('top.alerts', { count: n }));
  badge.setAttribute('aria-expanded', String(App.showAlerts && n > 0));
  badge.setAttribute('aria-controls', 'alerts');
  $('btn-resolve').hidden = !(App.sched && App.sched.conflicts.length);
  const mask = $('btn-mask');
  mask.setAttribute('aria-pressed', String(!!App.maskAmounts));
  const links = $('btn-links');
  setText(links, t('top.links', { state: t(App.showLinks ? 'state.on' : 'state.off') }));
  links.setAttribute('aria-pressed', String(App.showLinks));
  // Réordonner et changer de niveau sont indisponibles en vue regroupée (EF-86).
  for (const id of ['btn-up', 'btn-down', 'btn-indent', 'btn-outdent']) { const b = $(id); if (b) b.disabled = !!App.view.groupBy; }
  const lvl = $('leveling-mode');
  if (document.activeElement !== lvl) lvl.value = App.project.leveling || 'level';
}

/**
 * « 3 j de décalage (Alice : surcharge) » pour une tâche décalée par le nivellement (EF-106).
 * Appelle : resById(), t()
 * Appelée par : listRow(), renderGantt(), Tooltip.lines()
 */
function shiftText(r) {
  if (!r || !r.shift) return '';
  const res = resById(r.shift.res);
  return t('list.shift', { count: r.shift.days, res: res ? res.name : '', why: t('why.' + r.shift.kind) });
}

/**
 * Affiche les chiffres du planning, ou l'erreur de calcul s'il n'y a pas de planning.
 * Appelle : $(), clear(), h(), I18n.date(), I18n.number(), Metrics.globalProgress(), t(), viewActive()
 * Appelée par : renderAll()
 */
function renderKpis() {
  const box = clear($('kpis'));
  if (!App.sched) { box.append(h('p', { class: 'error', text: t(App.calcError || 'calc.error') })); return; }
  const s = App.sched, cal = s.cal;
  let first = Infinity;
  for (const r of s.tasks.values()) if (!r.empty) first = Math.min(first, r.s);
  if (first === Infinity) first = 0;
  let offDays = 0;
  for (let dn = cal.dnOf(first); dn <= s.projectEndDn; dn++) {
    const info = cal.dayInfo(dn);
    if (info && (info.kind === 'holiday' || info.kind === 'off')) offDays++;
  }
  const pct = Metrics.globalProgress(App.project);
  const item = (label, ...value) => h('div', { class: 'kpi' }, h('dt', { text: label }), h('dd', {}, value));
  const crit = s.criticalPath.join(' → ') || t('kpi.none');
  box.append(h('dl', {},
    item(t('kpi.duration'), t('kpi.days', { count: s.projectEnd - first + 1 })),
    item(t('kpi.start'), I18n.date(cal.dnOf(first))),
    item(t('kpi.end'), I18n.date(s.projectEndDn)),
    item(t('kpi.holidays'), String(offDays)),
    item(t('kpi.critical'), h('span', { class: 'critical-path', text: crit })),
    item(t('kpi.progress'), `${I18n.number(pct)} % `, h('progress', { max: 100, value: Math.round(pct), aria: { label: t('kpi.progress') } }))));
  if (typeof viewActive === 'function' && viewActive()) box.append(h('p', { class: 'hint whole', text: t('view.whole') }));
}

/**
 * Messages d'alerte à afficher : conflits de ressources et avertissements du planning.
 * Appelle : Dates.parse(), I18n.shortDate(), resById(), t(), taskById()
 * Appelée par : paintResolve(), renderAlerts(), reportSections()
 */
function alertMessages() {
  if (!App.sched) return [];
  const s = App.sched, out = [];
  for (const c of s.conflicts) {
    const r = resById(c.res);
    let peak = 0;
    for (let i = c.s; i <= c.e; i++) peak = Math.max(peak, s.loadOf(c.res, i) * 100 / (r.capacity || 100));
    out.push({ kind: 'conflict', text: t(c.kind === 'absence' ? 'alert.absence' : 'alert.overload', {
      res: r.name, pct: Math.round(peak), start: I18n.shortDate(c.startDn), end: I18n.shortDate(c.endDn), tasks: c.tasks.join(', ') }) });
  }
  for (const w of s.warnings) {
    const r = s.tasks.get(w.task);
    if (w.kind === 'deadline') {
      const task = taskById(w.task);
      out.push({ kind: 'warning', text: t('alert.deadline', { task: w.task, end: I18n.shortDate(r.endDn), deadline: I18n.shortDate(Dates.parse(task.deadline)) }) });
    }
    else if (w.kind === 'smooth') { const res = resById(w.res); out.push({ kind: 'warning', text: t('alert.smooth', { task: w.task, res: res ? res.name : '' }) }); }
    else {
      const p = s.tasks.get(w.pred);
      const own = w.type === 'FF' || w.type === 'SF' ? r.endDn : r.startDn;
      const other = w.type === 'SS' || w.type === 'SF' ? p.startDn : p.endDn;
      out.push({ kind: 'warning', text: t('alert.link.' + w.type, { task: w.task, date: I18n.shortDate(own), pred: w.pred, predDate: I18n.shortDate(other) }) });
    }
  }
  return out;
}

/**
 * Affiche la liste des alertes, si elle est ouverte et non vide.
 * Appelle : $(), alertMessages(), clear(), h()
 * Appelée par : renderAll()
 */
function renderAlerts() {
  const msgs = alertMessages();
  const box = $('alerts');
  box.hidden = !App.showAlerts || msgs.length === 0;
  const ul = clear($('alerts-list'));
  for (const m of msgs) ul.append(h('li', { class: m.kind }, h('span', { aria: { hidden: 'true' }, text: '⚠ ' }), m.text));
}

/**
 * Statut d'une tâche au jour courant, null sans planning calculé.
 * Appelle : Metrics.status(), today()
 * Appelée par : buildPrintGantt()
 */
function statusOf(task) {
  if (!App.sched) return null;
  return Metrics.status(task, App.sched, today());
}

/**
 * Libellé et totaux d'un groupe (EF-86).
 * Appelle : t()
 * Appelée par : renderList()
 */
function groupLabel(g) {
  const name = g.none ? t(App.view.groupBy === 'res' ? 'view.noRes' : 'view.noCat') : App.view.groupBy === 'status' ? t('status.' + g.key) : g.label;
  return { name, totals: t('view.groupTotals', { count: g.count, dur: g.dur, pct: g.pct }) };
}

/**
 * Cellule de tableau en texte seul (textContent, jamais innerHTML).
 * Appelle : aucune
 * Appelée par : listRow()
 */
function textCell(text, cls) {
  const td = document.createElement('td');
  if (cls) td.className = cls;
  td.textContent = text;
  return td;
}

/**
 * Cellule « Budget » ou « Coût réel » (EF-115, EF-127, EF-128) : forme compacte ; vide pour un jalon.
 * Appelle : Money.node()
 * Appelée par : listRow()
 */
function moneyCell(task, amts, key) {
  const td = document.createElement('td');
  td.className = 'money';
  if (task.type !== 'milestone') td.append(Money.node((amts.get(task.id) || { budget: 0, actual: 0 })[key], { compact: true }));
  return td;
}

/** En-tête et groupe de colonnes de la liste, reconstruits seulement quand les colonnes ou la langue changent (EF-143).
 *  @returns {string[]} les colonnes affichées, dans l'ordre. */
let headSignature = '';
/**
 * Reconstruit l'en-tête de la liste si ses colonnes ou la langue ont changé ; renvoie les colonnes affichées.
 * Appelle : $(), applyColWidths(), bindColumnHandles(), clear(), Columns.effective(), h(), I18n.getLang(), t()
 * Appelée par : renderList()
 */
function renderListHead() {
  const cols = Columns.effective(App.project);
  const sig = cols.join(',') + '|' + I18n.getLang();
  if (sig === headSignature) return cols;
  headSignature = sig;
  const table = $('tasks-table');
  clear(table.querySelector('colgroup')).append(...cols.map(k => h('col', { data: { col: k } })));
  clear(table.querySelector('thead tr')).append(...cols.map(k => h('th', { scope: 'col', data: { col: k } }, h('span', { text: t('col.' + k) }))));
  bindColumnHandles();
  applyColWidths();
  return cols;
}

/**
 * Mémoïsation bornée à un affichage : une Map par appel, jetée avec le rendu (EX-25).
 * @param {(k:any) => any} f  @returns {(k:any) => any} f mémorisée
 * Appelle : aucune
 * Appelée par : listContext(), renderGantt()
 */
function memoOf(f) { const m = new Map(); return k => { let v = m.get(k); if (v === undefined) { v = f(k); m.set(k, v); } return v; }; }

/**
 * Valeurs communes à toutes les lignes d'un affichage de la liste, calculées une fois (EX-15, EX-25) :
 * date du jour, libellés fixes, tâches dont l'échéance est dépassée, textes de durée et de statut déjà traduits.
 * @returns {object} contexte passé à listRow()
 * Appelle : memoOf(), t(), today()
 * Appelée par : renderList()
 */
function listContext(fl, amts, noRes) {
  return {
    fl, amts, noRes,
    today: today(),
    draggable: !App.view.groupBy,
    showTags: !!App.view.showTags,
    lbl: { critical: t('list.critical'), conflict: t('list.conflict'), warning: t('list.warning'), late: t('list.deadlineLate'), notes: t('list.notes'), mark: t('sel.mark') + ' ' },
    // Un ensemble plutôt qu'un parcours des avertissements à chaque ligne (motif quadratique évité).
    deadlineLate: new Set(App.sched ? App.sched.warnings.filter(w => w.kind === 'deadline').map(w => w.task) : []),
    statusText: memoOf(st => t('status.' + st)),
    daysText: memoOf(d => t('dur.days', { count: d })),
    msText: t('dur.milestone'),
  };
}

/**
 * Élément simple créé directement (createElement, textContent) : même sûreté que h(), sans son coût générique,
 * pour les milliers de nœuds d'un grand projet (EX-25).
 * Appelle : aucune
 * Appelée par : listRow()
 */
function elt(tag, cls, text) {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text !== undefined) e.textContent = text;
  return e;
}

/**
 * Ligne de tâche de la liste. Même DOM qu'auparavant (classes, attributs, textes, ordre des cellules) ;
 * les nœuds fréquents sont créés directement et les textes répétés viennent du contexte (EX-25).
 * @param {{task, flat?, dim?, hit?}} it  @param {string[]} cols colonnes affichées  @param {object} ctx listContext()
 * @returns {HTMLTableRowElement}
 * Appelle : 15 fonctions
 * Appelée par : renderList()
 */
function listRow(it, cols, ctx) {
  const { fl, lbl } = ctx;
  const task = it.task, id = task.id;
  const r = App.sched && App.sched.tasks.get(id);
  const depth = it.flat ? 0 : ancestorsOf(id).length;
  const crit = r && r.critical && task.type !== 'summary';
  const st = App.sched ? Metrics.status(task, App.sched, ctx.today) : null;
  const conflict = fl.conflict.has(id), warn = fl.warn.has(id);
  const marks = [];
  if (crit) marks.push(lbl.critical);
  if (conflict) marks.push(lbl.conflict);
  if (warn) marks.push(lbl.warning);
  if (r && r.shift) marks.push(shiftText(r));
  const late = task.deadline && warn && ctx.deadlineLate.has(id);
  if (late) marks.push(lbl.late);
  const nameCell = elt('td', 'name');
  nameCell.style.setProperty('--depth', String(depth));
  if (task.type === 'summary' && !it.flat) {
    nameCell.append(h('button', { type: 'button', class: 'toggle icon', data: { click: 'toggleCollapse', arg: id },
      aria: { expanded: String(!task.collapsed), label: task.name } }, task.collapsed ? '▸' : '▾'));
  }
  const sel = document.createElement('button');
  sel.type = 'button';
  sel.className = 'select';
  sel.dataset.click = 'selectTask';
  sel.dataset.arg = id;
  if (App.selected === id) sel.setAttribute('aria-current', 'true');
  if (App.multi.has(id)) sel.append(elt('span', 'sr-only', lbl.mark));
  sel.append((task.type === 'milestone' ? '◆ ' : '') + task.name + (task.forcedStart ? ' 📌' : '') + (task.notBefore && !task.forcedStart ? ' ⏳' : ''));
  nameCell.append(sel);
  if (task.deadline) {
    const dl = Dates.parse(task.deadline);
    nameCell.append(' ', h('span', { class: ['flag', late && 'late'], title: t('list.deadline', { date: I18n.shortDate(dl) }) },
      '🚩', h('span', { class: 'sr-only', text: ' ' + t('list.deadline', { date: I18n.date(dl) }) })));
  }
  if (task.notes || task.comments.length) nameCell.append(' ', h('span', { title: lbl.notes }, '📝', h('span', { class: 'sr-only', text: ' ' + lbl.notes })));
  if (ctx.showTags && task.tags.length) { nameCell.append(' '); for (const tg of task.tags) nameCell.append(elt('span', 'tag-pill', tg), ' '); }
  if (marks.length) nameCell.append(' ', elt('span', 'marks' + (!crit && !conflict && !warn ? ' info' : ''), (conflict || warn ? '⚠ ' : '') + marks.join(', ')));
  const tr = document.createElement('tr');
  if (ctx.draggable) tr.setAttribute('draggable', 'true');
  tr.className = [task.type, crit && 'critical', isSelected(id) && 'selected', conflict && 'conflict', it.dim && 'dim', it.hit && 'hit'].filter(Boolean).join(' ');
  tr.dataset.id = id;
  // Une cellule par colonne affichée, dans l'ordre choisi ; chaque cellule n'est construite que si sa colonne l'est.
  for (const k of cols) {
    let c;
    switch (k) {
      case 'id':
        c = textCell(id, 'id');
        if (crit) { const dot = elt('span', 'crit-dot', '● '); dot.setAttribute('aria-hidden', 'true'); c.prepend(dot); }
        break;
      case 'name': c = nameCell; break;
      case 'dur': c = textCell(task.type === 'milestone' ? ctx.msText : ctx.daysText(task.type === 'summary' ? (r && !r.empty ? r.d : 0) : task.dur)); break;
      case 'start': c = textCell(r && !r.empty ? I18n.numDate(r.startDn) : '', 'date'); break;
      case 'end': c = textCell(r && !r.empty ? I18n.numDate(r.endDn) : '', 'date'); break;
      case 'rstart': { const d = Dates.parse(task.realStart); c = textCell(d != null ? I18n.numDate(d) : '', 'date'); break; }
      case 'rend': { const d = Dates.parse(task.realEnd); c = textCell(d != null ? I18n.numDate(d) : '', 'date'); break; }
      case 'deps': c = textCell(depsText(task)); break;
      case 'res': c = textCell(task.type === 'task' ? (resText(task) || ctx.noRes) : ''); break;
      case 'status': c = textCell(st ? ctx.statusText(st) : '', 'status ' + (st || '')); break;
      case 'budget': case 'actual': c = moneyCell(task, ctx.amts, k); break;
      default: continue;
    }
    tr.append(c);
  }
  return tr;
}

/**
 * Reconstruit les lignes de la liste des tâches.
 * Appelle : $(), Budget.amounts(), clear(), groupLabel(), h(), I18n.date(), listContext(), listRow(),
 *   renderListHead(), t()
 * Appelée par : renderAll()
 */
function renderList(items, fl) {
  const noRes = t('list.noRes');
  const body = clear($('task-rows'));
  const s = App.sched;
  const frag = document.createDocumentFragment();
  const amts = Budget.amounts(App.project); // budget et coût réel de chaque ligne (RG-36)
  const cols = renderListHead(); // colonnes affichées, dans l'ordre du projet (EF-143)
  const ctx = listContext(fl, amts, noRes);
  const auto = (key, dn) => h('tr', { class: 'auto-ms' },
    h('td', { text: '◆' }), h('td', { text: `${t(key)} — ${dn != null ? I18n.date(dn) : ''}` }), cols.slice(2).map(() => h('td')));
  frag.append(auto('list.msStart', s ? s.cal.dnOf(0) : null));
  for (const it of items) {
    if (it.group) {
      const { name, totals } = groupLabel(it.group);
      const open = !App.view.collapsedGroups.has(it.group.key);
      frag.append(h('tr', { class: 'group-row' }, h('td', { colspan: cols.length },
        h('button', { type: 'button', class: 'toggle', data: { click: 'toggleGroup', arg: it.group.key }, aria: { expanded: String(open) } },
          open ? '▾ ' : '▸ ', h('strong', { text: name }), ` — ${totals}`))));
      continue;
    }
    frag.append(listRow(it, cols, ctx));
  }
  frag.append(auto('list.msEnd', s ? s.projectEndDn : null));
  body.append(frag);
}

/**
 * Fenêtre de temps de la grille (EF-17) : toutes les dates affichées.
 * Appelle : Dates.mondayOf(), Dates.parse(), shownBaselines()
 * Appelée par : buildPrintGantt(), ganttPng(), renderGantt()
 */
function gridRange() {
  const s = App.sched;
  let lo = s.cal.dnOf(0), hi = s.projectEndDn;
  lo = Math.min(lo, Dates.parse(App.project.projectStart));
  for (const r of s.tasks.values()) if (!r.empty) { lo = Math.min(lo, r.startDn); hi = Math.max(hi, r.endDn); }
  for (const task of App.project.tasks) for (const k of ['realStart', 'realEnd']) { const d = Dates.parse(task[k]); if (d != null) { lo = Math.min(lo, d); hi = Math.max(hi, d); } }
  for (const b of shownBaselines()) for (const bt of b.tasks) { lo = Math.min(lo, Dates.parse(bt.start)); hi = Math.max(hi, Dates.parse(bt.end)); }
  return { from: Dates.mondayOf(lo), to: Dates.mondayOf(hi) + 13 };
}

/**
 * Baselines à tracer sur le Gantt.
 * Appelle : aucune
 * Appelée par : baselineTexts(), gridRange(), renderGantt()
 */
const shownBaselines = () => App.project.baselines.filter(b => b.shownOnGantt);

/**
 * Texte d'une barre de baseline pour le nom accessible et l'infobulle (EF-34).
 * Appelle : Dates.parse(), I18n.date(), shownBaselines(), t()
 * Appelée par : renderGantt(), Tooltip.lines()
 */
function baselineTexts(taskId) {
  return shownBaselines().map(b => {
    const bt = b.tasks.find(x => x.id === taskId);
    return bt ? t('gantt.baseline', { name: b.name, start: I18n.date(Dates.parse(bt.start)), end: I18n.date(Dates.parse(bt.end)) }) : null;
  }).filter(Boolean);
}

/**
 * Reconstruit la grille de Gantt : échelle, barres, jalons, liens, baselines.
 * Appelle : 27 fonctions
 * Appelée par : renderAll()
 */
function renderGantt(items, fl) {
  const rows = items.filter(it => it.task).map(it => it.task);
  const inner = clear($('gantt-inner'));
  const s = App.sched;
  if (!s) return;
  const { from, to } = gridRange();
  const dayW = 26 * App.zoom / 100 / 7;
  const days = to - from + 1;
  // Marge à gauche : la poignée de début d'une barre qui commence au premier jour reste atteignable
  // (elle déborde de 12 px à gauche de la barre).
  const PAD = 16;
  const width = Math.max(1, Math.round(days * dayW) + PAD);
  inner.style.setProperty('--grid-w', width + 'px');
  const x = dn => PAD + (dn - from) * dayW;
  App.grid = { from, dayW, pad: PAD };

  // En-tête sur deux lignes : les mois, puis le lundi de chaque semaine (vue semaine) ;
  // sous 60 % de zoom, les mois seuls (RG-21). Les jours fériés sont signalés par semaine (EF-16).
  const head = h('div', { class: 'g-head' });
  const monthView = App.zoom < 60;
  const cell = (cls, a, b, text, title) => {
    const c = h('div', { class: cls, text, title: title || undefined });
    c.style.setProperty('left', x(a) + 'px');
    c.style.setProperty('width', ((b - a + 1) * dayW) + 'px');
    return c;
  };
  for (const p of Metrics.periods(from, to, 'month')) {
    const a = Math.max(p.start, from), b = Math.min(p.end, to);
    const mc = cell('g-col month' + (monthView ? ' full' : ''), a, b, I18n.monthLabelFit(p.start, (b - a + 1) * dayW), I18n.monthLabel(p.start));
    mc.setAttribute('aria-hidden', 'true');
    head.append(mc);
  }
  if (!monthView) {
    for (const p of Metrics.periods(from, to, 'week')) {
      const names = [];
      for (let dn = p.start; dn <= p.end; dn++) { const info = s.cal.dayInfo(dn); if (info && info.kind === 'holiday') names.push(t(info.key)); }
      const c = cell(['g-col', 'week', names.length && 'has-holiday'].filter(Boolean).join(' '), p.start, p.end,
        String(Dates.ymd(p.start).d).padStart(2, '0'), names.join(', '));
      if (!names.length) c.setAttribute('aria-hidden', 'true');
      if (names.length) {
        // EF-16 : le nom du jour férié se lit au survol (title) et au focus clavier.
        c.setAttribute('tabindex', '0'); c.setAttribute('role', 'note');
        c.setAttribute('aria-label', `${t('gantt.week', { date: I18n.shortDate(p.start) })} : ${names.join(', ')}`);
      }
      head.append(c);
    }
  }
  inner.append(head);

  const body = h('div', { class: 'g-body' });
  body.style.setProperty('--rows', String(items.length + 2));
  // Jours non travaillés en fond atténué.
  for (let dn = from; dn <= to; dn++) {
    if (s.cal.isWork(dn)) continue;
    let end = dn;
    while (end + 1 <= to && !s.cal.isWork(end + 1)) end++;
    const off = h('div', { class: 'g-off', aria: { hidden: 'true' } });
    off.style.setProperty('left', x(dn) + 'px');
    off.style.setProperty('width', ((end - dn + 1) * dayW) + 'px');
    body.append(off);
    dn = end;
  }
  const td = today();
  if (td >= from && td <= to) {
    const line = h('div', { class: 'g-today', title: t('gantt.today') });
    line.style.setProperty('left', x(td + 0.5) + 'px');
    body.append(line);
  }

  const bls = shownBaselines();
  body.classList.toggle('with-bl', bls.length > 0);
  // Ligne de la grille créée directement (enfants : nœuds, tableaux de nœuds ou null), même DOM que h() (EX-25).
  const row = (...children) => {
    const g = document.createElement('div');
    g.className = 'g-row';
    for (const c of children.flat()) if (c) g.append(c);
    return g;
  };
  // Textes répétés d'une barre à l'autre, calculés une fois par affichage (EX-25).
  const dateText = memoOf(dn => I18n.date(dn));
  const statusText = memoOf(st => t('status.' + st));
  const inkOf = memoOf(c => inkOn(c));
  const lbl = { critical: t('list.critical'), conflict: t('list.conflict'), forced: t('gantt.forced') };
  const rowOf = new Map(); // id → index de ligne visible, pour les flèches
  items.forEach((it, i) => { if (it.task && !rowOf.has(it.task.id)) rowOf.set(it.task.id, i + 1); });
  const msAuto = (dn, cls) => { const m = h('div', { class: 'ms auto ' + cls, aria: { hidden: 'true' } }); m.style.setProperty('left', x(dn + 0.5) + 'px'); return row(m); };
  body.append(msAuto(s.cal.dnOf(0), 'start'));
  for (const it of items) {
    if (it.group) {
      const gr = h('div', { class: 'g-row g-group', aria: { hidden: 'true' } });
      // EF-72 : en regroupement par ressource, les absences sont hachurées sur l'en-tête du groupe.
      const res = App.view.groupBy === 'res' && resById(it.group.key);
      if (res) for (const a of res.absences) {
        const z = h('div', { class: 'g-absence', title: a.label || t('load.absent') });
        z.style.setProperty('left', x(Dates.parse(a.start)) + 'px');
        z.style.setProperty('width', ((Dates.parse(a.end) - Dates.parse(a.start) + 1) * dayW) + 'px');
        gr.append(z);
      }
      body.append(gr);
      continue;
    }
    const task = it.task;
    const r = s.tasks.get(task.id);
    if (!r || r.empty) { body.append(row()); continue; }
    const st = Metrics.status(task, s, td);
    const cat = catById(task.cat);
    const color = safeColor(cat && cat.color);
    const pct = Metrics.pctOf(task, s);
    const common = { role: 'button', tabindex: '0', data: { click: 'selectTask', arg: task.id } };
    let el, realBand = null;
    if (task.type === 'milestone') {
      el = h('div', { ...common, class: ['ms', pct >= 100 && 'reached', r.critical && 'critical', App.selected === task.id && 'selected'],
        aria: { label: t('gantt.milestone', { id: task.id, name: task.name, date: I18n.date(r.startDn), status: t('status.' + st) }) } });
      el.style.setProperty('left', x(r.startDn + 0.5) + 'px');
      if (rows.length <= HANDLES_EAGER || isSelected(task.id)) ensureHandles(el);
    } else if (task.type === 'summary') {
      el = h('div', { ...common, class: ['sbar', App.selected === task.id && 'selected'],
        aria: { label: t('gantt.summary', { id: task.id, name: task.name, start: I18n.date(r.startDn), end: I18n.date(r.endDn), pct }) } });
      el.style.setProperty('left', x(r.startDn) + 'px');
      el.style.setProperty('width', Math.max(4, (r.endDn - r.startDn + 1) * dayW) + 'px');
    } else {
      const conflict = fl.conflict.has(task.id);
      const extra = [r.critical && lbl.critical, conflict && lbl.conflict, task.forcedStart && lbl.forced, shiftText(r)].filter(Boolean);
      // Barre créée directement (createElement) : même DOM que h(), plus rapide sur 1 000 tâches (EX-25).
      el = document.createElement('div');
      el.setAttribute('role', 'button');
      el.setAttribute('tabindex', '0');
      el.dataset.click = 'selectTask';
      el.dataset.arg = task.id;
      el.className = ['bar', r.critical && 'critical', conflict && 'conflict', isSelected(task.id) && 'selected'].filter(Boolean).join(' ');
      el.setAttribute('aria-label', t('gantt.bar', { id: task.id, name: task.name, start: dateText(r.startDn), end: dateText(r.endDn), dur: durText(task, r), pct, status: statusText(st) }) + (extra.length ? ', ' + extra.join(', ') : ''));
      const done = document.createElement('span');
      done.className = 'done';
      done.setAttribute('aria-hidden', 'true');
      const label = document.createElement('span');
      label.className = 'bar-label';
      label.setAttribute('aria-hidden', 'true');
      label.textContent = (conflict ? '⚠ ' : '') + task.id + (task.forcedStart ? ' 📌' : task.notBefore ? ' ⏳' : '');
      el.append(done, label);
      el.style.setProperty('left', x(r.startDn) + 'px');
      el.style.setProperty('width', Math.max(4, (r.endDn - r.startDn + 1) * dayW) + 'px');
      el.style.setProperty('--c', color);
      el.style.setProperty('--ink', inkOf(color));
      el.firstChild.style.setProperty('width', pct + '%');
      // Poignées des gestes (EF-74 à EF-77) : créées au survol, au toucher ou au focus (ensureHandles), pour
      // garder un affichage rapide sur 1 000 tâches (EX-15) ; le clavier a ses équivalents (EF-78).
      // A-54 (15/10/2026) : une barre sélectionnée a toujours ses poignées, quelle que soit la taille du projet,
      // pour qu'elles soient visibles et atteignables sur une tablette, où le survol n'existe pas.
      el.dataset.pct = String(pct);
      if (rows.length <= HANDLES_EAGER || isSelected(task.id)) ensureHandles(el);
      // Bande des dates réelles, couleur de la première ressource (EF-21).
      const rs = Dates.parse(task.realStart);
      if (rs != null) {
        const re = Dates.parse(task.realEnd) ?? Math.max(rs, today());
        const res0 = task.assign[0] && resById(task.assign[0].res);
        realBand = h('div', { class: 'real-band', aria: { hidden: 'true' } });
        realBand.style.setProperty('left', x(rs) + 'px');
        realBand.style.setProperty('width', Math.max(3, (re - rs + 1) * dayW) + 'px');
        realBand.style.setProperty('background', safeColor(res0 && res0.color, '#8a94a6'));
      }
    }
    const blText = bls.length ? baselineTexts(task.id) : [];
    if (blText.length) el.setAttribute('aria-label', el.getAttribute('aria-label') + ', ' + blText.join(', '));
    // Fines barres de baseline, empilées sous la barre (EF-34).
    const minis = bls.map((b, k) => {
      const bt = b.tasks.find(x => x.id === task.id);
      if (!bt) return null;
      const a = Dates.parse(bt.start), z = Dates.parse(bt.end);
      const m = h('div', { class: 'bl', aria: { hidden: 'true' }, title: `${b.name} : ${I18n.shortDate(a)} → ${I18n.shortDate(z)}` });
      m.style.setProperty('left', x(a) + 'px');
      m.style.setProperty('width', Math.max(3, (z - a + 1) * dayW) + 'px');
      m.style.setProperty('top', (28 + k * 2) + 'px');
      m.style.setProperty('background', safeColor(b.color));
      return m;
    });
    if (it.dim) el.classList.add('dim');
    body.append(row(el, realBand, minis));
  }
  body.append(msAuto(s.projectEndDn, 'end'));
  if (App.showLinks && !App.view.groupBy) body.append(linkArrows(rows, rowOf, x, dayW, items.length));
  inner.append(body);
}

/** Au-delà de ce nombre de lignes, les poignées des gestes ne sont créées qu'à l'approche d'une barre. */
const HANDLES_EAGER = 300;
const SVG_NS = 'http://www.w3.org/2000/svg';
/**
 * Élément SVG ; mêmes interdits que h() (pas d'attribut on… ni style).
 * Appelle : aucune
 * Appelée par : cpiSpiDiagram(), linkArrows(), loadChart(), sCurveChart(), startGesture()
 */
function svg(tag, attrs = {}, ...children) {
  const el = document.createElementNS(SVG_NS, tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (v === undefined || v === null) continue;
    if (FORBIDDEN_ATTR.test(k)) throw new Error('attribut interdit : ' + k);
    if (k === 'text') el.textContent = String(v); else el.setAttribute(k, String(v));
  }
  for (const c of children.flat(Infinity)) if (c) el.append(c);
  return el;
}

/**
 * Flèches de dépendance (EF-45) : du bord du prédécesseur au bord du successeur selon le type.
 * Appelle : svg(), t(), taskById()
 * Appelée par : renderGantt()
 */
function linkArrows(rows, rowOf, x, dayW, count) {
  const s = App.sched;
  const rowH = 34, mid = i => i * rowH + rowH / 2;
  const height = (count + 2) * rowH;
  const layer = svg('svg', { class: 'g-links', 'aria-hidden': 'true', height, width: '100%' },
    svg('defs', {}, ['n', 'c'].map(k => svg('marker', { id: 'arrow-' + k, viewBox: '0 0 8 8', refX: 7, refY: 4, markerWidth: 7, markerHeight: 7, orient: 'auto-start-reverse' },
      svg('path', { d: 'M0,0 L8,4 L0,8 z', class: 'head-' + k })))));
  for (const task of rows) {
    const rs = s.tasks.get(task.id);
    if (!rs || rs.empty || !rowOf.has(task.id)) continue;
    for (const d of task.deps) {
      const rp = s.tasks.get(d.id);
      if (!rowOf.has(d.id) || !rp) continue;
      const predMs = taskById(d.id).type === 'milestone', succMs = task.type === 'milestone';
      const edge = (r, ms, atEnd) => (ms ? x(r.startDn + 0.5) : atEnd ? x(r.endDn + 1) : x(r.startDn));
      const fromEnd = d.type === 'FS' || d.type === 'FF', toEnd = d.type === 'FF' || d.type === 'SF';
      const x1 = edge(rp, predMs, fromEnd), y1 = mid(rowOf.get(d.id));
      const x2 = edge(rs, succMs, toEnd), y2 = mid(rowOf.get(task.id));
      const out = fromEnd ? 6 : -6, inn = toEnd ? 6 : -6;
      const crit = rp.critical && rs.critical;
      const path = `M${x1},${y1} h${out} V${(y1 + y2) / 2} H${x2 + inn} V${y2} H${x2}`;
      layer.append(svg('g', { 'data-click': 'editLink', 'data-arg': task.id },
        svg('path', { d: path, class: 'link-hit' }),
        svg('path', { d: path, class: crit ? 'link critical' : 'link', 'marker-end': `url(#arrow-${crit ? 'c' : 'n'})` },
          svg('title', { text: `${d.id} → ${task.id} (${t('link.' + d.type)}${d.lag ? ', ' + (d.lag > 0 ? '+' : '') + d.lag + ' j' : ''})` }))));
    }
  }
  return layer;
}

/**
 * Reconstruit la légende : catégories, symboles, ressources, statuts.
 * Appelle : $(), clear(), h(), safeColor(), t()
 * Appelée par : renderAll()
 */
function renderLegend() {
  const box = clear($('legend-body'));
  const swatch = c => { const sw = h('span', { class: 'swatch', aria: { hidden: 'true' } }); sw.style.setProperty('background', safeColor(c)); return sw; };
  const items = [
    ...App.project.categories.map(c => h('li', {}, swatch(c.color), c.name)),
    h('li', {}, h('span', { class: 'swatch critical', aria: { hidden: 'true' } }), t('legend.critical')),
    h('li', {}, t('legend.forced')), h('li', {}, t('legend.notBefore')), h('li', {}, t('legend.deadline')), h('li', {}, t('legend.milestone')),
    App.project.baselines.some(b => b.shownOnGantt) ? h('li', {}, h('span', { class: 'swatch thin', aria: { hidden: 'true' } }), t('legend.baseline')) : null,
    h('li', {}, h('span', { class: 'swatch today', aria: { hidden: 'true' } }), t('legend.today')),
    h('li', {}, t('legend.conflict')),
  ];
  box.append(h('ul', {}, items));
  // Ressources (couleur de la bande des dates réelles et de l'avatar) et statuts, toujours en texte (EF-46).
  if (App.project.resources.length) box.append(h('ul', { aria: { label: t('legend.resources') } }, h('li', { class: 'strong', text: t('legend.resources') + ' :' }),
    App.project.resources.map(r => h('li', {}, swatch(r.color), r.name))));
  box.append(h('ul', { aria: { label: t('legend.statuses') } }, h('li', { class: 'strong', text: t('legend.statuses') + ' :' }),
    ['done', 'ongoing', 'late', 'notStarted', 'upcoming'].map(k => h('li', { class: 'status-key ' + k, text: t('status.' + k) }))));
}

/**
 * Réaffiche toute la page. À appeler après tout changement de données ou d'affichage.
 * Appelle : applyShortcutTips(), renderAll(), RenderIndex.close(), RenderIndex.open()
 * Appelée par : 42 fonctions (usage général)
 */
function render() {
  // Index des tâches pour la durée de l'affichage (taskById, ancestorsOf en temps constant, EX-15).
  RenderIndex.open(App.project.tasks);
  try { renderAll(); } finally { RenderIndex.close(); }
  applyShortcutTips();
}
/**
 * Corps de render() : reconstruit chaque zone, puis rend le focus à l'élément qui l'avait.
 * Appelle : 17 fonctions
 * Appelée par : render()
 */
function renderAll() {
  // Le DOM est reconstruit : on rend le focus à l'élément équivalent (même id) s'il existait.
  const focusId = document.activeElement && document.activeElement.id;
  Tooltip.hide();
  applyStaticTexts();
  renderTopbar();
  renderKpis();
  renderAlerts();
  const fl = flags();
  const items = viewItems();
  renderViewbar();
  renderSelbar();
  renderListToggle();
  reserveLabelWidths(false); // après les textes des barres, avant les mesures de la mise en page
  renderList(items, fl);
  renderGantt(items, fl);
  refreshLayout();
  renderLegend();
  Tabs.paint();
  if (focusId && document.activeElement !== $(focusId) && $(focusId) && !document.querySelector('dialog[open]')) $(focusId).focus();
}
