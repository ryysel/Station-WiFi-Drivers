#!/bin/sh
# Download only the pinned open source trees. Never build or install anything.
set -eu
cd "$(dirname "$0")/.."
mkdir -p work
while read -r name project ref; do
    dir=work/$name
    if [ ! -e "$dir" ]; then
        git init -q "$dir"
        git -C "$dir" remote add origin "https://github.com/$project.git"
    fi
    [ "$(git -C "$dir" remote get-url origin)" = "https://github.com/$project.git" ]
    if ! git -C "$dir" cat-file -e "$ref^{commit}" 2>/dev/null; then
        git -C "$dir" fetch --no-tags --depth=1 origin "$ref"
    fi
    git -C "$dir" checkout --detach "$ref"
done <refs.tsv
