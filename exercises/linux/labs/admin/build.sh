#!/bin/bash
# Build-time inputs of the admin lab. Runs as root in the common image. Network is allowed.
#  - /opt/lab/admin/repo: a tiny local apt repository (Packages index) of REAL Ubuntu packages
#    fetched now: traceroute (the layer purges it from the admin environment, so the book's
#    `apt-get install traceroute` has something to install) and the packages the installrdp
#    script installs that this image does not have (libcunit1-dev and what it needs).
#  - /opt/lab/admin/somesoftware.deb: a real package built with dpkg-deb for `dpkg -i`.
#  - /opt/lab/admin/FreeRDP.git: a local bare Git repository with a small CMake project that
#    stands in for the dead git://github.com/FreeRDP/FreeRDP.git (see fixtures/FreeRDP).
set -eu
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
out=${LAB_OUT:?}
export DEBIAN_FRONTEND=noninteractive
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT

# --- the local apt repository
repo=$out/repo
install -d -m 0755 "$repo" "$work/arch/partial"
apt-get update
( cd "$work" && apt-get download traceroute )
apt-get -o Dir::Cache::archives="$work/arch" install --download-only -y --no-install-recommends libcunit1-dev
cp "$work"/traceroute_*.deb "$work"/arch/*.deb "$repo"/
( cd "$repo" && dpkg-scanpackages --multiversion . /dev/null > Packages 2>/dev/null && gzip -kf Packages )
grep -q '^Package: traceroute$' "$repo/Packages"
grep -q '^Package: libcunit1-dev$' "$repo/Packages"

# --- somesoftware.deb: package somesoftware 1.0 with one program
pkg=$work/somesoftware
install -d "$pkg/DEBIAN" "$pkg/usr/local/bin"
cat > "$pkg/DEBIAN/control" <<C
Package: somesoftware
Version: 1.0
Section: misc
Priority: optional
Architecture: all
Maintainer: Lab <lab@example.invalid>
Description: Sample package for the book's dpkg -i example
 Installs one program, somesoftware, that prints its name and version.
C
printf '#!/bin/sh\necho "somesoftware 1.0"\n' > "$pkg/usr/local/bin/somesoftware"
chmod 0755 "$pkg/usr/local/bin/somesoftware"
dpkg-deb --root-owner-group --build "$pkg" "$out/somesoftware.deb" >/dev/null

# --- the local FreeRDP stand-in repository
src=$work/src
cp -r "$here/fixtures/FreeRDP" "$src"
git -C "$src" init -q -b master
git -C "$src" -c user.name=Lab -c user.email=lab@example.invalid add -A
git -C "$src" -c user.name=Lab -c user.email=lab@example.invalid commit -q -m "FreeRDP stand-in for the book's installrdp script"
git clone -q --bare "$src" "$out/FreeRDP.git"
git -C "$out/FreeRDP.git" update-server-info
chmod -R a+rX "$out"
