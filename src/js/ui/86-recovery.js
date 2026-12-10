/*
 * Sauvegarde automatique (EF-101, RG-31) — DÉSACTIVÉE par défaut (EX-10).
 * Quand elle est activée, l'état de chaque onglet modifié est écrit 5 secondes après la dernière
 * modification dans un emplacement de récupération propre à l'onglet. L'emplacement est vidé par
 * un export, un enregistrement dans la bibliothèque ou la fermeture de l'onglet ; s'il existe au
 * lancement suivant, l'application propose de le restaurer.
 * Protection (EF-102) : si l'utilisateur l'a demandé, le contenu est chiffré avec un mot de passe
 * gardé UNIQUEMENT en mémoire pendant la session ; après un rechargement, la sauvegarde reste en
 * pause tant que le mot de passe n'a pas été ressaisi (Réglages ou fenêtre de récupération).
 *
 * Appelle : App, Dialog, I18n, Journal, Model, Secure, Settings, Store, Tabs
 * Appelée par : 40-state.js, 80-files.js, 85-library.js, 87-settings.js, 99-main.js, Tabs
 */
const Recovery = (() => {
  const DELAY = 5000;
  let timer = 0, password = null, lastSaved = 0, failed = '';

  /**
   * La sauvegarde automatique est-elle activée ?
   * Appelle : Settings.get()
   * Appelée par : openSettings(), Recovery.flushSync(), Recovery.paint(), Recovery.paused(), Recovery.saveAll(),
   *   Recovery.touch()
   */
  const enabled = () => Settings.get('autosave') === 'on';
  /**
   * Les sauvegardes sont-elles protégées par mot de passe ?
   * Appelle : Settings.get()
   * Appelée par : openSettings(), Recovery.flushSync(), Recovery.offer(), Recovery.paused(), Recovery.wrap()
   */
  const protectedMode = () => Settings.get('recprotect') === 'on';
  /**
   * Sauvegarde en attente : protégée, mais le mot de passe n'est pas encore connu.
   * Appelle : Recovery.enabled(), Recovery.protectedMode()
   * Appelée par : openSettings(), Recovery.paint(), Recovery.saveAll()
   */
  const paused = () => enabled() && protectedMode() && !password;

  /**
   * Enveloppe stockée : {v, savedAt, name, emoji, tasks, enc, unknown, data}. « unknown » (garde-fou V4) garde, hors du
   * projet, le nombre de champs inconnus ignorés à l'ouverture : une copie restaurée demandera encore confirmation avant
   * d'écraser un enregistrement.
   * Appelle : Model.serialize(), Recovery.protectedMode(), Secure.encrypt()
   * Appelée par : Recovery.saveAll()
   */
  async function wrap(project, unknown = 0) {
    const text = JSON.stringify(Model.serialize(project, { withVersions: true }));
    const enc = protectedMode();
    const data = enc ? JSON.stringify(await Secure.encrypt(text, password)) : text;
    return JSON.stringify({ v: 1, savedAt: Date.now(), name: project.name, emoji: project.emoji, tasks: project.tasks.length, enc, unknown, data });
  }

  /**
   * Sauvegarde chaque onglet modifié dans le stockage du navigateur.
   * Appelle : Dialog.message(), Journal.store(), Recovery.enabled(), Recovery.paint(), Recovery.paused(),
   *   Recovery.wrap(), Store.write(), t(), Tabs.all()
   * Appelée par : enableAutosave(), openSettings(), Recovery.touch()
   */
  async function saveAll() {
    timer = 0;
    if (!enabled() || paused()) { paint(); return; }
    let r = 'ok';
    for (const { state } of Tabs.all()) {
      if (!state.dirty) continue;
      try { r = Store.write('rec', state.recKey, await wrap(state.project, state.unknown)); } catch { r = 'off'; }
      if (r !== 'ok') break;
    }
    if (r === 'ok') { lastSaved = Date.now(); failed = ''; }
    else if (failed !== r) { failed = r; Journal.store(r, 'recovery'); Dialog.message(t('auto.title'), r === 'full' ? t('store.full') : t('store.off')); }
    paint();
  }

  /**
   * À appeler après chaque modification : sauvegarde différée de 5 secondes.
   * Appelle : Recovery.enabled(), Recovery.saveAll()
   * Appelée par : commit(), enableAutosave(), Recovery.setPassword(), Tabs.open(), undoStep()
   */
  function touch() {
    if (!enabled()) return;
    clearTimeout(timer);
    timer = setTimeout(saveAll, DELAY);
  }
  /**
   * Efface la sauvegarde d'un onglet.
   * Appelle : Store.remove()
   * Appelée par : Recovery.clearCurrent(), Recovery.offer(), Tabs.close(), Tabs.replace()
   */
  function drop(key) { if (key) Store.remove('rec', key); }
  /**
   * Efface la sauvegarde de l'onglet actif.
   * Appelle : Recovery.drop()
   * Appelée par : doExport(), homeSave(), saveToLibrary()
   */
  function clearCurrent() { drop(App.recKey); }
  /**
   * Efface toutes les sauvegardes.
   * Appelle : Store.keys(), Store.remove()
   * Appelée par : openSettings()
   */
  function clearAllCopies() { for (const k of Store.keys('rec')) Store.remove('rec', k); }

  /**
   * Copies trouvées (enveloppes validées champ par champ ; le contenu sera relu par Model.parseFile).
   * Appelle : Store.keys(), Store.read()
   * Appelée par : Recovery.offer()
   */
  function found() {
    const out = [];
    for (const key of Store.keys('rec')) {
      let e;
      try { e = JSON.parse(Store.read('rec', key) || ''); } catch { continue; }
      if (!e || e.v !== 1 || typeof e.data !== 'string' || typeof e.name !== 'string') continue;
      out.push({ key, savedAt: Number.isFinite(e.savedAt) ? e.savedAt : 0, name: e.name.slice(0, 60), emoji: typeof e.emoji === 'string' ? [...e.emoji].slice(0, 2).join('') : '📁',
        tasks: Number.isInteger(e.tasks) ? e.tasks : 0, enc: e.enc === true, data: e.data,
        unknown: Number.isInteger(e.unknown) && e.unknown > 0 && e.unknown <= 1e6 ? e.unknown : 0 });
    }
    return out.sort((a, b) => b.savedAt - a.savedAt);
  }

  /**
   * Projet contenu dans une sauvegarde, déchiffrée si besoin et contrôlée comme un fichier importé.
   * Appelle : Model.parseFile(), Secure.decrypt()
   * Appelée par : Recovery.offer()
   */
  async function unwrap(entry, pwd) {
    let r = Model.parseFile(entry.data);
    if (r.encrypted) r = Model.parseFile(await Secure.decrypt(r.envelope, pwd));
    return r.project;
  }

  /**
   * Au lancement : pour chaque copie, restaurer dans un onglet, ignorer ou supprimer (EF-101).
   * Appelle : 15 fonctions
   * Appelée par : init()
   */
  async function offer() {
    const list = found();
    if (!list.length) return;
    const groups = list.map((e, i) => h('fieldset', { class: 'sub' },
      h('legend', { text: `${e.emoji} ${e.name} — ${t('auto.savedAt', { time: I18n.dateTime(e.savedAt) })}, ${t('lib.tasks', { count: e.tasks })}${e.enc ? ' 🔒' : ''}` }),
      ['restore', 'ignore', 'delete'].map(c => h('span', { class: 'check' },
        h('input', { type: 'radio', name: 'rec-' + i, id: `rec-${i}-${c}`, value: c, checked: c === 'restore' }), h('label', { for: `rec-${i}-${c}`, text: t('auto.' + c) })))));
    const needPwd = list.some(e => e.enc);
    const pwdInp = needPwd ? h('input', { type: 'password', id: 'rec-pwd', autocomplete: 'current-password' }) : null;
    let choices = null;
    const v = await Dialog.open({ title: t('auto.foundTitle'), size: 'wide',
      body: [h('p', { text: t('auto.found', { count: list.length }) }), ...groups,
        needPwd ? h('div', { class: 'field' }, h('label', { for: 'rec-pwd', text: t('auto.pwd') }), pwdInp) : null,
        h('p', { class: 'field-error', id: 'rec-err', role: 'alert', hidden: true })],
      actions: [{ label: t('auto.later'), value: 'cancel' }, { label: t('dlg.ok'), value: 'ok', kind: 'primary', focus: true }],
      onAction: () => { choices = list.map((e, i) => document.querySelector(`input[name="rec-${i}"]:checked`).value); return true; } });
    if (v !== 'ok') return;
    const pwd = pwdInp ? pwdInp.value : null;
    if (pwdInp) pwdInp.value = '';
    let bad = 0, restored = 0;
    for (let i = 0; i < list.length; i++) {
      const e = list[i], c = choices[i];
      if (c === 'delete') { drop(e.key); continue; }
      if (c !== 'restore') continue;
      let p;
      try { p = await unwrap(e, pwd); } catch (err) { Journal.failure(err, 'restore', 'recovery'); bad++; continue; }
      if (e.enc && protectedMode()) password = pwd; // la sauvegarde protégée reprend
      const opts = { dirty: true, recKey: e.key, unknown: e.unknown };
      const ok = Tabs.pristine() ? (Tabs.replace(p, opts), true) : Tabs.open(p, opts);
      if (!ok) break;
      restored++;
    }
    if (restored) announce(t('auto.restored', { count: restored }));
    if (bad) await Dialog.message(t('auto.foundTitle'), t('auto.bad', { count: bad }));
    paint();
  }

  /**
   * Indicateur discret de la barre du haut.
   * Appelle : $(), I18n.dateTime(), Recovery.enabled(), Recovery.paused(), t()
   * Appelée par : init(), openSettings(), Recovery.offer(), Recovery.saveAll(), Recovery.setPassword(),
   *   Recovery.stop(), setLanguage()
   */
  function paint() {
    const el = $('autosave-status');
    if (!el) return;
    if (!enabled()) { el.hidden = true; return; }
    el.hidden = false;
    el.textContent = paused() ? t('auto.paused') : failed ? t('auto.failed') : lastSaved ? t('auto.saved', { time: I18n.dateTime(lastSaved).split(' ').pop() }) : t('auto.on');
  }

  /**
   * Écriture immédiate à la fermeture de la page (sans chiffrement possible, donc seulement en clair).
   * Appelle : Model.serialize(), Recovery.enabled(), Recovery.protectedMode(), Store.write(), Tabs.all()
   * Appelée par : init()
   */
  function flushSync() {
    if (!enabled() || protectedMode() || !timer) return;
    clearTimeout(timer); timer = 0;
    for (const { state } of Tabs.all()) {
      if (!state.dirty) continue;
      const text = JSON.stringify(Model.serialize(state.project, { withVersions: true }));
      Store.write('rec', state.recKey, JSON.stringify({ v: 1, savedAt: Date.now(), name: state.project.name, emoji: state.project.emoji, tasks: state.project.tasks.length, enc: false, unknown: state.unknown || 0, data: text }));
    }
  }

  /**
   * Retient le mot de passe pour la session et relance la sauvegarde.
   * Appelle : Recovery.paint(), Recovery.touch()
   * Appelée par : openSettings()
   */
  function setPassword(p) { password = p; touch(); paint(); }
  /**
   * Arrête la sauvegarde automatique et oublie le mot de passe.
   * Appelle : Recovery.paint()
   * Appelée par : openSettings()
   */
  function stop() { clearTimeout(timer); timer = 0; password = null; lastSaved = 0; failed = ''; paint(); }
  return { touch, drop, clearCurrent, clearAllCopies, offer, paint, flushSync, setPassword, stop, enabled, paused, protectedMode, saveNow: saveAll };
})();
