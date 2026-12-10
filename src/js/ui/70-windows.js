/* Fenêtres de gestion : projet (EF-48), ressources (EF-24, EF-25), catégories (EF-27, EF-28). */

/**
 * Fenêtre du projet : nom, description, emoji et réglages.
 * Appelle : $(), Budget.format(), Budget.parse(), Budget.toInput(), commit(), Dialog.open(), h(), I18n.getLang(),
 *   Money.field(), Money.masked(), t()
 * Appelée par : action « editProject »
 */
async function editProjectWindow() {
  const p = App.project;
  const name = h('input', { type: 'text', id: 'p-name', value: p.name, maxlength: 60, required: true, aria: { describedby: 'p-name-err' } });
  const desc = h('textarea', { id: 'p-desc', rows: 3, maxlength: 500, text: p.desc });
  const emojis = h('fieldset', { class: 'emojis' }, h('legend', { text: t('dlg.emoji') }),
    Model.EMOJIS.map((e, i) => h('span', { class: 'emoji-opt' },
      h('input', { type: 'radio', id: 'p-emo-' + i, name: 'p-emoji', value: e, checked: e === p.emoji }),
      h('label', { for: 'p-emo-' + i, text: e }))));
  // Budget (EF-114) : symbole de la devise, unique pour le projet et sans conversion, et provision globale.
  const masked = Money.masked();
  const currency = h('input', { type: 'text', id: 'p-currency', value: p.currency || '€', maxlength: Model.LIMITS.currency, autocomplete: 'off', aria: { describedby: 'p-currency-err' } });
  // Masqué : un texte « •••• » (Money.field) relié à son étiquette, à la place du champ (EF-125).
  const provision = masked ? Money.field({ id: 'p-provision' })
    : h('input', { type: 'text', id: 'p-provision', value: Budget.toInput(p.provision || 0, I18n.getLang()), inputmode: 'decimal', autocomplete: 'off', aria: { describedby: 'p-provision-err' } });
  const budgetBox = h('fieldset', { class: 'sub' }, h('legend', { text: t('f.budgetGroup') }),
    h('p', { class: 'hint', text: t('proj.budgetNote') }),
    h('div', { class: 'field' }, h('label', { for: 'p-currency', text: t('proj.currency') }), currency, h('p', { class: 'field-error', id: 'p-currency-err', hidden: true })),
    masked ? h('p', { class: 'note', text: t('f.maskedFields') }) : null,
    h('div', { class: 'field' }, h('label', { for: 'p-provision', text: `${t('proj.provision')} (${p.currency || '€'})` }), provision, h('p', { class: 'field-error', id: 'p-provision-err', hidden: true })));
  // Valeur acquise : seuils des voyants CPI / SPI (en %) et reste à faire estimé (ETC), propres au projet.
  const evmGreen = h('input', { type: 'text', id: 'p-evmgreen', value: String(p.evmGreen), inputmode: 'numeric', autocomplete: 'off', aria: { describedby: 'p-evm-err' } });
  const evmRed = h('input', { type: 'text', id: 'p-evmred', value: String(p.evmRed), inputmode: 'numeric', autocomplete: 'off', aria: { describedby: 'p-evm-err' } });
  const etc = masked ? Money.field({ id: 'p-etc' })
    : h('input', { type: 'text', id: 'p-etc', value: p.etc == null ? '' : Budget.toInput(p.etc, I18n.getLang()), inputmode: 'decimal', autocomplete: 'off', aria: { describedby: 'p-etc-err' } });
  const evmBox = h('fieldset', { class: 'sub' }, h('legend', { text: t('proj.evmGroup') }),
    h('p', { class: 'hint', text: t('proj.evmNote') }),
    h('div', { class: 'field' }, h('label', { for: 'p-evmgreen', text: t('proj.evmGreen') }), evmGreen),
    h('div', { class: 'field' }, h('label', { for: 'p-evmred', text: t('proj.evmRed') }), evmRed, h('p', { class: 'field-error', id: 'p-evm-err', hidden: true })),
    h('div', { class: 'field' }, h('label', { for: 'p-etc', text: `${t('proj.etc')} (${p.currency || '€'})` }), etc, h('p', { class: 'field-error', id: 'p-etc-err', hidden: true })));
  await Dialog.open({
    title: t('dlg.project'),
    body: [h('div', { class: 'field' }, h('label', { for: 'p-name', text: t('f.name') }), name, h('p', { class: 'field-error', id: 'p-name-err', hidden: true })),
      h('div', { class: 'field' }, h('label', { for: 'p-desc', text: t('dlg.desc') }), desc), emojis, budgetBox, evmBox],
    actions: [{ label: t('dlg.cancel'), value: 'cancel' }, { label: t('edit.save'), value: 'ok', kind: 'primary' }],
    onAction: v => {
      if (v !== 'ok') return true;
      const n = name.value.trim();
      if (!n || n.length > 60) {
        const err = $('p-name-err');
        err.textContent = t('err.text', { field: t('f.name'), min: 1, max: 60 }); err.hidden = false;
        name.setAttribute('aria-invalid', 'true'); name.focus();
        return false;
      }
      const cur = currency.value.trim();
      // Voulu : même règle que Model.sanitize pour la devise (aucun caractère de contrôle).
      // eslint-disable-next-line no-control-regex
      if (!cur || cur.length > Model.LIMITS.currency || /[\u0000-\u001f\u007f]/.test(cur)) {
        const err = $('p-currency-err');
        err.textContent = t('err.text', { field: t('proj.currency'), min: 1, max: Model.LIMITS.currency }); err.hidden = false;
        currency.setAttribute('aria-invalid', 'true'); currency.focus();
        return false;
      }
      let prov = p.provision || 0;
      if (!masked) {
        const r = Budget.parse(provision.value);
        if (!r.ok) {
          const err = $('p-provision-err');
          err.textContent = t('err.amount.' + r.reason, { field: t('proj.provision'), max: Budget.format(Budget.MAX, { lang: I18n.getLang(), symbol: cur }) }); err.hidden = false;
          provision.setAttribute('aria-invalid', 'true'); provision.focus();
          return false;
        }
        prov = r.cents;
      }
      const intOf = el => (/^\d{1,3}$/.test(el.value.trim()) ? Number(el.value.trim()) : NaN);
      const g = intOf(evmGreen), rd = intOf(evmRed), mx = Model.LIMITS.evmMax;
      if (!(g >= 1 && g <= mx) || !(rd >= 1 && rd <= mx) || rd > g) {
        const err = $('p-evm-err');
        err.textContent = t('err.int', { field: `${t('proj.evmGreen')} / ${t('proj.evmRed')}`, min: 1, max: mx }) + ' ' + t('rule.evmOrder', { min: 1, max: mx }); err.hidden = false;
        (!(g >= 1 && g <= mx) ? evmGreen : evmRed).setAttribute('aria-invalid', 'true'); (!(g >= 1 && g <= mx) ? evmGreen : evmRed).focus();
        return false;
      }
      let etcCents = p.etc;
      if (!masked) {
        if (etc.value.trim() === '') etcCents = null;
        else {
          const r = Budget.parse(etc.value);
          if (!r.ok) {
            const err = $('p-etc-err');
            err.textContent = t('err.amount.' + r.reason, { field: t('proj.etc'), max: Budget.format(Budget.MAX, { lang: I18n.getLang(), symbol: cur }) }); err.hidden = false;
            etc.setAttribute('aria-invalid', 'true'); etc.focus();
            return false;
          }
          etcCents = r.cents;
        }
      }
      const checked = document.querySelector('input[name="p-emoji"]:checked');
      const emoji = checked && Model.EMOJIS.includes(checked.value) ? checked.value : p.emoji;
      commit(pr => { pr.name = n; pr.desc = desc.value.slice(0, 500); pr.emoji = emoji; pr.currency = cur; pr.provision = prov; pr.evmGreen = g; pr.evmRed = rd; pr.etc = etcCents; });
      return true;
    },
  });
}

