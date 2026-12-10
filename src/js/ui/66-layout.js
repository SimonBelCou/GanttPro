/* Mise en page de la vue principale (EF-108 à EF-111, EF-155, EF-157) : séparateur réglable entre la liste et le Gantt,
 * barre réglable entre le planning et la légende, colonnes figées, plein écran du Gantt, légende repliable en plein
 * écran. La légende fixée en bas de la fenêtre est en CSS (10-base.css, « Écran fixe ») ; la barre ne fait que poser une
 * hauteur (--legend-h). Aucun de ces réglages n'est enregistré : ils valent pour la session (stockage local seulement
 * sur geste explicite, SECURITY.md ; mémorisation de la mise en page = option E6, pas encore décidée).
 * Tout se fait aussi au clavier. */
const LIST_MIN = 200, GANTT_MIN = 200, SPLIT_STEP = 20;
// Écran fixe (EF-155) : seule vue où la barre planning / légende est affichée. Même requête que la règle « Écran fixe »
// de 10-base.css : les modifier ensemble.
const FIXED_SCREEN = window.matchMedia('screen and (min-width: 901px) and (min-height: 560px)');
App.listW = null;   // largeur imposée de la liste en px ; null = automatique
App.legendH = null; // hauteur imposée de la légende en px ; null = hauteur de son contenu
App.freeze = 0;     // 0, 1 (identifiant) ou 2 (identifiant et nom)
App.full = false;   // plein écran du Gantt
App.legendOpen = true; // légende dépliée en plein écran (dans la vue normale, elle l'est toujours)

/**
 * Largeurs minimale et maximale de la liste, pour laisser de la place au Gantt.
 * Appelle : $()
 * Appelée par : setListWidth(), updateSplitterValue()
 */
function listBounds() {
  const total = $('planner').clientWidth - 10;
  return { min: LIST_MIN, max: Math.max(LIST_MIN, total - GANTT_MIN) };
}

/**
 * Applique la largeur choisie de la liste.
 * Appelle : $()
 * Appelée par : refreshLayout(), setListWidth()
 */
function applyListWidth() {
  const planner = $('planner');
  if (App.listW == null) planner.style.removeProperty('--list-w'); else planner.style.setProperty('--list-w', App.listW + 'px');
}

/**
 * Valeur annoncée par le séparateur : lue à la demande (focus, geste) pour ne pas forcer la mise en page à chaque rendu.
 * Appelle : $(), listBounds(), t()
 * Appelée par : initLayout(), setFull(), setListWidth()
 */
function updateSplitterValue() {
  const sep = $('splitter');
  const b = listBounds();
  const w = Math.round($('list').getBoundingClientRect().width);
  sep.setAttribute('aria-valuemin', String(b.min));
  sep.setAttribute('aria-valuemax', String(b.max));
  const now = Math.max(b.min, Math.min(b.max, w));
  sep.setAttribute('aria-valuenow', String(now));
  sep.setAttribute('aria-valuetext', t('lay.sizePx', { n: now })); // unité lue par les lecteurs d'écran (WCAG 4.1.2)
}

/**
 * Change la largeur de la liste, bornée ; null revient à l'automatique.
 * Appelle : applyListWidth(), listBounds(), updateSplitterValue()
 * Appelée par : initLayout()
 */
function setListWidth(w) {
  const b = listBounds();
  App.listW = w == null ? null : Math.max(b.min, Math.min(b.max, Math.round(w)));
  applyListWidth();
  updateSplitterValue();
}

/**
 * Fige les premières colonnes de la liste pendant le défilement horizontal.
 * Appelle : $()
 * Appelée par : action « freezeCols », action « resetColumns », applyColWidths(), bindColumnHandles(),
 *   refreshLayout()
 */
function applyFreeze() {
  const table = $('tasks-table');
  table.classList.toggle('frz-1', App.freeze === 1);
  table.classList.toggle('frz-2', App.freeze === 2);
  if (App.freeze === 2) {
    const first = table.querySelector('thead th');
    if (first) table.style.setProperty('--frz-w1', Math.round(first.getBoundingClientRect().width) + 'px');
  } else table.style.removeProperty('--frz-w1');
  $('freeze-cols').value = String(App.freeze);
}

