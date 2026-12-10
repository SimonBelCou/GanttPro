/* Fiche de ressource (EF-26, EF-71) : avatar, rôle, capacité, absences, tâches et charge. */

/**
 * Initiales d'un nom (deux au plus), pour la pastille de la ressource.
 * Appelle : aucune
 * Appelée par : paintResourceSheet()
 */
const initials = name => name.split(/[\s'-]+/).filter(Boolean).slice(0, 2).map(w => w[0].toUpperCase()).join('') || '?';

/**
 * Cellule « Coût prévu » d'une affectation (RG-57) : aucun jour avec taux, « sans taux » seul (jamais un 0 sans
 * explication, CLAUDE.md §11, même condition que la fiche de tâche) ; coût partiel, le montant suivi de « (sans taux) ».
 * Appelle : h(), Money.node(), t()
 * Appelée par : paintResourceSheet()
 */
function costCell(ac) {
  if (ac.unrated && !ac.cents) return h('td', { class: 'num hint', text: t('rt.noRate') });
  return h('td', { class: 'num' }, Money.node(ac.cents || 0), ac.unrated ? h('span', { class: 'hint', text: ` (${t('rt.noRate')})` }) : null);
}

/**
 * Remplit la fiche d'une ressource, puis place le focus sur l'élément focusSel.
 * Appelle : 16 fonctions
 * Appelée par : action « rsAbsAdd », action « rsAbsRemove », action « rsCapacity », refreshRateViews(),
 *   resourceSheet()
 */
function paintResourceSheet(body, id, focusSel) {
  clear(body);
  const r = resById(id);
  if (!r) return;
  const color = safeColor(r.color);
  const av = h('span', { class: 'avatar', aria: { hidden: 'true' }, text: initials(r.name) });
  av.style.setProperty('background', color); av.style.setProperty('color', inkOn(color));
  body.append(h('div', { class: 'res-head' }, av, h('div', {}, h('strong', { text: r.name }), r.role ? h('div', { class: 'hint', text: r.role }) : null)));
  body.append(h('p', { class: 'field-error', id: 'rs-err', role: 'alert', hidden: true }));
  body.append(h('div', { class: 'field' }, h('label', { for: 'rs-cap', text: t('res.capacity') }),
    h('input', { type: 'number', id: 'rs-cap', min: 1, max: 100, step: 1, inputmode: 'numeric', value: r.capacity, data: { change: 'rsCapacity', arg: id }, aria: { describedby: 'rs-err' } })));

  // Étape C : coût de chacune de ses tâches, seulement si le projet utilise des profils ou des taux (EF-147).
  const tasks = App.project.tasks.filter(x => x.assign.some(a => a.res === id));
  const costs = Rates.inUse(App.project) && App.sched ? Rates.ofResource(App.project, App.sched, id) : null;
  if (costs) {
    const all = [...costs.values()];
    body.append(resourceCostSection(r, { cents: all.reduce((s, c) => s + (c.cents || 0), 0), unrated: all.filter(c => c.unrated).length }));
  }

  const abs = [...r.absences].map((a, i) => ({ ...a, i })).sort((a, b) => (a.start < b.start ? -1 : a.start > b.start ? 1 : 0));
  const absBox = h('fieldset', { class: 'sub' }, h('legend', { text: t('rs.absences') }));
  if (!abs.length) absBox.append(h('p', { class: 'hint', text: t('cal.none') }));
  else absBox.append(h('ul', { class: 'rows' }, abs.map(a => {
    const what = a.start === a.end ? I18n.date(Dates.parse(a.start)) : t('cal.range', { from: I18n.date(Dates.parse(a.start)), to: I18n.date(Dates.parse(a.end)) });
    return h('li', {}, h('span', { class: 'who', text: what + (a.label ? ` — ${a.label}` : '') }),
      h('button', { type: 'button', class: 'icon', data: { click: 'rsAbsRemove', arg: `${id}:${a.i}` }, aria: { label: t('f.remove', { name: what }) } }, '✕'));
  })));
  absBox.append(h('div', { class: 'add-row' },
    h('label', { for: 'rs-from', text: t('cal.from') }), h('input', { type: 'date', id: 'rs-from', min: '1970-01-01', max: '2199-12-31' }),
    h('label', { for: 'rs-to', text: t('cal.to') }), h('input', { type: 'date', id: 'rs-to', min: '1970-01-01', max: '2199-12-31' }),
    h('label', { for: 'rs-label', text: t('cal.label') }), h('input', { type: 'text', id: 'rs-label', maxlength: 100 }),
    h('button', { type: 'button', data: { click: 'rsAbsAdd', arg: id } }, t('rs.addAbsence'))));
  body.append(absBox);

  let load = 0;
  const rows = tasks.map(x => {
    const a = x.assign.find(z => z.res === id), sr = App.sched && App.sched.tasks.get(x.id);
    load += x.dur * a.units / 100;
    const ac = costs && costs.get(x.id);
    return h('tr', {}, h('td', { class: 'id', text: x.id }), h('td', { text: x.name }), h('td', { text: `${a.units} %` }),
      h('td', { text: sr ? I18n.shortDate(sr.startDn) : '' }), h('td', { text: sr ? I18n.shortDate(sr.endDn) : '' }),
      ac ? h('td', { class: 'num', text: pdText(ac.pd) }) : null,
      ac ? costCell(ac) : null);
  });
  body.append(h('h3', { text: t('rs.tasks', { count: tasks.length }) }),
    h('p', { text: t('rs.load', { load: I18n.number(load, load % 1 ? 1 : 0) }) }));
  // Pas de tableau sans tâche : l'append natif écrirait « null » en texte (contrairement à h(), qui ignore null).
  if (tasks.length) body.append(h('table', { class: 'manage' }, h('thead', {}, h('tr', {}, [t('col.id'), t('col.name'), t('rs.units'), t('dash.pStart'), t('dash.pEnd'), ...(costs ? [t('rs.pd'), t('rs.cost')] : [])].map(x => h('th', { scope: 'col', text: x })))), h('tbody', {}, rows)));
  const el = focusSel && body.querySelector(focusSel);
  if (el) el.focus();
}

/**
 * Ouvre la fiche d'une ressource ; elle se ferme si la ressource disparaît.
 * Appelle : Dialog.open(), h(), paintResourceSheet(), resById(), resourcesWindow(), t()
 * Appelée par : action « openResourceSheet », action « rsAbsAdd », action « rsAbsRemove », action « rsCapacity »,
 *   refreshRateViews()
 */
function resourceSheet(id) {
  const r = resById(id);
  if (!r) return Promise.resolve();
  const body = h('div', { id: 'rs-win' });
  resourceSheet.body = body; resourceSheet.id = id;
  paintResourceSheet(body, id);
  // Vivante : après une annulation, la fiche se redessine, ou se ferme si la ressource n'existe plus.
  return Dialog.open({ title: t('rs.title', { name: r.name }), body: [body], size: 'wide', live: () => { if (!resById(id)) return false; paintResourceSheet(body, id); }, actions: [{ label: t('dlg.close'), value: 'close', kind: 'primary' }] })
    .then(() => { resourceSheet.body = null; if (resourcesWindow.paint) resourcesWindow.paint(); });
}

/**
 * Affiche et annonce une erreur dans la fiche, en plaçant le focus sur le champ fautif.
 * Appelle : $(), announce()
 * Appelée par : action « rsAbsAdd », action « rsCapacity »
 */
function rsError(msg, focusId) { const e = $('rs-err'); e.textContent = msg; e.hidden = false; announce(msg); if (focusId) $(focusId).focus(); }

/**
 * Ouvre la fiche d'une ressource.
 * Appelle : resourceSheet()
 * Appelée par : l'événement « openResourceSheet » (table ACTIONS)
 */
action('openResourceSheet', id => resourceSheet(id));
/**
 * Change la capacité d'une ressource ; refus si une tâche l'emploie déjà davantage.
 * Appelle : commit(), paintResourceSheet(), resourceSheet(), rsError(), t()
 * Appelée par : l'événement « rsCapacity » (table ACTIONS)
 */
action('rsCapacity', (id, el) => {
  const n = Number(el.value);
  if (!Number.isInteger(n) || n < 1 || n > 100) return rsError(t('err.int', { field: t('res.capacity'), min: 1, max: 100 }), 'rs-cap');
  const over = App.project.tasks.find(x => x.assign.some(a => a.res === id && a.units > n));
  if (over) return rsError(t('rs.capTooLow', { task: `${over.id} ${over.name}`, units: over.assign.find(a => a.res === id).units }), 'rs-cap');
  commit(p => { p.resources.find(x => x.id === id).capacity = n; });
  paintResourceSheet(resourceSheet.body, id, '#rs-cap');
});
/**
 * Ajoute une absence à la ressource, après contrôle des dates.
 * Appelle : $(), announce(), clone(), commit(), Dates.parse(), Journal.calc(), paintResourceSheet(), resById(),
 *   resourceSheet(), rsError(), Schedule.compute(), t()
 * Appelée par : l'événement « rsAbsAdd » (table ACTIONS)
 */
action('rsAbsAdd', id => {
  const from = $('rs-from').value, to = $('rs-to').value || from, label = $('rs-label').value.trim().slice(0, 100);
  if (Dates.parse(from) == null || Dates.parse(to) == null) return rsError(t('err.date', { field: t('cal.from') }), 'rs-from');
  if (to < from) return rsError(t('rs.order'), 'rs-to');
  const r = resById(id);
  if (r.absences.length >= Model.LIMITS.absences) return rsError(t('err.limit', { max: Model.LIMITS.absences, what: t('rs.absences').toLowerCase() }));
  const trial = clone(App.project);
  trial.resources.find(x => x.id === id).absences.push({ start: from, end: to, label });
  try { Schedule.compute(trial); } catch (e) { Journal.calc(e, 'resources'); return rsError(t('calc.error')); }
  commit(p => { p.resources.find(x => x.id === id).absences.push({ start: from, end: to, label }); });
  announce(t('rs.absAdded', { name: r.name }));
  paintResourceSheet(resourceSheet.body, id, '#rs-from');
});
/**
 * Supprime une absence.
 * Appelle : commit(), paintResourceSheet(), resourceSheet()
 * Appelée par : l'événement « rsAbsRemove » (table ACTIONS)
 */
action('rsAbsRemove', arg => {
  const [id, i] = arg.split(':');
  commit(p => { p.resources.find(x => x.id === id).absences.splice(Number(i), 1); });
  paintResourceSheet(resourceSheet.body, id, '#rs-from');
});