/**
 * Contrôle d'un nom de ressource ou de catégorie : obligatoire, 100 caractères, unique (casse ignorée).
 * Appelle : t()
 * Appelée par : action « catAdd », action « catField », action « profAdd », action « profName », action « resAdd »,
 *   action « resField »
 */
function nameError(list, id, value, label) {
  const v = value.trim();
  if (!v || v.length > 100) return t('err.text', { field: label, min: 1, max: 100 });
  if (list.some(x => x.id !== id && x.name.toLocaleLowerCase('fr') === v.toLocaleLowerCase('fr'))) return t('err.nameTaken', { field: label, name: v });
  return null;
}

/**
 * Fenêtre des ressources, en tableau modifiable.
 * Appelle : clear(), Dialog.open(), h(), profileSelect(), Rates.inUse(), rateTodayNode(), safeColor(), t()
 * Appelée par : action « openResources », action « resAdd », action « resDelete », action « resField »,
 *   profilesWindow(), refreshRateViews(), resourceSheet()
 */
function resourcesWindow() {
  const body = h('div', { id: 'res-win' });
  const paint = () => {
    clear(body);
    body.append(h('p', { class: 'hint', text: t('res.privacy') }));
    const showRates = Rates.inUse(App.project); // étape C : rien de nouveau tant que le projet n'a ni profil ni taux (EF-147)
    const table = h('table', { class: 'manage' },
      h('thead', {}, h('tr', {}, [t('res.name'), t('res.role'), t('res.capacity'), t('res.color'), ...(showRates ? [t('rt.profile'), t('rt.rateCol')] : []), '', ''].map(x => h('th', { scope: 'col', text: x })))));
    const tb = h('tbody');
    App.project.resources.forEach(r => {
      const used = App.project.tasks.filter(x => x.assign.some(a => a.res === r.id)).length;
      const nameIn = h('input', { type: 'text', value: r.name, maxlength: 100, aria: { label: `${t('res.name')} (${r.name})`, describedby: 'rerr-' + r.id }, data: { change: 'resField', arg: r.id + ':name' } });
      const roleIn = h('input', { type: 'text', value: r.role, maxlength: 100, aria: { label: `${t('res.role')} (${r.name})` }, data: { change: 'resField', arg: r.id + ':role' } });
      const capIn = h('input', { type: 'number', value: r.capacity, min: 1, max: 100, step: 1, inputmode: 'numeric', aria: { label: `${t('res.capacity')} (${r.name})`, describedby: 'rerr-' + r.id }, data: { change: 'resField', arg: r.id + ':capacity' } });
      const color = h('select', { aria: { label: `${t('res.color')} (${r.name})` }, data: { change: 'resField', arg: r.id + ':color' } },
        Model.PALETTE.map((c, i) => h('option', { value: c, selected: c === r.color }, t('color.pick', { n: i + 1 }))));
      const sw = h('span', { class: 'swatch', aria: { hidden: 'true' } }); sw.style.setProperty('background', safeColor(r.color));
      tb.append(h('tr', {},
        h('td', {}, nameIn, h('p', { class: 'field-error', id: 'rerr-' + r.id, role: 'alert', hidden: true })),
        h('td', {}, roleIn), h('td', {}, capIn), h('td', {}, sw, color),
        showRates ? h('td', {}, profileSelect(r)) : null, showRates ? h('td', {}, rateTodayNode(r)) : null,
        h('td', { text: t('res.tasks', { count: used }) }),
        h('td', {}, h('button', { type: 'button', data: { click: 'openResourceSheet', arg: r.id } }, `${t('rs.open')} ${r.name}`),
          ' ', h('button', { type: 'button', class: 'danger', data: { click: 'resDelete', arg: r.id } }, `${t('edit.delete')} ${r.name}`))));
    });
    table.append(tb);
    body.append(table, h('button', { type: 'button', data: { click: 'resAdd' } }, t('res.add')), ' ',
      h('button', { type: 'button', id: 'btn-profiles', data: { click: 'openProfiles' } }, t('rt.open')));
  };
  resourcesWindow.paint = paint;
  paint();
  return Dialog.open({ title: t('dlg.resources'), body: [body], size: 'wide', live: paint, actions: [{ label: t('dlg.close'), value: 'close', kind: 'primary' }] })
    .then(() => { resourcesWindow.paint = null; });
}