let scrollStopsPending = false;
/**
 * La légende et la liste d'alertes défilent dans leur zone quand elles sont longues (EF-155) : elles ne sont un arrêt
 * de tabulation (défilement au clavier, axe « scrollable-region-focusable ») que si elles débordent vraiment.
 * Différé à l'image suivante : la mesure force une mise en page, trop coûteuse à chaque rendu d'un grand projet (EX-25).
 * Appelle : $()
 * Appelée par : applyLegendState(), initLayout(), refreshLayout(), setLegendHeight()
 */
function scheduleScrollStops() {
  if (scrollStopsPending) return;
  scrollStopsPending = true;
  requestAnimationFrame(() => {
    scrollStopsPending = false;
    for (const id of ['legend-body', 'alerts-list']) {
      const el = $(id);
      // Zone qui ne déborde plus : on ne retire pas l'arrêt de tabulation tant qu'elle a le focus (sinon il partirait sur body).
      if (el.scrollHeight > el.clientHeight + 1) el.setAttribute('tabindex', '0');
      else if (document.activeElement !== el) el.removeAttribute('tabindex');
    }
  });
}

/**
 * À rappeler après chaque rendu ou changement de largeur : recalcule ce qui dépend des tailles réelles.
 * Appelle : applyFreeze(), applyListWidth(), scheduleScrollStops()
 * Appelée par : initLayout(), renderAll(), setFull()
 */
function refreshLayout() {
  scheduleScrollStops();
  applyListWidth();
  applyFreeze();
}

/**
 * Choisit le nombre de colonnes figées.
 * Appelle : applyFreeze()
 * Appelée par : l'événement « freezeCols » (table ACTIONS)
 */
action('freezeCols', (arg, el) => { App.freeze = Number(el.value) || 0; applyFreeze(); });
/**
 * Rétablit les largeurs de colonnes par défaut.
 * Appelle : announce(), applyColWidths(), applyFreeze(), t()
 * Appelée par : l'événement « resetColumns » (table ACTIONS)
 */
action('resetColumns', () => { App.colWidths = {}; applyColWidths(); applyFreeze(); announce(t('lay.colsResetDone')); });

/**
 * Légende repliée seulement en plein écran et sur demande ; dans la vue normale, elle est toujours dépliée.
 * Appelle : $(), scheduleScrollStops()
 * Appelée par : action « toggleLegend », setFull()
 */
function applyLegendState() {
  const open = !App.full || App.legendOpen;
  $('legend-body').hidden = !open;
  $('btn-legend').setAttribute('aria-expanded', String(open));
  scheduleScrollStops();
}
/**
 * Replie ou déplie la légende ; en plein écran seulement.
 * Appelle : applyLegendState()
 * Appelée par : l'événement « toggleLegend » (table ACTIONS)
 */
action('toggleLegend', () => { if (!App.full) return; App.legendOpen = !App.legendOpen; applyLegendState(); });

// Masqués en plein écran (10-base.css) et rendus inertes : rien n'y est atteignable au clavier.
const FULL_LOCKED = ['tabs', 'selbar', 'kpis', 'alerts', 'viewbar'];
let fullScrollY = 0; // position de la page avant le plein écran, rendue à la sortie (petits écrans : la page défile)
/**
 * Passe le Gantt en plein écran ou en revient ; le reste de la page est alors inatteignable au clavier.
 * Appelle : $(), announce(), applyLegendState(), refreshLayout(), t(), updateSplitterValue()
 * Appelée par : action « toggleFull », initLayout()
 */
function setFull(on) {
  if (App.full === on) return;
  App.full = on;
  if (on) fullScrollY = window.scrollY;
  document.body.classList.toggle('planner-full', on);
  for (const id of FULL_LOCKED) $(id).inert = on;
  document.querySelector('header.topbar').inert = on;
  $('full-bar').hidden = !on;
  const btn = $('btn-full');
  btn.setAttribute('aria-pressed', String(on));
  applyLegendState();
  announce(t(on ? 'lay.fullOn' : 'lay.fullOff'));
  refreshLayout();
  updateSplitterValue();
  (on ? $('btn-full-exit') : btn).focus({ preventScroll: !on });
  if (!on) window.scrollTo(0, fullScrollY);
}
/**
 * Bascule le plein écran du Gantt.
 * Appelle : setFull()
 * Appelée par : l'événement « toggleFull » (table ACTIONS)
 */
