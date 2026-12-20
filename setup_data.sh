#!/usr/bin/env bash
# Download the third-party data the analysis needs, at the exact versions used in the paper.
#   - UD_Arabic-PADT (gold diacritics + trees)            -> src/data/UD_Arabic-PADT
#   - CATT repository (CATT test set + published outputs) -> src/nat/src/catt
#   - Farasa repository (WikiNews test set)               -> src/nat/src/Farasa
#   - Sadeed repository (SadeedDiac-25)                   -> src/nat/src/Sadeed
#   - CAMeL Tools data: CALIMA-MSA morphology database    -> src/camel_data
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; S="$HERE/src"
get(){ url=$1; dir=$2; commit=$3
  if [ -d "$dir/.git" ]; then echo "exists: $dir"; else git clone -q "$url" "$dir"; fi
  git -C "$dir" checkout -q "$commit"; echo "$(basename "$dir") @ $(git -C "$dir" rev-parse --short HEAD)"; }
mkdir -p "$S/data" "$S/nat/src"
get https://github.com/UniversalDependencies/UD_Arabic-PADT "$S/data/UD_Arabic-PADT" 30c8a6fc7f16adee5b2986632d3786b56aef2e6c
get https://github.com/abjadai/catt                         "$S/nat/src/catt"          8d5330499feb85f6625e6af632141ed2ed6065fd
get https://github.com/kdarwish/Farasa                     "$S/nat/src/Farasa"        d1fa27050cee4af81b47b6f39ac671cefb22e049
get https://github.com/misraj-ai/Sadeed                    "$S/nat/src/Sadeed"        b00fe29c96fe3ce93ea38ddcb221a6ef0c63fe3b
export CAMELTOOLS_DATA="${CAMELTOOLS_DATA:-$S/camel_data}"; mkdir -p "$CAMELTOOLS_DATA"
camel_data -i morphology-db-msa-r13
echo "done. Optional, only to re-run the CAMeL BERT diacritizer itself: camel_data -i disambig-bert-unfactored-msa"
