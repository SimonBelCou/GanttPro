/* Onglet « Budget » du tableau de bord (EF-117 à EF-119, RG-37 à RG-40) : indicateurs, tableau par catégorie,
 * courbe en S des coûts séparée de la courbe d'avancement, et son équivalent texte. */

/**
 * Graduations « rondes » (1, 2, 5 × 10^k centimes) jusqu'au maximum des valeurs (montants en centimes, null ignoré).
 * Appelle : aucune
 * Appelée par : paintBudget(), paintEvmCurves()
 */
function costScale(all) {
  const max = all.reduce((a, v) => (v != null && v > a ? v : a), 0);
  if (max <= 0) return { max: 10000, ticks: [0, 10000] };
  const raw = max / 4, mag = Math.max(1, 10 ** Math.floor(Math.log10(raw))), norm = raw / mag;
  const step = (norm <= 1 ? 1 : norm <= 2 ? 2 : norm <= 5 ? 5 : 10) * mag;
  const top = Math.ceil(max / step) * step;
  const ticks = [];
  for (let v = 0; v <= top; v += step) ticks.push(v);
  return { max: top, ticks };
}

/**
 * Tuile d'indicateur (titre, valeur) et cellule de montant, communes aux sections de l'onglet Budget.
 * Appelle : h()
 * Appelée par : paintBudget(), paintRatesCost()
 */
const budgetTile = (label, ...value) => h('div', { class: 'tile' }, h('dt', { text: label }), h('dd', {}, value));
/**
 * Cellule de tableau contenant un montant.
 * Appelle : h(), Money.node()
 * Appelée par : paintBudget(), paintEvmCurves(), paintRatesCost()
 */
const amountCell = cents => h('td', { class: 'num' }, Money.node(cents));
/**
 * Réglages d'axe et de format d'une courbe en montants : graduations de costScale(), axe compact sans « ,00 ».
 * Appelle : Money.text()
 * Appelée par : paintBudget(), paintEvmCurves()
 */
const moneyAxis = scale => ({
  max: scale.max, ticks: scale.ticks, axis: v => (v === 0 ? '0' : Money.text(v, { compact: true }).replace(/[,.]00(?=\D|$)/, '')),
  fmt: v => Money.text(v, { compact: true }), fmtFull: v => Money.text(v),
});

/**
 * Coût des ressources d'une ligne : quand une de ses affectations a des jours sans taux (RG-57), « (partiel) », ou
 * « (sans taux) » si rien n'a pu être valorisé ; le montant n'est jamais pris pour complet (CLAUDE.md §11).
 * Appelle : h(), Money.node(), t()
 * Appelée par : paintRatesCost()
 */
const rateCostCell = c => h('td', { class: 'num' }, Money.node(c.cents), c.unrated ? h('span', { class: 'hint', text: ` (${t(c.cents ? 'rt.partialRow' : 'rt.noRate')})` }) : null);

/**
 * Remplit l'onglet Budget du tableau de bord.
 * Appelle : 19 fonctions
 * Appelée par : paintDashboard()
 */