action('toggleFull', () => setFull(!App.full));

/**
 * Hauteur affichée de la légende, en px entiers.
 * Appelle : $()
 * Appelée par : initLayout(), legendBounds(), updateLegendSplitterValue()
 */
function legendHeight() { return Math.round($('legend').getBoundingClientRect().height); }

/**
 * Bornes de la hauteur de la légende (EF-157) : au moins une ligne (marges, bordures et première entrée, ou le
 * min-height CSS s'il est plus grand) ; au plus ce qui laisse au planning sa hauteur minimale, lue dans le CSS (200 px,
 * « Écran fixe ») pour n'avoir qu'une source. Mesurées à la demande (focus, touche, début d'un glisser), jamais au rendu.
 * Appelle : $(), legendHeight()
 * Appelée par : setLegendHeight(), updateLegendSplitterValue()
 */
function legendBounds() {
  const cs = getComputedStyle($('legend'));
  const px = k => parseFloat(cs[k]) || 0;
  const li = $('legend-body').querySelector('li');
  const line = li ? li.getBoundingClientRect().height : 20;
  const min = Math.ceil(Math.max(px('minHeight'), px('paddingTop') + px('paddingBottom') + px('borderTopWidth') + px('borderBottomWidth') + line));
  const planner = $('planner');
  const room = Math.floor(legendHeight() + planner.getBoundingClientRect().height - (parseFloat(getComputedStyle(planner).minHeight) || 0));
  return { min, max: Math.max(min, room) };
}

/**
 * Valeur annoncée par la barre planning / légende : hauteur de la légende et ses bornes. b (facultatif) : bornes déjà
 * mesurées ; avec une hauteur imposée, la valeur est App.legendH, sans nouvelle mesure.
 * Appelle : $(), legendBounds(), legendHeight(), t()
 * Appelée par : initLayout(), setLegendHeight()
 */
function updateLegendSplitterValue(b) {
  if (!FIXED_SCREEN.matches || App.full) return; // barre masquée : rien à mesurer
  const sep = $('legend-splitter');
  if (!b || !b.min) b = legendBounds(); // appelée aussi comme gestionnaire de focus (b est alors l'événement)
  const now = App.legendH != null ? App.legendH : legendHeight();
  sep.setAttribute('aria-valuemin', String(b.min));
  sep.setAttribute('aria-valuemax', String(b.max));
  const v = Math.max(b.min, Math.min(b.max, now));
  sep.setAttribute('aria-valuenow', String(v));
  sep.setAttribute('aria-valuetext', t('lay.sizePx', { n: v }));
}

/**
 * Pose (ou retire, h = null) la hauteur imposée de la légende, bornée par legendBounds(). Sans effet hors de l'écran
 * fixe et en plein écran, où la barre n'est pas affichée (la légende y suit EF-155).
 * Appelle : $(), legendBounds(), scheduleScrollStops(), updateLegendSplitterValue()
 * Appelée par : initLayout()
 */
function setLegendHeight(h) {
  if (!FIXED_SCREEN.matches || App.full) return; // barre masquée (petit écran, plein écran)
  const leg = $('legend');
  let b = null;
  if (h == null) {
    App.legendH = null;
    leg.classList.remove('legend-sized');
    leg.style.removeProperty('--legend-h');
  } else {
    b = legendBounds(); // une seule mesure : la valeur annoncée reprend ces bornes
    App.legendH = Math.max(b.min, Math.min(b.max, Math.round(h)));
    leg.style.setProperty('--legend-h', App.legendH + 'px');
    leg.classList.add('legend-sized');
  }
  updateLegendSplitterValue(b);
  scheduleScrollStops();
}

/**
 * Branche un séparateur réglable (EF-108 liste / Gantt, EF-157 planning / légende) : glisser à la souris ou au doigt,
 * flèches (SPLIT_STEP px, Maj : cinq fois plus), Début ou double-clic pour revenir à la taille automatique, valeur
 * annoncée au focus. o.measure() donne la taille réglée en px, o.set(px | null) la pose, o.update() met à jour les
 * attributs aria ; o.axis vaut 'x' ou 'y' ; o.less / o.more sont les touches qui diminuent / augmentent la taille ;
 * o.sign vaut 1 si le geste vers la droite (ou le bas) augmente la taille, -1 sinon. Pendant un glisser, les
 * déplacements sont regroupés à raison d'un réglage par image (requestAnimationFrame) : chaque réglage mesure la mise
 * en page, inutile de le faire plus souvent que l'écran ne se redessine (GR491_Frontend_10).
 * Appelle : aucune
 * Appelée par : initLayout()
 */