/**
 * Modifie un champ d'une ressource, ou affiche pourquoi la saisie est refusée ; arg vaut « identifiant:champ ».
 * Appelle : $(), announce(), commit(), nameError(), resById(), resourcesWindow(), t()
 * Appelée par : l'événement « resField » (table ACTIONS)
 */
action('resField', (arg, el) => {
  const [id, k] = arg.split(':');
  const r = resById(id);
  const err = $('rerr-' + id);
  const fail = msg => { err.textContent = msg; err.hidden = false; el.setAttribute('aria-invalid', 'true'); announce(msg); el.focus(); };
  if (err) { err.hidden = true; el.removeAttribute('aria-invalid'); }
  if (k === 'name') { const e = nameError(App.project.resources, id, el.value, t('res.name')); if (e) return fail(e); }
  if (k === 'capacity') {
    const n = Number(el.value);
    const maxUnits = Math.max(1, ...App.project.tasks.flatMap(x => x.assign.filter(a => a.res === id).map(a => a.units)));
    if (!Number.isInteger(n) || n < 1 || n > 100) return fail(t('err.int', { field: t('res.capacity'), min: 1, max: 100 }));
    if (n < maxUnits) return fail(t('err.int', { field: t('res.capacity'), min: maxUnits, max: 100 }));
  }
  if (k === 'color' && !Model.PALETTE.includes(el.value)) return;
  commit(() => {
    if (k === 'name') r.name = el.value.trim();
    else if (k === 'role') r.role = el.value.slice(0, 100);
    else if (k === 'capacity') r.capacity = Number(el.value);
    else if (k === 'color') r.color = el.value;
  });
  // On garde le focus dans la fenêtre : on ne repeint que si la liste change de forme.
  if (k === 'color' && resourcesWindow.paint) { resourcesWindow.paint(); document.querySelector(`[data-arg="${CSS.escape(arg)}"]`).focus(); }
});