function paintBudget(panel) {
  const P = App.project, tot = Budget.totals(P);
  const remaining = tot.remaining < 0
    ? [t('bud.overrun') + ' ', Money.node(-tot.remaining)]
    : [Money.node(tot.remaining)];
  panel.append(h('dl', { class: 'tiles amounts', id: 'bud-tiles' },
    budgetTile(t('bud.bac'), Money.node(tot.bac)), budgetTile(t('bud.provision'), Money.node(tot.provision)), budgetTile(t('bud.total'), Money.node(tot.total)),
    budgetTile(t('bud.actual'), Money.node(tot.actual)), budgetTile(t('bud.remaining'), ...remaining)));

  // Tableau par catégorie (RG-40).
  const cats = Budget.byCategory(P);
  panel.append(h('section', { class: 'dash-section', aria: { labelledby: 'bud-cat-h' } },
    h('h3', { id: 'bud-cat-h', text: t('bud.byCat') }),
    h('div', { class: 'table-scroll' }, h('table', { class: 'manage', id: 'bud-cats' },
      h('thead', {}, h('tr', {}, [t('bud.cat'), t('f.budget'), t('f.actual'), t('bud.gap')].map(x => h('th', { scope: 'col', text: x })))),
      h('tbody', {}, cats.rows.map(r => h('tr', {}, h('th', { scope: 'row', text: r.id ? r.name : t('view.noCat') }), amountCell(r.budget), amountCell(r.actual), amountCell(r.gap)))),
      h('tfoot', {}, h('tr', {}, h('th', { scope: 'row', text: t('bud.sum') }), amountCell(cats.total.budget), amountCell(cats.total.actual), amountCell(cats.total.gap)))))));

  if (Rates.hasRates(P)) paintRatesCost(panel, tot);

  // Courbe en S des coûts (RG-38, RG-39).
  const curve = Budget.costCurve(P, App.sched, Dates.todayDn(), Dash.unit, { ongoing: Dash.ongoing });
  const scale = costScale([...curve.planned, ...curve.real, ...Object.values(curve.baselines).flat()]);
  const opts = {
    ...moneyAxis(scale),
    title: 'bud.curve', desc: (c, last) => t('bud.curveDesc', { planned: Money.text(last(c.planned)), real: Money.text(last(c.real)) }),
  };
  const unit = h('fieldset', { class: 'inline' }, h('legend', { text: t('dash.unit') }),
    ['week', 'month'].map(u => h('span', {}, h('input', { type: 'radio', name: 'sc-unit', id: 'sc-' + u, value: u, checked: Dash.unit === u, data: { change: 'dashUnit' } }),
      h('label', { for: 'sc-' + u, text: ' ' + t('dash.' + u) }))));
  const ongoing = h('span', {}, h('input', { type: 'checkbox', id: 'bud-ongoing', checked: Dash.ongoing, data: { change: 'dashOngoing' } }), h('label', { for: 'bud-ongoing', text: ' ' + t('bud.ongoing') }));
  const toggle = h('button', { type: 'button', data: { click: 'dashCostValues' }, aria: { expanded: String(Dash.showCostValues), controls: 'bud-values', describedby: 'bud-curve-h' } },
    t(Dash.showCostValues ? 'dash.hideValues' : 'dash.showValues'));
  panel.append(h('section', { class: 'dash-section', aria: { labelledby: 'bud-curve-h' } },
    h('h3', { id: 'bud-curve-h', text: t('bud.curve') }), h('div', { class: 'row' }, unit, ongoing, toggle),
    curveLegend(), sCurveChart(curve, opts), h('p', { class: 'hint', text: t(Dash.ongoing ? 'bud.noteOngoing' : 'bud.note') }),
    Dash.showCostValues ? curveTable(curve, { cell: amountCell, id: 'bud-values', caption: 'bud.valuesCaption' }) : null));
  paintEvmCurves(panel, paintEvm(panel));
}

/**
 * Coût des ressources (étape C, EF-149, RG-55 à RG-58) : tableau par ressource, comparé au budget saisi des tâches, qui reste
 * la référence du BAC (A.8 ligne 18). Le total est dit PARTIEL quand une affectation n'a pas de taux pour tous ses jours.
 * Appelle : amountCell(), budgetTile(), h(), Money.node(), pdText(), rateCostCell(), Rates.compute(),
 *   rateTodayNode(), t()
 * Appelée par : paintBudget()
 */
