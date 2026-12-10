/* Rapport d'état (EF-88, RG-28) : aperçu, choix des blocs, note, impression ou PDF, texte brut.
 * Le voyant est toujours écrit en toutes lettres (jamais la couleur seule, EX-03). */
const Report = { amounts: false, blocks: { kpis: true, curve: true, budget: true, late: true, soon: true, milestones: true, critical: true, alerts: true, baseline: true, note: true }, baseline: '' };
const REPORT_BLOCKS = ['kpis', 'curve', 'budget', 'late', 'soon', 'milestones', 'critical', 'alerts', 'baseline', 'note'];

/**
 * Données du rapport au jour courant, avec la baseline de comparaison choisie.
 * Appelle : Dates.todayDn(), Metrics.report()
 * Appelée par : reportArticle(), reportSections()
 */
function reportData() {
  const today = Dates.todayDn();
  const bl = App.project.baselines.find(b => b.id === Report.baseline) || null;
  return { today, bl, r: Metrics.report(App.project, App.sched, today, bl) };
}
/**
 * Identifiant et nom d'une tâche, ou l'identifiant seul si elle n'existe plus.
 * Appelle : taskById()
 * Appelée par : reportSections()
 */
const taskLabel = id => { const x = taskById(id); return x ? `${id} ${x.name}` : id; };

/** Contenu du rapport sous forme de sections {title, lines[]} : sert à l'aperçu ET au texte brut. */
/**
 * Une ligne du rapport est un texte, ou {label, cents, signed} pour un montant (masquable à l'écran, jamais dans une sortie).
 * Appelle : Money.plain()
 * Appelée par : lineNode(), reportText()
 */
function lineText(l) {
  if (typeof l === 'string') return l;
  return l.label + (l.signed && l.cents > 0 ? '+' : '') + Money.plain(l.cents);
}
/**
 * Ligne du rapport prête à afficher ; un montant y reste masquable à l'écran, mais pas dans une sortie (out).
 * Appelle : lineText(), Money.node()
 * Appelée par : reportArticle()
 */
function lineNode(l, out) {
  if (typeof l === 'string' || out) return lineText(l);
  return [l.label + (l.signed && l.cents > 0 ? '+' : ''), Money.node(l.cents)];
}

/**
 * Contenu du rapport, bloc par bloc, selon les cases cochées. Sert à l'aperçu, à l'impression et au texte copié.
 * Appelle : 13 fonctions
 * Appelée par : reportArticle(), reportText()
 */
