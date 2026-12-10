/**
 * Configuration ESLint des fichiers Node du dépôt : outils (tools/*.mjs) et tests (tests/**\/*.mjs).
 * Le code de l'application (src/js/) n'est pas analysé ici, mais assemblé, par tools/lint.mjs : ses fichiers partagent
 * une seule portée une fois concaténés (voir l'en-tête de tools/lint.mjs). `npm run lint` lance les deux.
 */
import js from '@eslint/js';
import globals from 'globals';

export default [
  { ignores: ['node_modules/', 'src/', 'OpenPilojet.html'] },
  js.configs.recommended,
  {
    files: ['**/*.mjs'],
    languageOptions: { ecmaVersion: 2024, sourceType: 'module', globals: globals.node },
    linterOptions: { reportUnusedDisableDirectives: 'error' },
  },
];