function paintRatesCost(panel, tot) {
  const P = App.project, costs = Rates.compute(P, App.sched);
  const gap = tot.bac - costs.total.cents;
  const rows = P.resources.filter(r => costs.byRes.get(r.id).assignments > 0).map(r => {
    const c = costs.byRes.get(r.id), pf = (P.profiles || []).find(x => x.id === r.profile);
    return h('tr', {}, h('th', { scope: 'row', text: r.name }), h('td', { text: pf ? pf.name : '' }), h('td', { class: 'num', text: pdText(c.pd) }),
      h('td', { class: 'num' }, rateTodayNode(r)), rateCostCell(c), amountCell(c.est));
  });
  const tt = costs.total;
  panel.append(h('section', { class: 'dash-section', id: 'bud-rates', aria: { labelledby: 'bud-rates-h' } },
    h('h3', { id: 'bud-rates-h', text: t('rt.tab') }),
    h('p', { class: 'hint', text: t('rt.tabIntro') }),
    h('dl', { class: 'tiles amounts', id: 'bud-rates-tiles' }, budgetTile(t('bud.bac'), Money.node(tot.bac)), budgetTile(t('rt.costTotal'), Money.node(tt.cents)),
      budgetTile(t('rt.gap'), gap < 0 ? [t('bud.overrun') + ' ', Money.node(-gap)] : [Money.node(gap)])),
    tt.unrated ? h('p', { class: 'note', id: 'bud-rates-partial', role: 'status', text: t('rt.partial', { count: tt.unrated }) }) : null,
    h('div', { class: 'table-scroll' }, h('table', { class: 'manage', id: 'bud-rates-table' },
      h('caption', { class: 'sr-only', text: t('rt.tab') }),
      h('thead', {}, h('tr', {}, [t('rt.colRes'), t('rt.colProfile'), t('rt.colPd'), t('rt.colRate'), t('rt.colCost'), t('rt.colEst')].map(x => h('th', { scope: 'col', text: x })))),
      h('tbody', {}, rows),
      h('tfoot', {}, h('tr', {}, h('th', { scope: 'row', text: t('bud.sum') }), h('td'), h('td', { class: 'num', text: pdText(tt.pd) }), h('td'), rateCostCell(tt), amountCell(tt.est))))),
    h('p', { class: 'hint', text: t('rt.estNote') })));
}

/* Valeur acquise (EF-131 et suivantes) : indicateurs à la date du jour, diagramme CPI / SPI, prévisions à terminaison,
 * points de situation. Un indice qui ne se calcule pas s'affiche « non calculable » avec sa raison, jamais 0. */
const LIGHT_MARK = { green: '●', orange: '▲', red: '■', none: '○' }; // forme + texte : la couleur ne porte jamais seule le sens

/**
 * Indice avec deux décimales, ou « non calculable ».
 * Appelle : I18n.number(), t()
 * Appelée par : cpiSpiDiagram(), paintEvm()
 */
function ratioText(r) {
  return r.hundredths == null ? t('evm.na') : I18n.number(r.hundredths / 100, 2);
}

/**
 * Tuile d'un indicateur de valeur acquise, avec son voyant en forme et en texte.
 * Appelle : h(), t()
 * Appelée par : paintEvm()
 */
function evmTile(label, node, r) {
  const dd = h('dd', {}, node);
  const tileEl = h('div', { class: 'tile' }, h('dt', { text: label }), dd);
  if (r && r.light) {
    tileEl.classList.add('light-' + r.light);
    dd.append(h('span', { class: 'light-tag' }, ' ' + LIGHT_MARK[r.light] + ' ' + t('evm.light.' + r.light)));
    if (r.reason) dd.append(h('span', { class: 'hint block', text: t('evm.na.' + r.reason) }));
  }
  return tileEl;
}

/**
 * Diagramme plaçant le projet selon ses indices de coût et de délai.
 * Appelle : I18n.number(), ratioText(), svg(), t()
 * Appelée par : paintEvm()
 */
