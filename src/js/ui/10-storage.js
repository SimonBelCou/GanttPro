/* Seul module autorisé à toucher au stockage du navigateur (contrôlé par tools/build.py).
 *
 * Vie privée (EX-10, EX-22) : sont conservés sur l'appareil, sans cookie,
 *  - les RÉGLAGES (langue, thème, raccourcis au survol, sauvegarde automatique, message de première utilisation vu) ;
 *  - la BIBLIOTHÈQUE (projets et modèles), uniquement sur un geste explicite de l'utilisateur ;
 *  - la RÉCUPÉRATION, uniquement si l'utilisateur a activé la sauvegarde automatique (RG-31) ;
 *  - le JOURNAL D'ERREURS, uniquement si l'utilisateur a activé sa conservation (EF-152, RG-61) ;
 *  - dans la mémoire de session de l'onglet, les trois clés du contrat de page d'accueil (8.4).
 * Rien n'est jamais envoyé. Toute lecture est une donnée NON FIABLE (une autre page locale peut
 * l'avoir modifiée) : les réglages sont validés ici par liste blanche, les projets sont relus par
 * Model.sanitize chez l'appelant. Chaque accès est protégé, le stockage pouvant être indisponible
 * (navigation privée, fichier local) ou plein : l'échec est rendu à l'appelant, qui le dit (EX-22). */
/** Thème par défaut : clair (le thème « système » reste un choix dans les réglages). */
const DEFAULT_THEME = 'light';
/**
 * Préférences de l'utilisateur, gardées dans le stockage du navigateur. Liste blanche de clés et de valeurs.
 *
 * Appelle : aucune
 * Appelée par : 41-money.js, 50-render.js, 55-tooltip.js, 85-library.js, 87-settings.js, 99-main.js, Journal,
 *   Recovery
 */
const Settings = (() => {
  const PREFIX = 'ganttpro.settings.';
  const ALLOWED = { theme: ['system', 'light', 'dark'], lang: ['fr', 'en'], autosave: ['on', 'off'], recprotect: ['on', 'off'], noticed: ['yes'], mask: ['on', 'off'], tips: ['on', 'off'], errlog: ['on', 'off'] };

  /**
   * Préférence enregistrée, ou null si elle manque, n'est pas permise ou si le stockage est refusé.
   * Appelle : aucune
   * Appelée par : action « toggleTheme », applyShortcutTips(), applyTheme(), init(), Journal.keeping(),
   *   openSettings(), Recovery.enabled(), Recovery.protectedMode(), renderTopbar(), storageNotice()
   */
  function get(key) {
    try {
      const v = window.localStorage.getItem(PREFIX + key);
      return ALLOWED[key] && ALLOWED[key].includes(v) ? v : null;
    } catch { return null; }
  }
  /**
   * Enregistre une préférence permise ; renvoie false si elle est refusée.
   * Appelle : aucune
   * Appelée par : action « toggleMask », action « toggleTheme », enableAutosave(), Journal.setKeep(), openSettings(),
   *   setLanguage(), storageNotice()
   */
  function set(key, value) {
    if (!ALLOWED[key] || !ALLOWED[key].includes(value)) return false;
    try { window.localStorage.setItem(PREFIX + key, value); return true; } catch { return false; }
  }
  /**
   * Efface tout ce qu’OpenPilojet a écrit sur l'appareil (EF-104) : réglages, bibliothèque, récupération.
   * Appelle : aucune
   * Appelée par : openSettings()
   */
  function clearAll() {
    try {
      for (let i = window.localStorage.length - 1; i >= 0; i--) {
        const k = window.localStorage.key(i);
        if (k && k.startsWith('ganttpro.')) window.localStorage.removeItem(k);
      }
      return true;
    } catch { return false; }
  }
  return { get, set, clearAll };
})();

/**
 * Entrepôt de textes sous des espaces de noms fixes (bibliothèque, récupération, journal d'erreurs).
 *
 * Appelle : aucune
 * Appelée par : 85-library.js, 87-settings.js, Journal, Library, Recovery
 */
