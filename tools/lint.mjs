/**
 * Linter d’OpenPilojet (ESLint) : analyse le script assemblé et renvoie chaque remarque vers son fichier source.
 *
 * Rôle : les fichiers de src/js/ sont concaténés par tools/build.py dans une seule fonction (une seule portée) ; une
 * fonction déclarée dans un fichier est utilisée dans un autre. Analysés un par un, ils produiraient des « non défini »
 * et des « jamais utilisé » à tort. On analyse donc le <script> d’OpenPilojet.html tel qu'il est livré, puis on retrouve le
 * fichier et la ligne d'origine grâce aux en-têtes « // ── js/… ── » que build.py place avant chaque fichier.
 * Les fichiers Node du dépôt (tools/*.mjs, tests/**\/*.mjs) sont analysés à part, par eslint.config.mjs (`npx eslint .`).
 *
 * Entrée : OpenPilojet.html à jour (lancer d'abord python3 tools/build.py ; la CI contrôle sa fraîcheur avant).
 * Sortie : une ligne par remarque « src/js/…:ligne:colonne  règle  message » ; code de sortie 1 s'il y en a au moins une.
 * Limite : une remarque placée dans l'enveloppe ajoutée par build.py (hors de tout fichier) est signalée sur OpenPilojet.html.
 * Usage : node tools/lint.mjs   (ou npm run lint, qui lance aussi eslint sur les fichiers Node)
 */
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
import { Linter } from 'eslint';
import js from '@eslint/js';
import globals from 'globals';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');

/** Règles de l'application : les recommandées d'ESLint, en script de navigateur (pas de module, pas d'import). */
export const APP_CONFIG = [
  js.configs.recommended,
  {
    languageOptions: { ecmaVersion: 2024, sourceType: 'script', globals: globals.browser },
    linterOptions: { reportUnusedDisableDirectives: 'error' },
  },
];

/** Repère, dans le script assemblé, la ligne de chaque en-tête de fichier : [{ line, file }] par ordre croissant. */
export function fileMarkers(code) {
  const marks = [];
  code.split('\n').forEach((text, i) => {
    const m = /^\/\/ ── (js\/[^\s]+) ──$/.exec(text);
    if (m) marks.push({ line: i + 1, file: `src/${m[1]}` });
  });
  return marks;
}

/** Fichier et ligne d'origine d'une ligne du script assemblé (le code d'un fichier commence juste après son en-tête). */
export function sourceOf(marks, line) {
  let found = null;
  for (const m of marks) { if (m.line < line) found = m; else break; }
  return found ? { file: found.file, line: line - found.line } : { file: 'OpenPilojet.html (enveloppe)', line };
}

/** Analyse le script de la page donnée ; renvoie les remarques déjà rattachées à leur source. */
export function lintApp(html) {
  // Casse ignorée, comme en HTML (alerte CodeQL js/bad-tag-filter du 9 décembre 2026 ; tests/test_lint.mjs).
  const m = /<script>([\s\S]*?)<\/script>/i.exec(html);
  if (!m) throw new Error('Aucun <script> dans OpenPilojet.html');
  const code = m[1];
  const marks = fileMarkers(code);
  return new Linter({ configType: 'flat' }).verify(code, APP_CONFIG)
    .map(msg => ({ ...sourceOf(marks, msg.line), column: msg.column, rule: msg.ruleId || 'syntaxe', message: msg.message }));
}

function main() {
  const found = lintApp(readFileSync(join(ROOT, 'OpenPilojet.html'), 'utf8'));
  for (const f of found) console.log(`${f.file}:${f.line}:${f.column}  ${f.rule}  ${f.message}`);
  console.log(found.length ? `\n${found.length} remarque(s) dans l'application.` : 'Application : aucune remarque ESLint.');
  return found.length ? 1 : 0;
}

if (process.argv[1] && fileURLToPath(import.meta.url) === process.argv[1]) process.exitCode = main();