function cpiSpiDiagram(res) {
  // Marge haute de 30 : le titre « SPI » se place au-dessus de la graduation « 2,0 », sans la chevaucher.
  const W = 360, H = 300, m = { l: 44, r: 16, t: 30, b: 38 }, MAX = 2;
  const px = v => m.l + (Math.min(Math.max(v, 0), MAX) / MAX) * (W - m.l - m.r);
  const py = v => H - m.b - (Math.min(Math.max(v, 0), MAX) / MAX) * (H - m.t - m.b);
  const ok = res.cpi.value != null && res.spi.value != null;
  const desc = ok ? t('evm.diagramDesc', { cpi: ratioText(res.cpi), spi: ratioText(res.spi) }) : t('evm.diagramNone');
  const c = svg('svg', { viewBox: `0 0 ${W} ${H}`, class: 'cpispi', role: 'img', 'aria-labelledby': 'evmd-title evmd-desc', id: 'evm-diagram' });
  c.append(svg('title', { id: 'evmd-title', text: t('evm.diagram') }), svg('desc', { id: 'evmd-desc', text: desc }));
  c.append(svg('rect', { x: px(1), y: m.t, width: px(MAX) - px(1), height: py(1) - m.t, class: 'zone ok' }));
  for (const v of [0, 0.5, 1, 1.5, 2]) {
    c.append(svg('line', { x1: m.l, x2: W - m.r, y1: py(v), y2: py(v), class: 'grid' }), svg('line', { x1: px(v), x2: px(v), y1: m.t, y2: H - m.b, class: 'grid' }),
      svg('text', { x: m.l - 6, y: py(v) + 4, class: 'axis', 'text-anchor': 'end', text: I18n.number(v, 1) }),
      svg('text', { x: px(v), y: H - m.b + 16, class: 'axis', 'text-anchor': 'middle', text: I18n.number(v, 1) }));
  }
  c.append(svg('text', { x: (m.l + W - m.r) / 2, y: H - 6, class: 'axis', 'text-anchor': 'middle', text: t('evm.axisCpi') }),
    svg('text', { x: m.l - 6, y: m.t - 12, class: 'axis', 'text-anchor': 'end', text: t('evm.axisSpi') }));
  for (const p of App.project.statusPoints) if (p.cpi != null && p.spi != null) c.append(svg('circle', { cx: px(p.cpi / 100), cy: py(p.spi / 100), r: 3.5, class: 'pt' }));
  if (ok) c.append(svg('circle', { cx: px(res.cpi.value), cy: py(res.spi.value), r: 6, class: 'now' }));
  return c;
}

/**
 * Remplit la section « Valeur acquise ».
 * Appelle : cpiSpiDiagram(), Dates.parse(), Dates.todayDn(), Evm.compute(), evmTile(), h(), I18n.date(),
 *   I18n.number(), Money.node(), ratioText(), t()
 * Appelée par : paintBudget()
 */
