// Tests de tools/lint.mjs (lint du script assemblé). Dépend d'eslint : `npm ci`. Lancer : node --test tests/test_lint.mjs
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { lintApp, fileMarkers, sourceOf } from '../tools/lint.mjs';

test('une remarque est rapportée au fichier de src/ et à sa ligne', () => {
  const code = '\n// ── js/core/00-a.js ──\nconst a = 1;\n// ── js/ui/10-b.js ──\nfunction f(inutile) { return a; }\nf();\n';
  const found = lintApp(`<html><script>${code}</script></html>`);
  assert.equal(found.length, 1);
  assert.equal(found[0].file, 'src/js/ui/10-b.js');
  assert.equal(found[0].line, 1);
  assert.equal(found[0].rule, 'no-unused-vars');
});

test('la balise <SCRIPT> est trouvée quelle que soit sa casse (alerte CodeQL js/bad-tag-filter)', () => {
  assert.deepEqual(lintApp('<HTML><SCRIPT>\nvar x = 1; x;\n</SCRIPT></HTML>'), []);
});

test('une page sans script est refusée', () => {
  assert.throws(() => lintApp('<html></html>'), /Aucun <script>/);
});

test('hors de tout fichier source, la remarque est rattachée à l\'enveloppe', () => {
  const marks = fileMarkers('ligne 1\n// ── js/core/00-a.js ──\n');
  assert.equal(sourceOf(marks, 1).file, 'OpenPilojet.html (enveloppe)');
  assert.deepEqual(sourceOf(marks, 4), { file: 'src/js/core/00-a.js', line: 2 });
});
