#!/usr/bin/env bash
# Copia REGOLE-COMUNI.md di questo repo nei repo dei progetti, oppure controlla che le copie siano uguali.
#
#   bash strumenti/sincronizza.sh ../moraltorturemachineapp ../humanchess ...            copia e dice cosa è cambiato
#   bash strumenti/sincronizza.sh --controlla ../moraltorturemachineapp ../humanchess ... solo controlla (esce con 1)
#
# Non fa commit: in ogni repo il commit lo fa la sessione con l'utente, con le altre modifiche del caso.
set -euo pipefail
FONTE="$(cd "$(dirname "$0")/.." && pwd)/REGOLE-COMUNI.md"
SOLO_CONTROLLO=0
if [ "${1:-}" = "--controlla" ]; then SOLO_CONTROLLO=1; shift; fi
[ $# -gt 0 ] || { echo "Indica almeno un repo." >&2; exit 2; }

DIVERSI=0
for REPO in "$@"; do
  if [ ! -d "$REPO/.git" ]; then echo "$REPO: non è un repo git" >&2; DIVERSI=1; continue; fi
  COPIA="$REPO/REGOLE-COMUNI.md"
  if [ -f "$COPIA" ] && cmp -s "$FONTE" "$COPIA"; then echo "$REPO: già aggiornato"; continue; fi
  if [ "$SOLO_CONTROLLO" = 1 ]; then echo "$REPO: copia diversa o assente"; DIVERSI=1; continue; fi
  cp "$FONTE" "$COPIA"
  echo "$REPO: copiato ($(sed -n 's/^Versione \([0-9-]*\).*/\1/p' "$FONTE" | head -1))"
  grep -q '^@REGOLE-COMUNI\.md' "$REPO/CLAUDE.md" 2>/dev/null \
    || echo "$REPO: attenzione, CLAUDE.md non richiama @REGOLE-COMUNI.md"
done
exit "$DIVERSI"
