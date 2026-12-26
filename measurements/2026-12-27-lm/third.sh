#!/usr/bin/env bash
set -euo pipefail
M=$(dirname "$(realpath "$0")")
test "$(df --output=avail -B1 . | tail -1)" -gt 80000000000
test ! -e Simplified.lm
test "$(sha256sum train.txt | cut -d' ' -f1)" = "$(python3 -c 'import json; print(json.load(open("training.json"))["sha256"])')"
sha256sum -c "$M/opencc.sha256"
g++ -O2 "$M/simplify.cpp" -lopencc -o simplify
LC_ALL=C tr -d ' ' < train.txt | ./simplify | python3 -B "$M/simplified.py"
kenbuild/lmplz -o 3 -S 2G -T "$PWD/tmp" --prune 0 1 2 <simplified.txt >Simplified.arpa
prefix/bin/libime_slm_build_binary -s -a 22 -q 4 trie Simplified.arpa Simplified.lm
