#!/usr/bin/env bash
# Controllo unico del progetto: va lanciato prima di ogni commit e lo usa la pubblicazione automatica.
# Solo una persona può cambiarlo (REGOLE-COMUNI.md): una passata non deve poter indebolire i controlli.
set -euo pipefail
cd "$(dirname "$0")/.."

# Installazione bloccata sulle versioni salvate
pnpm install --frozen-lockfile

# Prove e build
pnpm test
pnpm run build

# Prove nel browser: obbligatorie in GitHub Actions (CI=true), saltate se qui non c'è Chrome
if command -v google-chrome > /dev/null; then
  : # node prove/browser.mjs
elif [ -n "${CI:-}" ]; then
  echo "Chrome manca in CI" >&2; exit 1
else
  echo "Prova nel browser saltata: Chrome non disponibile qui."
fi