const Store = (() => {
  const SPACES = { lib: 'ganttpro.lib.', rec: 'ganttpro.rec.', log: 'ganttpro.log.' };
  const KEY_RE = /^[a-z0-9-]{1,40}$/;
  /**
   * Nom complet d'une clé de stockage ; lève une erreur si l'espace ou la clé n'est pas permis.
   * Appelle : aucune
   * Appelée par : Store.read(), Store.remove(), Store.write()
   */
  const full = (space, key) => {
    if (!SPACES[space] || !KEY_RE.test(key)) throw new Error('store.key');
    return SPACES[space] + key;
  };
  /**
   * Écrit un texte. Renvoie 'ok', 'full' (espace insuffisant) ou 'off' (stockage indisponible).
   * Appelle : Store.full()
   * Appelée par : Journal.save(), Library.put(), Library.writeIndex(), openLibrary(), Recovery.flushSync(),
   *   Recovery.saveAll()
   */
  function write(space, key, text) {
    try { window.localStorage.setItem(full(space, key), text); return 'ok'; } catch (e) {
      return e && (e.name === 'QuotaExceededError' || e.code === 22) ? 'full' : 'off';
    }
  }
  /**
   * Texte enregistré sous une clé, ou null s'il manque ou si le stockage est refusé.
   * Appelle : Store.full()
   * Appelée par : Journal.init(), Library.index(), Library.load(), openLibrary(), Recovery.found()
   */
  function read(space, key) {
    try { return window.localStorage.getItem(full(space, key)); } catch { return null; }
  }
  /**
   * Efface une clé ; renvoie false si le stockage est refusé.
   * Appelle : Store.full()
   * Appelée par : Journal.clearAll(), Journal.setKeep(), Library.put(), Library.remove(), openLibrary(),
   *   openSettings(), Recovery.clearAllCopies(), Recovery.drop()
   */
  function remove(space, key) {
    try { window.localStorage.removeItem(full(space, key)); return true; } catch { return false; }
  }
  /**
   * Clés présentes dans un espace.
   * Appelle : aucune
   * Appelée par : Library.index(), openSettings(), Recovery.clearAllCopies(), Recovery.found()
   */
  function keys(space) {
    const out = [];
    try {
      for (let i = 0; i < window.localStorage.length; i++) {
        const k = window.localStorage.key(i);
        if (k && k.startsWith(SPACES[space])) { const s = k.slice(SPACES[space].length); if (KEY_RE.test(s)) out.push(s); }
      }
    } catch { /* stockage indisponible : liste vide */ }
    return out;
  }
  /**
   * Octets occupés par OpenPilojet (approximation : 2 octets par caractère).
   * Appelle : aucune
   * Appelée par : openLibrary(), openSettings()
   */
  function usage() {
    let n = 0;
    try {
      for (let i = 0; i < window.localStorage.length; i++) {
        const k = window.localStorage.key(i);
        if (k && k.startsWith('ganttpro.')) n += 2 * (k.length + (window.localStorage.getItem(k) || '').length);
      }
    } catch { return 0; }
    return n;
  }
  /**
   * Le stockage du navigateur fonctionne-t-il ? Essai réel d'écriture.
   * Appelle : aucune
   * Appelée par : enableAutosave(), Journal.setKeep(), storageNotice()
   */
  const available = () => { try { const k = 'ganttpro.probe'; window.localStorage.setItem(k, '1'); window.localStorage.removeItem(k); return true; } catch { return false; } };
  return { write, read, remove, keys, usage, available };
})();

/**
 * Contrat avec une page d'accueil (EF-56, 8.4) : trois clés de la mémoire de session, rien d'autre.
 *
 * Appelle : aucune
 * Appelée par : 87-settings.js
 */
const HomeLink = (() => {
  const KEYS = { project: 'gantt_project', saved: 'gantt_saved_project', home: 'gantt_home_url' };
  /**
   * Valeur transmise par une page d'accueil dans la mémoire de session, ou null.
   * Appelle : aucune
   * Appelée par : HomeLink.homeUrl(), HomeLink.takeProject()
   */
  const get = k => { try { return window.sessionStorage.getItem(KEYS[k]); } catch { return null; } };
  /**
   * Projet transmis : lu une seule fois puis supprimé.
   * Appelle : HomeLink.get()
   * Appelée par : initHome()
   */
  function takeProject() {
    const v = get('project');
    try { window.sessionStorage.removeItem(KEYS.project); } catch { /* indisponible */ }
    return v;
  }
  /**
   * Enregistre le projet dans la mémoire de session, pour la page d'accueil : « ok », « full » (plus de place) ou «
   * off » (refusé).
   * Appelle : aucune
   * Appelée par : homeSave()
   */
  function saveProject(text) {
    try { window.sessionStorage.setItem(KEYS.saved, text); return 'ok'; } catch (e) {
      return e && (e.name === 'QuotaExceededError' || e.code === 22) ? 'full' : 'off';
    }
  }
  /**
   * Adresse de retour validée : http(s) ou file, de même origine que l'application ; sinon null.
   * Appelle : HomeLink.get()
   * Appelée par : initHome()
   */
  function homeUrl() {
    const raw = get('home');
    if (!raw || raw.length > 2000) return null;
    let u;
    try { u = new URL(raw, window.location.href); } catch { return null; }
    const here = new URL(window.location.href);
    if (!['http:', 'https:', 'file:'].includes(u.protocol) || u.protocol !== here.protocol) return null;
    if (u.protocol !== 'file:' && u.origin !== here.origin) return null;
    if (u.protocol === 'file:' && u.host !== here.host) return null;
    return u.href;
  }
  return { takeProject, saveProject, homeUrl };
})();