/**
 * Ajoute une ressource, avec un nom libre et une couleur non utilisée si possible.
 * Appelle : commit(), Dialog.message(), nameError(), resById(), resourcesWindow(), t()
 * Appelée par : l'événement « resAdd » (table ACTIONS)
 */
action('resAdd', () => {
  if (App.project.resources.length >= Model.LIMITS.resources) { Dialog.message(t('dlg.resources'), t('err.limit', { max: Model.LIMITS.resources, what: t('dlg.resources').toLowerCase() })); return; }
  let n = App.project.resources.length + 1, name;
  do { name = `${t('res.new')} ${n++}`; } while (nameError(App.project.resources, '', name, ''));
  const used = new Set(App.project.resources.map(r => r.color));
  const color = Model.PALETTE.find(c => !used.has(c)) || Model.PALETTE[0];
  let id = 1; while (resById('R' + id)) id++;
  commit(p => p.resources.push({ id: 'R' + id, name, role: '', color, capacity: 100, absences: [], profile: '', rates: [] }));
  resourcesWindow.paint && resourcesWindow.paint();
  const inputs = document.querySelectorAll('#res-win tbody tr:last-child input');
  if (inputs[0]) { inputs[0].focus(); inputs[0].select(); }
});

/**
 * Supprime une ressource après confirmation, qui dit combien de tâches l'utilisent.
 * Appelle : commit(), Dialog.confirm(), resById(), resourcesWindow(), t()
 * Appelée par : l'événement « resDelete » (table ACTIONS)
 */
action('resDelete', async id => {
  const r = resById(id);
  const used = App.project.tasks.filter(x => x.assign.some(a => a.res === id)).length;
  const orphans = App.project.tasks.filter(x => x.assign.length === 1 && x.assign[0].res === id).length;
  const ok = await Dialog.confirm(t('res.delete', { name: r.name }), [used ? t('res.deleteUsed', { count: used }) : '', orphans ? t('res.deleteOrphans', { count: orphans }) : ''], t('edit.delete'));
  if (!ok) return;
  commit(p => {
    p.resources = p.resources.filter(x => x.id !== id);
    for (const x of p.tasks) x.assign = x.assign.filter(a => a.res !== id);
  });
  resourcesWindow.paint && resourcesWindow.paint();
});

/**
 * Fenêtre des catégories, en tableau modifiable.
 * Appelle : clear(), Dialog.open(), h(), safeColor(), t()
 * Appelée par : action « catAdd », action « catDelete », action « catField », action « openCategories »
 */
