#!/bin/bash
# Build-time inputs of the start lab. Runs as root in the common image (LAB_OUT=/opt/lab/start).
#  - the fixture Git repository for the printed `git clone`: a miniature book repository
#    (the files that the following printed commands in Step-1.md need), built from the
#    baked book in /book. The image holds no project Git history; this repository has one
#    commit and is owned by learner so that a clone from it needs no Git trust settings.
set -eu
out=${LAB_OUT:?}
src=/book
name=ten-steps-to-linux-survival
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
tree=$work/$name
mkdir -p "$tree/exercises/linux/cases" "$tree/samples"
cp "$src/exercises/linux/workspace.sh" "$src/exercises/linux/verify.py" "$src/exercises/linux/inventory.tsv" "$tree/exercises/linux/"
cp -r "$src/exercises/linux/cases/intro" "$tree/exercises/linux/cases/intro"
cp "$src/samples/setup" "$tree/samples/setup"
cp "$src/Step-1.md" "$tree/Step-1.md"
export GIT_AUTHOR_NAME="Book fixture" GIT_AUTHOR_EMAIL=book-fixture@example.invalid
export GIT_COMMITTER_NAME="Book fixture" GIT_COMMITTER_EMAIL=book-fixture@example.invalid
git -C "$tree" init -q -b main
git -C "$tree" add -A
git -C "$tree" commit -q -m "Miniature book repository for the start lab"
git clone -q --bare "$tree" "$out/$name.git"
git -C "$out/$name.git" symbolic-ref HEAD refs/heads/main
chown -R learner:learner "$out/$name.git"
git -c safe.directory="$out/$name.git" -C "$out/$name.git" log --oneline | grep -q .