function reportSections() {
  const { today, bl, r } = reportData();
  const s = App.sched;
  const out = [];
  const B = Report.blocks;
  out.push({ key: 'head', title: `${App.project.emoji} ${App.project.name}`, lines: [
    t('rep.date', { date: I18n.date(today) }),
    t('rep.light', { light: t('rep.light.' + r.light) }) + (r.drift != null && bl ? ' — ' + t('rep.drift', { name: bl.name, days: r.drift > 0 ? '+' + r.drift : String(r.drift) }) : ''),
  ] });
  if (B.kpis) out.push({ key: 'kpis', title: t('rep.kpis'), lines: [
    t('rep.progress', { real: I18n.number(r.progress), planned: I18n.number(r.planned), gap: (r.gap >= 0 ? '+' : '') + I18n.number(r.gap) }),
    t('rep.counters', { done: r.counters.done, ongoing: r.counters.ongoing, late: r.counters.late, total: r.counters.total }),
    t('rep.end', { date: I18n.date(s.projectEndDn) }),
  ] });
  if (B.curve) out.push({ key: 'curve', title: t('dash.curve'), lines: [], chart: true });
  // Bloc Budget (EF-120) : seulement si « Inclure les montants » est coché (EF-124).
  if (B.budget && Report.amounts) {
    const tot = Budget.totals(App.project), L = (k, c) => ({ label: t(k) + ' : ', cents: c });
    const lines = [L('bud.bac', tot.bac), L('bud.provision', tot.provision), L('bud.total', tot.total), L('bud.actual', tot.actual),
      tot.remaining < 0 ? { label: `${t('bud.remaining')} : ${t('bud.overrun')} `, cents: -tot.remaining } : L('bud.remaining', tot.remaining)];
    if (bl) lines.push({ label: t('rep.bacVar', { name: bl.name, value: '' }), cents: Budget.bacVariation(App.project, bl), signed: true });
    out.push({ key: 'budget', title: t('rep.b.budget'), lines });
  }
  // Valeur acquise (EF-142) : les indices CPI et SPI sont des rapports, lisibles sans montants ; les montants
  // (PV, EV, AC, écarts, EAC) n'y figurent que si « Inclure les montants » est coché (EF-124). Le bloc paraît aussi pour
  // un projet qui n'a plus que des points de situation (relu après un export sans montants) : il donne alors ce qui se
  // calcule, les CPI et SPI des points, comme l'onglet Budget (A.8 ligne 16, décision X2 du 3 novembre 2026).
  const pts = App.project.statusPoints;
  if (B.budget && (Budget.hasAmounts(App.project) || pts.length)) {
    const e = Evm.compute(App.project, App.sched, today);
    const idx = (k, r) => `${t(k)} : ${r.hundredths == null ? t('evm.na') + ' (' + t('evm.na.' + r.reason) + ')' : I18n.number(r.hundredths / 100, 2) + ' ' + LIGHT_MARK[r.light] + ' ' + t('evm.light.' + r.light)}`;
    const lines = [e.ref ? t('evm.refBaseline', { name: e.ref.name }) : t('evm.refPlan'), idx('evm.cpi', e.cpi), idx('evm.spi', e.spi)];
    if (Report.amounts) {
      const L = (k, c, signed) => ({ label: t(k) + ' : ', cents: c, signed });
      lines.push(L('evm.pv', e.pv), L('evm.ev', e.ev), L('evm.ac', e.ac), L('evm.cv', e.cv, true), L('evm.sv', e.sv, true));
      if (e.eac.byCpi.cents != null) lines.push(L('evm.eac1', e.eac.byCpi.cents));
    }
    if (pts.length) {
      const r2 = v => (v == null ? t('evm.pointNoRatio') : I18n.number(v / 100, 2));
      lines.push(t('rep.evmPoints'), ...pts.map(p => t('rep.evmPoint', { date: I18n.date(Dates.parse(p.date)), label: p.label ? ' — ' + p.label : '', cpi: r2(p.cpi), spi: r2(p.spi) })));
    }
    out.push({ key: 'evm', title: t('evm.title'), lines });
  }
  if (B.late) out.push({ key: 'late', title: t('rep.late'), lines: r.late.length ? r.late.map(x => `${taskLabel(x.id)} — ${t('dash.dev')} ${signed(x.dev)}`) : [t('rep.none')] });
  if (B.soon) out.push({ key: 'soon', title: t('rep.soon'), lines: r.soon.length ? r.soon.map(id => `${I18n.shortDate(s.tasks.get(id).startDn)} — ${taskLabel(id)}`) : [t('rep.none')] });
  if (B.milestones) out.push({ key: 'milestones', title: t('rep.milestones'), lines: [
    ...r.msPast.map(id => `✓ ${I18n.shortDate(s.tasks.get(id).startDn)} — ${taskLabel(id)} (${t('status.done')})`),
    ...r.msNext.map(id => `◇ ${I18n.shortDate(s.tasks.get(id).startDn)} — ${taskLabel(id)}`),
  ].concat(r.msPast.length || r.msNext.length ? [] : [t('rep.none')]) });
  if (B.critical) out.push({ key: 'critical', title: t('kpi.critical'), lines: r.critical.length ? [r.critical.join(' → ')] : [t('rep.none')] });
  if (B.alerts) { const a = alertMessages(); out.push({ key: 'alerts', title: t('alerts.label'), lines: a.length ? a.map(m => '⚠ ' + m.text) : [t('rep.none')] }); }
  if (B.baseline && bl) out.push({ key: 'baseline', title: t('rep.vsBaseline', { name: bl.name }), lines: [t('rep.drift', { name: bl.name, days: r.drift > 0 ? '+' + r.drift : String(r.drift) })] });
  if (B.note && App.project.reportNote) out.push({ key: 'note', title: t('rep.note'), lines: App.project.reportNote.split('\n') });
  return out;
}

/**
 * Rapport mis en page ; out vaut true pour l'impression.
 * Appelle : Dates.todayDn(), h(), lineNode(), Metrics.sCurve(), reportData(), reportSections(), sCurveChart(), t()
 * Appelée par : action « repPrint », paintReport()
 */
