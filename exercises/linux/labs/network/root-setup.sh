#!/bin/bash
# Root exercise environment only (docker.sh root, check). Replaces the unreachable
# Ubuntu mirrors by a local file: repository, so "sudo apt-get update" does the
# same root-only work with no network: it takes the apt lock, writes the package lists.
set -eu
repo=/srv/lab-apt
rm -rf "$repo"; install -d -m 0755 "$repo"
pkg=$(mktemp -d)
mkdir -p "$pkg/lab-hello/DEBIAN" "$pkg/lab-hello/usr/share/lab-hello"
cat > "$pkg/lab-hello/DEBIAN/control" <<C
Package: lab-hello
Version: 1.0
Section: misc
Priority: optional
Architecture: all
Maintainer: Lab <lab@example.invalid>
Description: Sample package of the local lab repository
C
echo "hello from the lab repository" > "$pkg/lab-hello/usr/share/lab-hello/hello.txt"
dpkg-deb --build "$pkg/lab-hello" "$repo/lab-hello_1.0_all.deb" >/dev/null
rm -rf "$pkg"
( cd "$repo" && dpkg-scanpackages --multiversion . /dev/null > Packages 2>/dev/null && gzip -kf Packages )
# only the local repository: no archive.ubuntu.com
mkdir -p /etc/apt/sources.list.d.lab-disabled
for f in /etc/apt/sources.list /etc/apt/sources.list.d/*; do
    [ -f "$f" ] && mv "$f" /etc/apt/sources.list.d.lab-disabled/
done
echo "deb [trusted=yes] file:$repo ./" > /etc/apt/sources.list.d/lab.list