function paintEvm(panel) {
  const P = App.project, today = Dates.todayDn();
  const res = Evm.compute(P, App.sched, today);
  const money = v => Money.node(v); // le signe fait partie du montant : masqué avec lui
  const ratioNode = r => h('span', { class: 'money', text: ratioText(r) });
  const sec = h('section', { class: 'dash-section', id: 'evm', aria: { labelledby: 'evm-h' } },
    h('h3', { id: 'evm-h', text: t('evm.title') }),
    h('p', { class: 'hint', id: 'evm-ref', text: res.ref ? t('evm.refBaseline', { name: res.ref.name }) : t('evm.refPlan') }),
    h('p', { class: 'hint', text: t('evm.asOf', { date: I18n.date(today) }) }));
  if (res.added.length || res.removed.length) sec.append(h('p', { class: 'note', id: 'evm-scope', text: t('evm.scope', { added: res.added.length, removed: res.removed.length }) }));
  sec.append(h('dl', { class: 'tiles amounts', id: 'evm-tiles' },
    evmTile(t('evm.pv'), Money.node(res.pv)), evmTile(t('evm.ev'), Money.node(res.ev)), evmTile(t('evm.ac'), Money.node(res.ac)),
    evmTile(t('evm.cv'), money(res.cv)), evmTile(t('evm.sv'), money(res.sv)),
    evmTile(t('evm.cpi'), ratioNode(res.cpi), res.cpi), evmTile(t('evm.spi'), ratioNode(res.spi), res.spi)),
    h('p', { class: 'hint', text: t('evm.pvNote') }));

  // Prévisions à terminaison : trois hypothèses, jamais une seule présentée comme la vérité.
  const eacRow = (key, e) => h('tr', {}, h('th', { scope: 'row', text: t(key) }),
    h('td', { class: 'num' }, e.cents == null ? h('span', { text: t('evm.na') + ' (' + t('evm.na.' + e.reason) + ')' }) : Money.node(e.cents)),
    h('td', { class: 'num' }, e.cents == null ? '' : money(e.vac)));
  sec.append(h('h4', { text: t('evm.eac') }), h('div', { class: 'table-scroll' }, h('table', { class: 'manage', id: 'evm-eac' },
    h('thead', {}, h('tr', {}, [t('evm.eacMethod'), t('evm.eacValue'), t('evm.vac')].map(x => h('th', { scope: 'col', text: x })))),
    h('tbody', {}, eacRow('evm.eac1', res.eac.byCpi), eacRow('evm.eac2', res.eac.byEtc), eacRow('evm.eac3', res.eac.byEv)))),
    h('p', { class: 'hint', text: t('evm.endNote') }));

  sec.append(h('h4', { text: t('evm.diagram') }), cpiSpiDiagram(res));

  // Points de situation : photo enregistrée sur geste explicite (RG-51), 60 au plus.
  const pts = P.statusPoints;
  const cell = v => h('td', { class: 'num', text: v == null ? t('evm.pointNoRatio') : I18n.number(v / 100, 2) });
  sec.append(h('h4', { text: t('evm.points') }), h('p', { class: 'hint', text: t('evm.pointsHint') }),
    pts.length ? h('div', { class: 'table-scroll' }, h('table', { class: 'manage', id: 'evm-points' },
      h('thead', {}, h('tr', {}, [t('evm.colDate'), t('evm.colLabel'), t('evm.colRef'), t('evm.colCpi'), t('evm.colSpi'), ''].map(x => h('th', { scope: 'col', text: x })))),
      h('tbody', {}, pts.map(p => h('tr', {}, h('td', { text: I18n.date(Dates.parse(p.date)) }), h('td', { text: p.label }), h('td', { text: p.ref }), cell(p.cpi), cell(p.spi),
        h('td', {}, h('button', { type: 'button', class: 'danger', data: { click: 'evmPointDelete', arg: p.id } }, t('evm.pointDelete', { date: I18n.date(Dates.parse(p.date)) }))))))))
      : h('p', { class: 'hint', text: t('evm.pointsNone') }),
    h('div', { class: 'field' }, h('label', { for: 'evm-label', text: t('evm.pointLabel') }), h('input', { type: 'text', id: 'evm-label', maxlength: 100 })),
    h('button', { type: 'button', id: 'evm-add', data: { click: 'evmPointAdd' } }, t('evm.pointAdd')));
  panel.append(sec);
  return res; // réutilisé par paintEvmCurves() : un seul calcul de la valeur acquise par affichage
}

/**
 * Courbes PV / EV / AC dans le temps (EF-151, RG-59), sous la valeur acquise. La PV est continue ; EV et AC ne sont
 * tracées qu'aux mesures (points de situation avec montants, aujourd'hui), marquées d'un rond et d'un carré et reliées.
 * Sans baseline de référence ou sans budget dans celle-ci, la section dit pourquoi rien n'est tracé (jamais une courbe
 * à 0). Identifiants propres (« evc- ») : la courbe des coûts du même onglet garde les siens.
 * Appelle : amountCell(), costScale(), curveLegend(), curveTable(), Dates.todayDn(), Evm.curves(), h(), I18n.date(),
 *   Money.text(), moneyAxis(), sCurveChart(), t()
 * Appelée par : paintBudget()
 */