function categoriesWindow() {
  const body = h('div', { id: 'cat-win' });
  const paint = () => {
    clear(body);
    const table = h('table', { class: 'manage' },
      h('thead', {}, h('tr', {}, [t('res.name'), t('res.color'), '', ''].map(x => h('th', { scope: 'col', text: x })))));
    const tb = h('tbody');
    App.project.categories.forEach(c => {
      const used = App.project.tasks.filter(x => x.cat === c.id).length;
      const sw = h('span', { class: 'swatch', aria: { hidden: 'true' } }); sw.style.setProperty('background', safeColor(c.color));
      const color = h('select', { aria: { label: `${t('res.color')} (${c.name})` }, data: { change: 'catField', arg: c.id + ':color' } },
        Model.PALETTE.map((col, i) => h('option', { value: col, selected: col === c.color }, t('color.pick', { n: i + 1 }))));
      tb.append(h('tr', {},
        h('td', {}, h('input', { type: 'text', value: c.name, maxlength: 100, aria: { label: `${t('res.name')} (${c.name})`, describedby: 'cerr-' + c.id }, data: { change: 'catField', arg: c.id + ':name' } }),
          h('p', { class: 'field-error', id: 'cerr-' + c.id, hidden: true })),
        h('td', {}, sw, color),
        h('td', { text: t('res.tasks', { count: used }) }),
        h('td', {}, h('button', { type: 'button', class: 'danger', data: { click: 'catDelete', arg: c.id } }, `${t('edit.delete')} ${c.name}`))));
    });
    table.append(tb);
    body.append(table, h('button', { type: 'button', data: { click: 'catAdd' } }, t('cat.add')));
  };
  categoriesWindow.paint = paint;
  paint();
  return Dialog.open({ title: t('dlg.categories'), body: [body], size: 'wide', live: paint, actions: [{ label: t('dlg.close'), value: 'close', kind: 'primary' }] })
    .then(() => { categoriesWindow.paint = null; });
}

/**
 * Modifie un champ d'une catégorie, ou affiche pourquoi la saisie est refusée ; arg vaut « identifiant:champ ».
 * Appelle : $(), announce(), catById(), categoriesWindow(), commit(), nameError(), t()
 * Appelée par : l'événement « catField » (table ACTIONS)
 */
action('catField', (arg, el) => {
  const [id, k] = arg.split(':');
  const c = catById(id);
  const err = $('cerr-' + id);
  if (err) { err.hidden = true; el.removeAttribute('aria-invalid'); }
  if (k === 'name') {
    const e = nameError(App.project.categories, id, el.value, t('res.name'));
    if (e) { err.textContent = e; err.hidden = false; el.setAttribute('aria-invalid', 'true'); announce(e); el.focus(); return; }
  }
  if (k === 'color' && !Model.PALETTE.includes(el.value)) return;
  commit(() => { if (k === 'name') c.name = el.value.trim(); else c.color = el.value; });
  if (k === 'color' && categoriesWindow.paint) { categoriesWindow.paint(); document.querySelector(`[data-arg="${CSS.escape(arg)}"]`).focus(); }
});

/**
 * Ajoute une catégorie, avec un nom libre et une couleur de la palette.
 * Appelle : catById(), categoriesWindow(), commit(), Dialog.message(), nameError(), t()
 * Appelée par : l'événement « catAdd » (table ACTIONS)
 */
action('catAdd', () => {
  if (App.project.categories.length >= Model.LIMITS.categories) { Dialog.message(t('dlg.categories'), t('err.limit', { max: Model.LIMITS.categories, what: t('dlg.categories').toLowerCase() })); return; }
  let n = App.project.categories.length + 1, name;
  do { name = `${t('cat.new')} ${n++}`; } while (nameError(App.project.categories, '', name, ''));
  let id = 1; while (catById('C' + id)) id++;
  commit(p => p.categories.push({ id: 'C' + id, name, color: Model.PALETTE[p.categories.length % Model.PALETTE.length] }));
  categoriesWindow.paint && categoriesWindow.paint();
  const inp = document.querySelector('#cat-win tbody tr:last-child input');
  if (inp) { inp.focus(); inp.select(); }
});

/**
 * Supprime une catégorie après confirmation ; la dernière ne peut pas l'être.
 * Appelle : catById(), categoriesWindow(), commit(), Dialog.confirm(), Dialog.message(), t()
 * Appelée par : l'événement « catDelete » (table ACTIONS)
 */
action('catDelete', async id => {
  const c = catById(id);
  const others = App.project.categories.filter(x => x.id !== id);
  if (!others.length) { await Dialog.message(t('dlg.categories'), t('err.lastCategory')); return; }
  const used = App.project.tasks.filter(x => x.cat === id).length;
  const ok = await Dialog.confirm(t('cat.delete', { name: c.name }), [used ? t('cat.deleteUsed', { count: used, other: others[0].name }) : ''], t('edit.delete'));
  if (!ok) return;
  commit(p => {
    p.categories = p.categories.filter(x => x.id !== id);
    for (const x of p.tasks) if (x.cat === id) x.cat = others[0].id;
  });
  categoriesWindow.paint && categoriesWindow.paint();
});