function bindSeparator(sep, o) {
  sep.addEventListener('keydown', ev => {
    const step = ev.shiftKey ? SPLIT_STEP * 5 : SPLIT_STEP;
    if (ev.key === o.less) o.set(o.measure() - step);
    else if (ev.key === o.more) o.set(o.measure() + step);
    else if (ev.key === 'Home') o.set(null);
    else return;
    ev.preventDefault();
  });
  sep.addEventListener('dblclick', () => o.set(null));
  sep.addEventListener('focus', o.update);
  const pos = ev => (o.axis === 'y' ? ev.clientY : ev.clientX);
  sep.addEventListener('pointerdown', ev => {
    if (ev.button !== 0 && ev.pointerType === 'mouse') return;
    ev.preventDefault();
    sep.setPointerCapture(ev.pointerId);
    const p0 = pos(ev), s0 = o.measure();
    let last = p0, frame = 0;
    const apply = () => { frame = 0; o.set(s0 + o.sign * (last - p0)); };
    const move = e => { last = pos(e); if (!frame) frame = requestAnimationFrame(apply); };
    const up = () => {
      if (frame) { cancelAnimationFrame(frame); apply(); } // dernière position appliquée tout de suite
      sep.removeEventListener('pointermove', move); sep.removeEventListener('pointerup', up); sep.removeEventListener('pointercancel', up);
    };
    sep.addEventListener('pointermove', move);
    sep.addEventListener('pointerup', up);
    sep.addEventListener('pointercancel', up);
  });
}

/**
 * Installe les séparateurs réglables et le défilement commun de la liste et du Gantt.
 * Appelle : $(), bindSeparator(), Editor.isOpen(), legendHeight(), refreshLayout(), scheduleScrollStops(), setFull(),
 *   setLegendHeight(), setListWidth(), updateLegendSplitterValue(), updateSplitterValue()
 * Appelée par : init()
 */
function initLayout() {
  bindSeparator($('splitter'), { axis: 'x', sign: 1, less: 'ArrowLeft', more: 'ArrowRight', set: setListWidth,
    measure: () => $('list').getBoundingClientRect().width, update: updateSplitterValue });
  // Vers le haut, la légende grandit ; vers le bas, le planning grandit (A.9, ligne 6).
  bindSeparator($('legend-splitter'), { axis: 'y', sign: -1, less: 'ArrowDown', more: 'ArrowUp', set: setLegendHeight,
    measure: legendHeight, update: updateLegendSplitterValue });
  // Défilement vertical commun : la liste et le Gantt défilent chacun dans leur zone (barres horizontales toujours visibles).
  const list = $('list'), gantt = $('gantt');
  const mirror = (from, to) => from.addEventListener('scroll', () => { if (to.scrollTop !== from.scrollTop) to.scrollTop = from.scrollTop; }, { passive: true });
  mirror(list, gantt); mirror(gantt, list);
  // Redimensionnement : un seul recalcul par image, quel que soit le nombre d'événements (GR491_Frontend_10).
  let resizeFrame = 0;
  window.addEventListener('resize', () => {
    if (resizeFrame) return;
    resizeFrame = requestAnimationFrame(() => {
      resizeFrame = 0;
      scheduleScrollStops();
      if (App.listW != null) setListWidth(App.listW); else updateSplitterValue();
      if (App.legendH != null) setLegendHeight(App.legendH); else updateLegendSplitterValue(); // reborne la hauteur choisie (sans effet hors écran fixe)
    });
  });
  document.addEventListener('keydown', ev => {
    if (ev.key === 'Escape' && App.full && !ev.defaultPrevented && !document.querySelector('dialog[open]') && !(typeof Editor !== 'undefined' && Editor.isOpen())) {
      ev.preventDefault(); setFull(false);
    }
  });
  refreshLayout();
  updateSplitterValue();
  updateLegendSplitterValue();
}