function reportArticle(out = false) {
  const art = h('article', { class: 'report-page', id: 'report-preview', aria: { label: t('rep.preview') } });
  const { r } = reportData();
  for (const sec of reportSections()) {
    const el = h('section', { class: 'rep-sec rep-' + sec.key },
      sec.key === 'head' ? h('h3', { class: 'rep-title', text: sec.title }) : h('h4', { text: sec.title }));
    if (sec.key === 'head') el.prepend(h('span', { class: 'voyant ' + r.light, aria: { hidden: 'true' }, text: { red: '■', orange: '▲', green: '●' }[r.light] }));
    if (sec.chart) {
      const curve = Metrics.sCurve(App.project, App.sched, Dates.todayDn(), 'week');
      const c = sCurveChart(curve);
      c.removeAttribute('tabindex');
      el.append(c);
    }
    if (sec.lines.length) el.append(h('ul', {}, sec.lines.map(l => h('li', {}, lineNode(l, out)))));
    art.append(el);
  }
  // Version au pied du rapport (décision V7, EF-153) : un rapport imprimé ou copié dit quelle version l'a établi.
  art.append(h('footer', { class: 'rep-foot hint', text: t('rep.footer', { version: Model.APP_VERSION }) }));
  return art;
}

/**
 * Rapport en texte simple, pour la copie.
 * Appelle : lineText(), reportSections(), t()
 * Appelée par : action « repCopy »
 */
function reportText() {
  return reportSections().map(sec => [sec.key === 'head' ? sec.title.toUpperCase() : `\n${sec.title}`, ...sec.lines.map(l => (sec.key === 'head' ? lineText(l) : `- ${lineText(l)}`))].join('\n')).join('\n')
    + `\n\n${t('rep.footer', { version: Model.APP_VERSION })}`;
}

/**
 * Remplit la fenêtre du rapport (options et aperçu), puis place le focus sur l'élément focusSel.
 * Appelle : clear(), h(), reportArticle(), t()
 * Appelée par : action « repAmounts », action « repBaseline », action « repBlock », action « repNote », action «
 *   toggleMask », reportWindow()
 */
function paintReport(body, focusSel) {
  clear(body);
  const opts = h('div', { class: 'rep-options' },
    h('fieldset', { class: 'sub' }, h('legend', { text: t('rep.blocks') }),
      REPORT_BLOCKS.map(k => h('div', { class: 'check' }, h('input', { type: 'checkbox', id: 'rb-' + k, checked: Report.blocks[k], data: { change: 'repBlock', arg: k } }),
        h('label', { for: 'rb-' + k, text: t('rep.b.' + k) })))),
    h('div', { class: 'field check' }, h('input', { type: 'checkbox', id: 'rep-amounts', checked: Report.amounts, data: { change: 'repAmounts' } }),
      h('label', { for: 'rep-amounts', text: t('out.amounts') }), h('p', { class: 'hint', text: t('out.amountsHint') })),
    h('div', { class: 'field' }, h('label', { for: 'rep-bl', text: t('rep.baseline') }),
      h('select', { id: 'rep-bl', data: { change: 'repBaseline' } }, h('option', { value: '' }, t('dash.noBl')),
        App.project.baselines.map(b => h('option', { value: b.id, selected: Report.baseline === b.id }, b.name)))),
    h('div', { class: 'field' }, h('label', { for: 'rep-note', text: t('rep.note') }),
      h('textarea', { id: 'rep-note', rows: 4, maxlength: 2000, text: App.project.reportNote, data: { change: 'repNote' } })),
    h('div', { class: 'actions' },
      h('button', { type: 'button', class: 'primary', data: { click: 'repPrint' } }, t('rep.print')),
      h('button', { type: 'button', data: { click: 'repCopy' } }, t('rep.copy'))));
  body.append(h('div', { class: 'rep-layout' }, opts, reportArticle()));
  const el = focusSel && body.querySelector(focusSel);
  if (el) el.focus();
}

/**
 * Ouvre le rapport d'état. Sans effet si le planning n'a pas pu être calculé.
 * Appelle : Dialog.open(), h(), paintReport(), t()
 * Appelée par : action « openReport », action « repAmounts », action « repBaseline », action « repBlock », action «
 *   repNote », action « toggleMask »
 */
function reportWindow() {
  if (!App.sched) return;
  if (Report.baseline && !App.project.baselines.some(b => b.id === Report.baseline)) Report.baseline = '';
  Report.amounts = false; // décochée à chaque ouverture (EF-124)
  const body = h('div', { id: 'rep-win' });
  reportWindow.body = body;
  paintReport(body);
  return Dialog.open({ title: t('rep.title'), body: [body], size: 'wide', maskTool: true, live: () => paintReport(body), actions: [{ label: t('dlg.close'), value: 'close' }] }).then(() => { reportWindow.body = null; });
}

/**
 * Impression : le contenu est copié dans #print-area, seul visible à l'impression (EX-26).
 * Appelle : $(), clear(), Dates.todayDn(), I18n.date()
 * Appelée par : action « repPrint », printWindow()
 */