/* Résolution des conflits (EF-31) : propositions simulées par Resolve.suggest, appliquées d'un clic. */
let resolveState = null;

/**
 * Phrase décrivant une proposition de résolution de conflit.
 * Appelle : Dates.parse(), I18n.date(), resById(), t()
 * Appelée par : paintResolve()
 */
function optionLabel(o) {
  const res = id => (resById(id) || { name: '' }).name;
  switch (o.kind) {
    case 'moveForced': return t('rsv.opt.moveForced', { task: o.task, date: I18n.date(Dates.parse(o.date)) });
    case 'unforce': return t('rsv.opt.unforce', { task: o.task });
    case 'reassign': return t('rsv.opt.reassign', { task: o.task, from: res(o.from), to: res(o.to) });
    case 'sequence': return t('rsv.opt.sequence', { first: o.first, task: o.task });
    default: return t('rsv.opt.level');
  }
}
/**
 * Phrase décrivant l'effet simulé d'une proposition : conflits restants et décalage de la fin.
 * Appelle : t()
 * Appelée par : paintResolve()
 */
function impactLabel(a) {
  const left = a.conflicts ? t('rsv.left', { count: a.conflicts }) : t('rsv.left0');
  const end = a.endShift > 0 ? t('rsv.endLater', { count: a.endShift }) : a.endShift < 0 ? t('rsv.endEarlier', { count: -a.endShift }) : t('rsv.endSame');
  return `${left} ; ${end}`;
}

/**
 * Remplit la fenêtre « Résoudre les conflits » avec des propositions recalculées.
 * Appelle : alertMessages(), clear(), h(), impactLabel(), optionLabel(), Resolve.suggest(), t()
 * Appelée par : action « applyResolve », resolveWindow()
 */
function paintResolve(body) {
  clear(body);
  if (!App.sched || !App.sched.conflicts.length) { body.append(h('p', { text: t('rsv.none') })); resolveState = null; return; }
  const sug = Resolve.suggest(App.project, App.sched);
  resolveState = sug;
  body.append(h('p', { class: 'hint', text: t('rsv.intro') }));
  const msgs = alertMessages().filter(m => m.kind === 'conflict');
  const optionRow = (o, arg) => h('li', {},
    h('span', {}, optionLabel(o), h('br'), h('span', { class: 'impact', text: impactLabel(o.after) })),
    h('button', { type: 'button', class: 'primary', data: { click: 'applyResolve', arg }, aria: { label: t('rsv.applyLabel', { what: optionLabel(o) }) } }, t('rsv.apply')));
  sug.conflicts.forEach((c, k) => {
    body.append(h('section', { class: 'rsv-conflict' },
      h('h3', { text: '⚠ ' + (msgs[k] ? msgs[k].text : '') }),
      c.options.length ? h('ul', { class: 'rsv-options' }, c.options.map((o, j) => optionRow(o, `${k}:${j}`))) : h('p', { class: 'hint', text: t('rsv.noOption') })));
  });
  if (sug.global.length) body.append(h('section', { class: 'rsv-conflict' }, h('h3', { text: t('rsv.global') }),
    h('ul', { class: 'rsv-options' }, sug.global.map((o, j) => optionRow(o, `g:${j}`)))));
  if (sug.more) body.append(h('p', { class: 'hint', text: t('rsv.more', { count: sug.more }) }));
}

/**
 * Ouvre la fenêtre « Résoudre les conflits ».
 * Appelle : Dialog.open(), h(), paintResolve(), t()
 * Appelée par : action « applyResolve », action « openResolve »
 */
function resolveWindow() {
  const body = h('div', { id: 'rsv-win' });
  resolveWindow.body = body;
  paintResolve(body);
  return Dialog.open({ title: t('rsv.title'), body: [body], size: 'wide', actions: [{ label: t('dlg.close'), value: 'close', kind: 'primary' }] })
    .then(() => { resolveWindow.body = null; resolveState = null; });
}

/**
 * Applique la proposition choisie ; arg vaut « conflit:option », ou « g:option » pour une proposition globale.
 * Appelle : announce(), commit(), paintResolve(), resolveWindow(), t()
 * Appelée par : l'événement « applyResolve » (table ACTIONS)
 */
