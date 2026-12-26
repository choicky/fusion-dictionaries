#!/usr/bin/env bash
# Run once from the scratch directory after the overlap filter is complete.
set -euo pipefail
test -s training.json
test "$(sha256sum train.txt | cut -d' ' -f1)" = "$(python3 -c 'import json; print(json.load(open("training.json"))["sha256"])')"
for model in Wide Compact; do
    test "$(df --output=avail -B1 . | tail -1)" -gt 80000000000
    test ! -e "$model.lm"
    if [[ $model = Wide ]]; then
        prune=(0 0 1)
    else
        prune=(0 2 4)
    fi
    kenbuild/lmplz -o 3 -S 2G -T "$PWD/tmp" --prune "${prune[@]}" <train.txt >"$model.arpa"
    prefix/bin/libime_slm_build_binary -s -a 22 -q 4 trie "$model.arpa" "$model.lm"
done