function printNode(node, cls, pageRule) {
  const area = clear($('print-area'));
  area.append(node);
  area.hidden = false;
  document.body.classList.add('printing', cls);
  const sheet = document.styleSheets[0];
  let ruleIndex = -1;
  // Feuille de style via le CSSOM (autorisé par la CSP) ; textes échappés pour une chaîne CSS.
  const cssStr = v => '"' + String(v).replace(/[\\"]/g, '\\$&').replace(/[\n\r]/g, ' ') + '"';
  try {
    ruleIndex = sheet.insertRule(`@page { size: ${pageRule}; margin: 12mm; @top-left { content: ${cssStr(App.project.name)}; } @top-right { content: ${cssStr(I18n.date(Dates.todayDn()))}; } @bottom-right { content: counter(page) " / " counter(pages); } }`, sheet.cssRules.length);
  } catch {
    try { ruleIndex = sheet.insertRule(`@page { size: ${pageRule}; margin: 12mm; }`, sheet.cssRules.length); } catch { ruleIndex = -1; }
  }
  const done = () => {
    document.body.classList.remove('printing', cls);
    area.hidden = true; clear(area);
    if (ruleIndex >= 0) try { sheet.deleteRule(ruleIndex); } catch { /* règle déjà retirée */ }
    window.removeEventListener('afterprint', done);
  };
  window.addEventListener('afterprint', done);
  window.print();
  // Certains navigateurs n'émettent pas afterprint : nettoyage de secours.
  setTimeout(() => { if (document.body.classList.contains('printing')) done(); }, 1500);
}

/**
 * Copie un texte dans le presse-papiers, avec une solution de repli ; renvoie true si la copie a réussi.
 * Appelle : h()
 * Appelée par : action « repCopy »
 */
function copyText(text) {
  const fallback = () => {
    const ta = h('textarea', { class: 'sr-only', aria: { hidden: 'true' } });
    ta.value = text; document.body.append(ta); ta.select();
    let ok; try { ok = document.execCommand('copy'); } catch { ok = false; }
    ta.remove();
    return ok;
  };
  if (navigator.clipboard && navigator.clipboard.writeText) return navigator.clipboard.writeText(text).then(() => true, () => fallback());
  return Promise.resolve(fallback());
}

/**
 * Ouvre le rapport d'état.
 * Appelle : reportWindow()
 * Appelée par : l'événement « openReport » (table ACTIONS)
 */
action('openReport', () => reportWindow());
/**
 * Inclut ou exclut un bloc du rapport.
 * Appelle : paintReport(), reportWindow()
 * Appelée par : l'événement « repBlock » (table ACTIONS)
 */
action('repBlock', (k, el) => { Report.blocks[k] = el.checked; paintReport(reportWindow.body, '#rb-' + k); });
/**
 * Inclut ou exclut les montants du rapport.
 * Appelle : paintReport(), reportWindow()
 * Appelée par : l'événement « repAmounts » (table ACTIONS)
 */
action('repAmounts', (a, el) => { Report.amounts = el.checked; paintReport(reportWindow.body, '#rep-amounts'); });
/**
 * Change la baseline de comparaison du rapport.
 * Appelle : paintReport(), reportWindow()
 * Appelée par : l'événement « repBaseline » (table ACTIONS)
 */
action('repBaseline', (a, el) => { Report.baseline = el.value; paintReport(reportWindow.body, '#rep-bl'); });
/**
 * Enregistre la note du rapport dans le projet.
 * Appelle : commit(), paintReport(), reportWindow()
 * Appelée par : l'événement « repNote » (table ACTIONS)
 */
action('repNote', (a, el) => { const v = el.value.slice(0, 2000); if (v !== App.project.reportNote) commit(p => { p.reportNote = v; }); paintReport(reportWindow.body, '#rep-note'); });
/**
 * Imprime le rapport, en A4 portrait.
 * Appelle : printNode(), reportArticle()
 * Appelée par : l'événement « repPrint » (table ACTIONS)
 */
action('repPrint', () => printNode(reportArticle(true), 'print-report', 'A4 portrait'));
/**
 * Copie le texte du rapport et annonce le résultat.
 * Appelle : announce(), copyText(), reportText(), t(), toast()
 * Appelée par : l'événement « repCopy » (table ACTIONS)
 */
action('repCopy', async () => { const ok = await copyText(reportText()); announce(t(ok ? 'rep.copied' : 'rep.copyFail')); toast(t(ok ? 'rep.copied' : 'rep.copyFail')); });