action('applyResolve', arg => {
  if (!resolveState) return;
  const [k, j] = arg.split(':');
  const o = k === 'g' ? resolveState.global[Number(j)] : (resolveState.conflicts[Number(k)] || { options: [] }).options[Number(j)];
  if (!o) return;
  commit(p => o.mutate(p));
  const left = App.sched && App.sched.conflicts.length ? t('rsv.left', { count: App.sched.conflicts.length }) : t('rsv.left0');
  announce(t('rsv.applied', { left }));
  if (resolveWindow.body) {
    paintResolve(resolveWindow.body);
    const next = resolveWindow.body.querySelector('button');
    if (next) next.focus(); else resolveWindow.body.closest('dialog').querySelector('.actions button').focus();
  }
});

/*
 * Étiquettes du projet (EF-91) : nombre d'usages, renommer ou supprimer partout.
 * Appelle : clear(), Dialog.open(), h(), t()
 * Appelée par : action « openTags », action « tagDelete », action « tagRename »
 */
function tagsWindow() {
  const body = h('div', { id: 'tags-win' });
  const paint = focusSel => {
    clear(body);
    const counts = new Map();
    for (const x of App.project.tasks) for (const tg of x.tags) { const k = tg.toLowerCase(); const e = counts.get(k) || { name: tg, n: 0 }; e.n++; counts.set(k, e); }
    const list = [...counts.values()].sort((a, b) => a.name.localeCompare(b.name, 'fr'));
    body.append(h('p', { class: 'field-error', id: 'tags-err', role: 'alert', hidden: true }));
    if (!list.length) { body.append(h('p', { class: 'hint', text: t('tags.none') })); return; }
    body.append(h('table', { class: 'manage' },
      h('thead', {}, h('tr', {}, [t('res.name'), t('tags.uses'), ''].map(x => h('th', { scope: 'col', text: x })))),
      h('tbody', {}, list.map((e, i) => h('tr', {},
        h('td', {}, h('input', { type: 'text', id: 'tag-' + i, value: e.name, maxlength: 30, aria: { label: `${t('res.name')} (${e.name})` }, data: { change: 'tagRename', arg: e.name } })),
        h('td', { text: String(e.n) }),
        h('td', {}, h('button', { type: 'button', class: 'danger', data: { click: 'tagDelete', arg: e.name } }, `${t('edit.delete')} ${e.name}`)))))));
    const el = focusSel && body.querySelector(focusSel);
    if (el) el.focus();
  };
  tagsWindow.paint = paint;
  paint();
  return Dialog.open({ title: t('tags.title'), body: [body], live: () => paint(), actions: [{ label: t('dlg.close'), value: 'close', kind: 'primary' }] }).then(() => { tagsWindow.paint = null; });
}
/**
 * Ouvre la fenêtre des étiquettes.
 * Appelle : tagsWindow()
 * Appelée par : l'événement « openTags » (table ACTIONS)
 */
action('openTags', () => tagsWindow());
/**
 * Renomme une étiquette dans toutes les tâches, sans tenir compte de la casse.
 * Appelle : $(), announce(), commit(), t(), tagsWindow()
 * Appelée par : l'événement « tagRename » (table ACTIONS)
 */
action('tagRename', (old, el) => {
  const v = el.value.trim();
  const err = $('tags-err');
  if (!v || v.length > 30) { err.textContent = t('err.text', { field: t('view.f.tag'), min: 1, max: 30 }); err.hidden = false; el.focus(); return; }
  commit(p => {
    for (const x of p.tasks) {
      if (!x.tags.some(g => g.toLowerCase() === old.toLowerCase())) continue;
      x.tags = x.tags.filter(g => g.toLowerCase() !== old.toLowerCase() && g.toLowerCase() !== v.toLowerCase());
      x.tags.push(v);
    }
  });
  announce(t('tags.renamed', { old, name: v }));
  tagsWindow.paint && tagsWindow.paint();
});
/**
 * Retire une étiquette de toutes les tâches, après confirmation.
 * Appelle : commit(), Dialog.confirm(), t(), tagsWindow()
 * Appelée par : l'événement « tagDelete » (table ACTIONS)
 */
action('tagDelete', async name => {
  if (!(await Dialog.confirm(t('tags.delete', { name }), [], t('edit.delete')))) return;
  commit(p => { for (const x of p.tasks) x.tags = x.tags.filter(g => g.toLowerCase() !== name.toLowerCase()); });
  tagsWindow.paint && tagsWindow.paint();
});
