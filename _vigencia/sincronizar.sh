#!/usr/bin/env bash
# Sincroniza o fork advmikerosa/leis com o original ctresb/leis, sem tocar em _vigencia/.
#
# Uso (na raiz do clone do fork, branch main):  bash _vigencia/sincronizar.sh
#
# Saída na última linha:
#   SEM_NOVIDADE <sha>          o original não mudou desde a última sincronização
#   SINCRONIZADO <ant> <novo>   commit de sincronização criado localmente (falta gerar o índice e enviar)
#   JA_SINCRONIZADO <novo>      o fork já tem o conteúdo do original (falta só gerar o índice)
#   DIVERGENCIA                 o fork tem mudanças fora de _vigencia/: nada foi feito, decisão do Mike
#
# Como funciona: o commit criado tem dois pais (o fork e o original) e a árvore do original
# com a pasta _vigencia/ do fork por cima. Equivale a um merge em que o fork só contribui
# com _vigencia/, e dispensa histórico profundo no clone raso.
set -euo pipefail
UP=https://github.com/ctresb/leis
cd "$(git rev-parse --show-toplevel)"

ANT=$(python3 -I -c 'import json;print(json.load(open("_vigencia/estado.json")).get("commit_upstream",""))')
NOVO=$(git ls-remote "$UP" refs/heads/main | cut -f1)
[ -n "$NOVO" ] || { echo "ERRO: não foi possível ler o original"; exit 2; }

if [ "$ANT" = "$NOVO" ]; then
  echo "SEM_NOVIDADE $NOVO"
  exit 0
fi

git fetch --quiet --depth 1 "$UP" main
[ "$(git rev-parse FETCH_HEAD)" = "$NOVO" ] || { echo "ERRO: o original mudou durante a coleta"; exit 2; }

# Fork já sincronizado por outro meio (ex.: botão "Sync fork" no GitHub): só falta o índice.
if git diff --quiet "$NOVO" HEAD -- . ':(exclude)_vigencia'; then
  echo "JA_SINCRONIZADO $NOVO"
  exit 0
fi

# Trava: fora de _vigencia/, o fork tem de ser idêntico ao original da última sincronização.
if [ -n "$ANT" ]; then
  git fetch --quiet --depth 1 "$UP" "$ANT"
  if ! git diff --quiet "$ANT" HEAD -- . ':(exclude)_vigencia'; then
    git diff --stat "$ANT" HEAD -- . ':(exclude)_vigencia' | tail -20
    echo "DIVERGENCIA"
    exit 3
  fi
fi

IDX=$(mktemp -u)
GIT_INDEX_FILE="$IDX" git read-tree "$NOVO"
GIT_INDEX_FILE="$IDX" git read-tree --prefix=_vigencia/ "HEAD:_vigencia"
ARVORE=$(GIT_INDEX_FILE="$IDX" git write-tree)
rm -f "$IDX"

C=$(git commit-tree "$ARVORE" -p HEAD -p "$NOVO" \
  -m "Sincroniza com ctresb/leis (${NOVO:0:12})" \
  -m "Árvore do original em ${NOVO:0:12}, com _vigencia/ do fork preservada.")
git reset --quiet --hard "$C"
echo "SINCRONIZADO $ANT $NOVO"
