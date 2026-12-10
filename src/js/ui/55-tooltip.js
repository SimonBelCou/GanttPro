/*
 * Infobulle des barres (EF-23) : au survol ET au focus clavier ; Échap la ferme.
 * Contenu en texte seul (textContent) ; position par le CSSOM. Les mêmes informations sont dans
 * le nom accessible de la barre et dans le panneau d'édition.
 *
 * Appelle : App, Budget, Dates, I18n, Metrics, Money
 * Appelée par : 50-render.js, 99-main.js
 */
const Tooltip = (() => {
  let current = null;

  /**
   * Lignes de l'infobulle d'une tâche ; liste vide sans planning calculé.
   * Appelle : baselineTexts(), Dates.parse(), Dates.todayDn(), depsText(), durText(), I18n.date(), Metrics.pctOf(),
   *   Metrics.status(), resText(), shiftText(), t()
   * Appelée par : Tooltip.show()
   */
  function lines(task) {
    const s = App.sched, r = s && s.tasks.get(task.id);
    if (!r || r.empty) return [];
    const out = [`${task.id} — ${task.name}`];
    out.push(`${t('tip.planned')} : ${I18n.date(r.startDn)} → ${I18n.date(r.endDn)} (${durText(task, r)})`);
    if (task.realStart || task.realEnd) out.push(`${t('tip.real')} : ${task.realStart ? I18n.date(Dates.parse(task.realStart)) : '…'} → ${task.realEnd ? I18n.date(Dates.parse(task.realEnd)) : '…'}`);
    const st = Metrics.status(task, s, Dates.todayDn());
    out.push(`${t('f.pct')} : ${Metrics.pctOf(task, s)} % — ${st ? t('status.' + st) : ''}`);
    if (task.deps.length) out.push(`${t('f.deps')} : ${depsText(task)}`);
    if (task.type === 'task') out.push(`${t('col.res')} : ${resText(task) || t('list.noRes')}`);
    if (r.shift) out.push(shiftText(r));
    if (task.type !== 'summary') out.push(`${t('tip.slack')} : ${r.slack}${r.critical ? ' — ' + t('list.critical') : ''}`);
    for (const b of baselineTexts(task.id)) out.push(b);
    if (task.notes) out.push(`${t('f.notes')} : ${task.notes.length > 120 ? task.notes.slice(0, 120) + '…' : task.notes}`);
    if (task.tags.length) out.push(`${t('view.f.tag')} : ${task.tags.join(', ')}`);
    return out;
  }

  /**
   * Affiche l'infobulle d'une barre du Gantt.
   * Appelle : $(), Budget.amounts(), Budget.hasAmounts(), clear(), h(), Money.node(), t(), taskById(),
   *   Tooltip.lines()
   * Appelée par : Tooltip.init()
   */
  function show(el) {
    const task = taskById(el.dataset.arg);
    if (!task) return;
    const tip = $('tooltip');
    clear(tip);
    for (const l of lines(task)) tip.append(h('div', { text: l }));
    // Budget et coût réel en entier (EF-125 : masqués à l'écran quand le masquage est actif).
    if (task.type !== 'milestone' && Budget.hasAmounts(App.project)) {
      const a = Budget.amounts(App.project).get(task.id) || { budget: 0, actual: 0 };
      tip.append(h('div', {}, `${t('col.money')} : `, Money.node(a.budget), ' / ', Money.node(a.actual)));
    }
    tip.hidden = false;
    const r = el.getBoundingClientRect();
    const w = tip.offsetWidth, hgt = tip.offsetHeight;
    const left = Math.max(8, Math.min(window.innerWidth - w - 8, r.left));
    const top = r.bottom + 8 + hgt > window.innerHeight ? r.top - hgt - 8 : r.bottom + 8;
    tip.style.setProperty('left', left + 'px');
    tip.style.setProperty('top', Math.max(8, top) + 'px');
    el.setAttribute('aria-describedby', 'tooltip');
    current = el;
  }
  /**
   * Affiche une infobulle de texte simple près d'un élément.
   * Appelle : $(), clear(), h()
   * Appelée par : Tooltip.init()
   */
  function showText(el, list) {
    const tip = $('tooltip');
    clear(tip);
    for (const l of list) tip.append(h('div', { text: l }));
    tip.hidden = false;
    const r = el.getBoundingClientRect();
    tip.style.setProperty('left', Math.max(8, Math.min(window.innerWidth - tip.offsetWidth - 8, r.left)) + 'px');
    tip.style.setProperty('top', (r.bottom + 6) + 'px');
    current = el;
  }
  /**
   * Cache l'infobulle.
   * Appelle : $()
   * Appelée par : renderAll(), Tooltip.init()
   */
  function hide() {
    $('tooltip').hidden = true;
    if (current) current.removeAttribute('aria-describedby');
    current = null;
  }
  /**
   * Barre, jalon ou récapitulative du Gantt visé par un événement.
   * Appelle : aucune
   * Appelée par : Tooltip.init()
   */
  const target = ev => ev.target.closest && ev.target.closest('#gantt .bar, #gantt .ms[data-arg], #gantt .sbar');

  /**
   * Installe l'infobulle du Gantt, au survol et au focus.
   * Appelle : Tooltip.hide(), Tooltip.show(), Tooltip.showText(), Tooltip.target()
   * Appelée par : init()
   */
  function init() {
    document.addEventListener('mouseover', ev => { const el = target(ev); if (el && el !== current) show(el); else if (!el && current && !current.contains(document.activeElement)) hide(); });
    document.addEventListener('focusin', ev => {
      const el = target(ev);
      if (el) { show(el); return; }
      const hol = ev.target.closest && ev.target.closest('.g-col.has-holiday');
      if (hol) { showText(hol, [hol.getAttribute('aria-label')]); return; }
      hide();
    });
    document.addEventListener('keydown', ev => { if (ev.key === 'Escape' && current) { hide(); ev.stopPropagation(); } }, true);
  }
  return { init, hide };
})();


/** Raccourcis clavier au survol des boutons (réglage « Afficher les raccourcis au survol », activé par défaut) :
 *  l'infobulle native du navigateur reprend le nom du bouton et son raccourci, d'après aria-keyshortcuts. */
const KEY_NAMES = { Control: 'Ctrl', ArrowRight: '→', ArrowLeft: '←', ArrowUp: '↑', ArrowDown: '↓' };
/**
 * Écrit le raccourci clavier des boutons dans leur infobulle, ou l'enlève selon le réglage.
 * Appelle : I18n.getLang(), Settings.get()
 * Appelée par : openSettings(), render()
 */
function applyShortcutTips() {
  const on = Settings.get('tips') !== 'off';
  for (const el of document.querySelectorAll('[aria-keyshortcuts]')) {
    if (!on) { if (el.dataset.tipSet) { el.removeAttribute('title'); delete el.dataset.tipSet; } continue; }
    const keys = el.getAttribute('aria-keyshortcuts').split(/\+(?=.)/).map(k => (k === 'Escape' ? (I18n.getLang() === 'fr' ? 'Échap' : 'Esc') : KEY_NAMES[k] || k)).join(' + ');
    const label = el.labels && el.labels[0];
    const name = (el.getAttribute('aria-label') || (label && label.textContent) || el.textContent || '').trim();
    el.setAttribute('title', `${name} (${keys})`);
    el.dataset.tipSet = '1';
  }
}
