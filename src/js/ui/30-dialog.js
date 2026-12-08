/*
 * Fenêtres de l'application (4.3) : jamais alert/confirm/prompt du navigateur.
 * Élément <dialog> natif ouvert en modal : l'arrière-plan est inerte, Tab reste dans la fenêtre,
 * Échap ferme ; le focus revient ensuite à l'élément qui l'avait ouverte. Chaque fenêtre est
 * annoncée comme un dialogue titré (EX-02). Plusieurs fenêtres peuvent s'empiler.
 *
 * Appelle : App, I18n
 * Appelée par : 25 modules et fichiers (voir Architecture.md)
 */
const Dialog = (() => {
  let seq = 0, liveTimer = 0;
  // Fenêtres « vivantes » ouvertes : fenêtre → fonction qui la redessine d'après le projet (voir l'option `live`).
  const lives = new Map();

  /**
   * @param {object} o
   * @param {string} o.title
   * @param {Node[]} o.body
   * @param {{label:string, value:string, kind?:string, focus?:boolean}[]} o.actions
   * @param {(value:string, dlg:HTMLDialogElement) => boolean|void} [o.onAction] renvoyer false garde la fenêtre ouverte
   * @param {string} [o.size] 'wide'
   * @param {boolean} [o.maskTool] ajoute dans l'en-tête le bouton « Masquer les montants » (même réglage que la barre du haut, RG-41)
   * @param {() => (boolean|void)} [o.live] fenêtre qui affiche le projet et le modifie sans brouillon : la fonction la redessine
   *   d'après le projet courant (renvoyer false la ferme, par exemple si l'objet affiché n'existe plus). Annuler et rétablir
   *   (Ctrl + Z, Ctrl + Y) restent permis tant que toutes les fenêtres ouvertes sont vivantes (voir canUndo()).
   * @param {boolean|(() => boolean)} [o.guard] formulaire dont la saisie serait perdue : true = un champ a été modifié ; fonction = état « modifié » calculé par l'appelant. La croix et Échap demandent alors confirmation.
   * @returns {Promise<string>} valeur du bouton choisi, ou 'cancel'
   * Appelle : Dialog.confirm(), Dialog.watchScrollStop(), h(), I18n.t()
   * Appelée par : 33 fonctions (usage général)
   */
  function open({ title, body = [], actions = [], onAction, size, guard, maskTool, live }) {
    const opener = document.activeElement;
    const id = 'dlg-' + (++seq);
    return new Promise(resolve => {
      const buttons = actions.map(a => h('button', {
        type: a.value === 'cancel' ? 'button' : 'submit', value: a.value, class: a.kind || '',
        data: { dlg: a.value }, autofocus: a.focus ? true : undefined,
      }, a.label));
      const closeX = h('button', { type: 'button', class: 'dlg-x', aria: { label: I18n.t('dlg.close') }, data: { dlgx: '1' } }, h('span', { aria: { hidden: 'true' }, text: '×' }));
      const form = h('form', { method: 'dialog', novalidate: true },
        h('div', { class: 'dialog-head' }, h('h2', { id: id + '-title', text: title }),
          maskTool ? h('button', { type: 'button', class: 'dlg-mask', data: { click: 'toggleMask' }, aria: { pressed: String(!!App.maskAmounts) }, text: I18n.t('top.mask') }) : null, closeX),
        h('div', { class: 'dialog-body' }, body),
        // Région annoncée propre à la fenêtre : celle de la page est inerte tant qu'une fenêtre modale est ouverte.
        h('p', { class: 'sr-only dlg-live', aria: { live: 'polite' } }),
        h('div', { class: 'actions' }, buttons));
      const dlg = h('dialog', { class: ['dialog', size], aria: { labelledby: id + '-title' } }, form);
      let done = false;
      let unwatch = () => {}; // surveillance du débordement du corps (EF-160), posée après showModal()
      const finish = value => {
        if (done) return;
        done = true;
        lives.delete(dlg);
        unwatch();
        if (dlg.open) dlg.close();
        dlg.remove();
        if (opener && opener.isConnected && typeof opener.focus === 'function') opener.focus();
        resolve(value);
      };
      form.addEventListener('submit', ev => {
        ev.preventDefault();
        const value = ev.submitter ? ev.submitter.value : (actions.find(a => a.kind === 'primary') || {}).value;
        if (onAction && onAction(value, dlg) === false) return;
        finish(value);
      });
      for (const b of buttons) if (b.value === 'cancel') b.addEventListener('click', () => finish('cancel'));
      // Fermeture demandée (croix ou Échap) : une fenêtre déclarée `guard` dont la saisie serait perdue demande
      // confirmation ; les fenêtres à effet immédiat ou sans saisie se ferment sans question, et le bouton
      // « Annuler » ferme toujours directement.
      let dirty = false, asking = false;
      form.addEventListener('input', () => { dirty = true; });
      form.addEventListener('change', () => { dirty = true; });
      const requestClose = async () => {
        if (asking || done) return;
        if (guard && (typeof guard === 'function' ? guard() : dirty)) {
          asking = true;
          const discard = await confirm(I18n.t('dlg.discardTitle'), [I18n.t('dlg.discardText')], I18n.t('dlg.discard'), true, I18n.t('dlg.keep'));
          asking = false;
          if (!discard) { if (dlg.isConnected) { const f = dlg.querySelector('input, select, textarea') || closeX; f.focus(); } return; }
        }
        finish('cancel');
      };
      closeX.addEventListener('click', requestClose);
      dlg.addEventListener('cancel', ev => { ev.preventDefault(); requestClose(); });
      if (live) lives.set(dlg, { paint: live, close: () => finish('cancel') });
      document.body.append(dlg);
      dlg.showModal();
      unwatch = watchScrollStop(dlg.querySelector('.dialog-body'), id + '-title');
      const first = dlg.querySelector('[autofocus]') || dlg.querySelector('input, select, textarea, button:not(.dlg-x)') || closeX;
      if (first) first.focus();
    });
  }

  /**
   * Corps de fenêtre qui déborde (fort zoom, petit écran, long message) : il devient un arrêt de tabulation nommé par le
   * titre de la fenêtre (tabindex 0, région), pour défiler au clavier même quand il ne contient aucun contrôle (EF-160,
   * RGAA 12.13, axe « scrollable-region-focusable »). Chromium avant 130 et Safari ne rendent pas eux-mêmes une zone qui
   * défile focalisable. Même principe que la légende et les alertes (EF-155) : la mesure est refaite à l'image suivante
   * quand le corps change de taille (fenêtre, zoom) ou de contenu (fenêtre qui se redessine), jamais à chaque événement.
   * Une zone qui ne déborde plus garde ses attributs tant qu'elle a le focus (sinon il partirait sur body), puis les perd
   * quand le focus la quitte.
   * @param {HTMLElement} body corps de la fenêtre (.dialog-body)
   * @param {string} titleId identifiant du titre h2 de la fenêtre
   * @returns {() => void} arrête la surveillance (à la fermeture)
   * Appelle : aucune
   * Appelée par : Dialog.open()
   */
  function watchScrollStop(body, titleId) {
    let pending = 0;
    const measure = () => {
      pending = 0;
      if (!body.isConnected) return;
      if (body.scrollHeight > body.clientHeight + 1) {
        body.setAttribute('tabindex', '0');
        body.setAttribute('role', 'region');
        body.setAttribute('aria-labelledby', titleId);
      } else if (document.activeElement !== body) {
        body.removeAttribute('tabindex');
        body.removeAttribute('role');
        body.removeAttribute('aria-labelledby');
      }
    };
    const schedule = () => { if (!pending) pending = requestAnimationFrame(measure); };
    const resize = new ResizeObserver(schedule);
    const mutate = new MutationObserver(schedule);
    resize.observe(body);
    // open et hidden : une section repliable (details) ou masquée change la hauteur du contenu sans changer celle du corps.
    mutate.observe(body, { childList: true, subtree: true, characterData: true, attributes: true, attributeFilter: ['open', 'hidden'] });
    // Le focus quitte un corps qui ne débordait plus : on peut alors retirer l'arrêt de tabulation gardé pour lui.
    // Seule la sortie du corps lui-même compte, pas celle des contrôles qu'il contient (une mesure de moins à chaque Tab).
    body.addEventListener('focusout', ev => { if (ev.target === body) schedule(); });
    schedule();
    return () => { resize.disconnect(); mutate.disconnect(); if (pending) cancelAnimationFrame(pending); };
  }

  /**
   * Message simple.
   * Appelle : Dialog.open(), h(), I18n.t()
   * Appelée par : 28 fonctions (usage général)
   */
  function message(title, text) {
    return open({ title, body: [h('p', { text })], actions: [{ label: I18n.t('dlg.ok'), value: 'ok', kind: 'primary', focus: true }] });
  }

  /**
   * Confirmation : « Annuler » est l'action par défaut (4.3). Renvoie true si confirmé.
   * Appelle : Dialog.open(), h(), I18n.t()
   * Appelée par : 16 fonctions (usage général)
   */
  async function confirm(title, lines, confirmLabel, danger = true, cancelLabel) {
    const v = await open({
      title, body: lines.filter(Boolean).map(text => h('p', { text })),
      actions: [{ label: cancelLabel || I18n.t('dlg.cancel'), value: 'cancel', focus: true }, { label: confirmLabel, value: 'ok', kind: danger ? 'danger' : 'primary' }],
    });
    return v === 'ok';
  }

  /**
   * Vrai si aucune fenêtre n'est ouverte, ou si toutes les fenêtres ouvertes sont vivantes : annuler ne fait alors perdre
   * aucune saisie en cours (une fenêtre à brouillon, comme le calendrier, ou une confirmation bloque l'annulation).
   * Appelle : aucune
   * Appelée par : initKeyboard()
   */
  function canUndo() {
    return [...document.querySelectorAll('dialog[open]')].every(d => lives.has(d));
  }

  /**
   * Après une annulation ou un rétablissement : redessine les fenêtres vivantes ouvertes, ferme celles qui le demandent,
   * puis rend le focus au même contrôle de la fenêtre du dessus (même id, ou même action et même argument) s'il existe
   * encore, sinon à son premier contrôle.
   * Appelle : aucune
   * Appelée par : undoStep()
   */
  function repaintLive() {
    const open = [...document.querySelectorAll('dialog[open]')].filter(d => lives.has(d));
    if (!open.length) return;
    const a = document.activeElement, top = open[open.length - 1];
    let sel = null;
    if (a && top.contains(a)) {
      if (a.id) sel = '#' + CSS.escape(a.id);
      else for (const k of ['click', 'change', 'input']) if (a.dataset && a.dataset[k]) { sel = `[data-${k}="${CSS.escape(a.dataset[k])}"]` + (a.dataset.arg ? `[data-arg="${CSS.escape(a.dataset.arg)}"]` : ''); break; }
    }
    for (const d of open) if (lives.get(d).paint() === false) lives.get(d).close();
    const now = [...document.querySelectorAll('dialog[open]')].pop();
    if (!now) return;
    // Focus encore sur un contrôle de la fenêtre (croix, boutons du bas, non redessinés) ou rendu à l'ouvreur d'une fiche
    // fermée : on ne le déplace pas.
    const still = document.activeElement;
    if (still && still !== document.body && still.isConnected && now.contains(still)) return;
    const target = (now === top && sel && now.querySelector(sel)) || now.querySelector('.dialog-body input, .dialog-body select, .dialog-body textarea, .dialog-body button') || now.querySelector('.dlg-x');
    if (target && document.activeElement !== target) target.focus();
  }

  /**
   * Annonce dans la fenêtre du dessus (sa région est la seule restituée tant qu'elle est ouverte).
   * Appelle : aucune
   * Appelée par : announce()
   */
  function announceTop(msg) {
    const d = [...document.querySelectorAll('dialog[open]')].pop();
    const live = d && d.querySelector('.dlg-live');
    if (!live) return;
    live.textContent = '';
    clearTimeout(liveTimer); // deux annonces rapprochées : seule la dernière est restituée, jamais dans le désordre
    liveTimer = setTimeout(() => { live.textContent = msg; }, 30);
  }

  return { open, message, confirm, canUndo, repaintLive, announceTop };
})();