function paintEvmCurves(panel, now) {
  const today = Dates.todayDn();
  const c = Evm.curves(App.project, App.sched, today, Dash.unit, now);
  const sec = h('section', { class: 'dash-section', id: 'evc', aria: { labelledby: 'evc-h' } },
    h('h3', { id: 'evc-h', text: t('evc.title') }), h('p', { class: 'hint', text: t('evc.intro') }));
  panel.append(sec);
  if (c.reason) {
    sec.append(h('p', { class: 'note', id: 'evc-none', text: t('evc.none.' + c.reason, { name: c.ref ? c.ref.name : '' }) }));
    return;
  }
  sec.append(h('p', { class: 'hint', id: 'evc-ref', text: t('evm.refBaseline', { name: c.ref.name }) }));
  const series = [
    { name: t('evm.pv'), vals: c.pv, cls: 'pv', legend: t('evc.legPv') },
    { name: t('evm.ev'), vals: c.ev, cls: 'ev', mark: 'circle', legend: t('evc.legEv') },
    { name: t('evm.ac'), vals: c.ac, cls: 'ac', mark: 'square', legend: t('evc.legAc') },
  ];
  const at = c.marks.findIndex(mk => mk && mk.today); // période d'aujourd'hui : dernière mesure de EV et AC
  const opts = {
    ...moneyAxis(costScale([...c.pv, ...c.ev, ...c.ac])), id: 'evc', series: () => series, title: 'evc.title',
    desc: () => t('evc.desc', { bac: Money.text(c.pv[c.pv.length - 1]), ev: Money.text(c.ev[at]), ac: Money.text(c.ac[at]) }),
  };
  const unit = h('fieldset', { class: 'inline' }, h('legend', { text: t('dash.unit') }),
    ['week', 'month'].map(u => h('span', {}, h('input', { type: 'radio', name: 'evc-unit', id: 'evc-' + u, value: u, checked: Dash.unit === u, data: { change: 'dashUnit' } }),
      h('label', { for: 'evc-' + u, text: ' ' + t('dash.' + u) }))));
  const toggle = h('button', { type: 'button', data: { click: 'dashEvcValues' }, aria: { expanded: String(Dash.showEvcValues), controls: 'evc-values', describedby: 'evc-h' } },
    t(Dash.showEvcValues ? 'dash.hideValues' : 'dash.showValues'));
  const measure = k => {
    const mk = c.marks[k];
    return h('td', { text: !mk ? '—' : mk.today ? t('evc.today') : I18n.date(mk.dn) + (mk.label ? ' — ' + mk.label : '') });
  };
  sec.append(h('div', { class: 'row' }, unit, toggle), curveLegend(series), sCurveChart(c, opts),
    h('p', { class: 'hint', text: t('evc.acNote') }),
    c.skipped ? h('p', { class: 'note', id: 'evc-skipped', text: t('evc.skipped', { count: c.skipped }) }) : null,
    Dash.showEvcValues ? curveTable(c, { cell: amountCell, id: 'evc-values', caption: 'evc.valuesCaption', series, extra: { head: t('evc.measure'), cell: measure } }) : null);
}

/**
 * Montre ou cache le tableau de valeurs des courbes PV / EV / AC.
 * Appelle : repaintDashboard()
 * Appelée par : l'événement « dashEvcValues » (table ACTIONS)
 */
action('dashEvcValues', () => { Dash.showEvcValues = !Dash.showEvcValues; repaintDashboard('[data-click="dashEvcValues"]'); });

/**
 * Enregistre un point de situation au jour courant.
 * Appelle : $(), announce(), commit(), Dates.parse(), Dates.todayDn(), Dialog.message(), Evm.compute(), Evm.point(),
 *   I18n.date(), repaintDashboard(), t()
 * Appelée par : l'événement « evmPointAdd » (table ACTIONS)
 */
action('evmPointAdd', () => {
  const P = App.project;
  if (P.statusPoints.length >= Model.LIMITS.statusPoints) { Dialog.message(t('evm.points'), t('evm.pointLimit', { max: Model.LIMITS.statusPoints })); return; }
  const res = Evm.compute(P, App.sched, Dates.todayDn());
  const label = $('evm-label') ? $('evm-label').value : '';
  let n = 1; while (P.statusPoints.some(x => x.id === 'S' + n)) n++;
  const pt = { id: 'S' + n, ...Evm.point(res, label) };
  commit(pr => pr.statusPoints.push(pt));
  announce(t('evm.pointDone', { date: I18n.date(Dates.parse(pt.date)) }));
  repaintDashboard('#evm-add');
});

/**
 * Supprime un point de situation.
 * Appelle : commit(), repaintDashboard()
 * Appelée par : l'événement « evmPointDelete » (table ACTIONS)
 */
action('evmPointDelete', id => {
  if (!App.project.statusPoints.some(x => x.id === id)) return;
  commit(pr => { pr.statusPoints = pr.statusPoints.filter(x => x.id !== id); });
  repaintDashboard('#evm-add');
});
