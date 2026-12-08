/*
 * Largeur réservée des libellés des barres (EF-158) : à largeur de fenêtre égale, changer de langue ne déplace aucun
 * bouton ni contrôle des barres du haut et de la barre « Affichage ». Chaque libellé reçoit la largeur de sa traduction
 * la plus longue (français ou anglais), mesurée dans la page et non codée en dur : les libellés gardent leur police, leur
 * marge et leur flèche « ▾ ». La largeur est posée en em (style.setProperty, pas d'attribut style) : elle suit le zoom du
 * texte. Les barres peuvent toujours passer à la ligne (petits écrans, zoom de 200 %, RGAA 10.11).
 * Coût : quelques mises en page forcées, seulement au lancement, au chargement des polices et au changement de langue,
 * jamais à chaque affichage (EX-25). Les textes essayés sont remis aussitôt, avant tout affichage à l'écran.
 */
let labelWidthsLang = null; // langue pour laquelle les largeurs ont été posées
const LABEL_LANGS = ['fr', 'en'];
// Libellés écrits par le code (et non par data-i18n) : toutes leurs formes possibles, dans une langue donnée (tr).
const LABEL_FORMS = {
  'btn-theme': tr => ['system', 'light', 'dark'].map(x => tr('top.theme', { theme: tr('theme.' + x) })),
  'btn-lang': tr => [tr('top.lang')],
  'btn-links': tr => ['on', 'off'].map(s => tr('top.links', { state: tr('state.' + s) })),
  'btn-list': tr => [tr('view.listShow'), tr('view.listHide')],
};

/**
 * Textes possibles d'un libellé dans toutes les langues ; tableau vide si le libellé n'est pas traduit.
 * Appelle : I18n.tIn()
 * Appelée par : reserveLabelWidths()
 */
function labelVariants(el) {
  const forms = LABEL_FORMS[el.id];
  if (forms) return LABEL_LANGS.flatMap(l => forms((k, p) => I18n.tIn(l, k, p)));
  return el.dataset.i18n ? LABEL_LANGS.map(l => I18n.tIn(l, el.dataset.i18n)) : [];
}

/**
 * Pose sur chaque libellé des barres la largeur de sa forme la plus longue. Une option de liste mesure sa liste.
 * Un bouton masqué par son attribut hidden (« Résoudre », retour à la page d'accueil…) est montré le temps de la mesure,
 * pour avoir sa largeur le jour où il apparaît ; un libellé sans boîte (barre masquée) garde sa largeur précédente.
 * Toutes les écritures sont groupées, puis toutes les lectures, à chaque tour (GR491_Frontend_9).
 * force : remesurer même si la langue n'a pas changé (polices).
 * Appelle : I18n.getLang(), labelVariants()
 * Appelée par : initLabelWidths(), renderAll()
 */
function reserveLabelWidths(force) {
  if (!force && labelWidthsLang === I18n.getLang()) return;
  labelWidthsLang = I18n.getLang();
  const items = [];
  for (const bar of document.querySelectorAll('header.topbar .tbar, #viewbar')) {
    for (const el of bar.querySelectorAll('[data-i18n], [id]')) {
      if (el.closest('.disc-panel')) continue; // listes dépliantes : posées par-dessus, elles ne poussent rien
      const texts = labelVariants(el);
      if (!texts.length) continue;
      items.push({ el, box: el.tagName === 'OPTION' ? el.parentElement : el, texts, keep: el.textContent });
    }
  }
  const boxes = new Map(); // boîte mesurée → { w : largeur maximale en px, em : taille de police, was : réserve précédente }
  for (const it of items) {
    if (boxes.has(it.box)) continue;
    boxes.set(it.box, { w: 0, em: parseFloat(getComputedStyle(it.box).fontSize), was: it.box.style.getPropertyValue('min-inline-size'), hid: it.box.hidden });
  }
  for (const [box, b] of boxes) { box.style.removeProperty('min-inline-size'); if (b.hid) box.hidden = false; }
  const rounds = Math.max(0, ...items.map(it => it.texts.length));
  for (let k = 0; k < rounds; k++) {
    for (const it of items) if (k < it.texts.length) it.el.textContent = it.texts[k]; // la dernière forme reste en place
    for (const [box, b] of boxes) b.w = Math.max(b.w, box.getBoundingClientRect().width);
  }
  for (const it of items) it.el.textContent = it.keep;
  for (const [box, b] of boxes) {
    if (b.hid) box.hidden = true;
    const v = b.w > 0 && b.em > 0 ? (b.w / b.em).toFixed(4) + 'em' : b.was;
    if (v) box.style.setProperty('min-inline-size', v);
  }
}

/**
 * Remesure une fois les polices intégrées prêtes : la première mesure peut précéder leur chargement.
 * Appelle : reserveLabelWidths()
 * Appelée par : init()
 */
function initLabelWidths() {
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => reserveLabelWidths(true));
}
