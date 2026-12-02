#!/bin/bash
# Build-time inputs of the network lab. Runs as root in the common image.
#  - unprivileged ping (the capability is replaced by net.ipv4.ping_group_range, see runtime.conf)
#  - a lab-only SSH key pair: the public half is accepted by the SSH peer
#  - the real upstream "email" program (it has no Ubuntu package), built from
#    source archives pinned by checksum
#  - /var/nginx/staging/website, the book's local rsync target
set -eu
out=${LAB_OUT:?}

# --- ping without a capability
if command -v setcap >/dev/null; then setcap -r /usr/bin/ping 2>/dev/null || true; fi
getcap /usr/bin/ping 2>/dev/null | grep -q . && { echo "build: ping still has a capability" >&2; exit 1; } || true

# --- lab key pair (not a secret: it only opens the disposable SSH peer)
ssh-keygen -q -t ed25519 -N '' -C lab-network-key -f "$out/id_lab"
cp "$out/id_lab.pub" "$out/authorized_keys"
chmod 0644 "$out/id_lab" "$out/id_lab.pub" "$out/authorized_keys"

# --- email 3.2.3-git (https://github.com/deanproxy/eMail) and its dlib submodule
EMAIL_URL=https://codeload.github.com/deanproxy/eMail/tar.gz/fe8acf4789d1d60bec6b200ff87e4f589767e41f
EMAIL_SHA=b11a6c819cf4ebdd1eba49f8b3c74d0cf7b370af1f273df3f31009c32113cee5
DLIB_URL=https://codeload.github.com/deanproxy/dlib/tar.gz/dbf21342935981ddaf86898596136be129d11418
DLIB_SHA=d8a0f526a0c25a7ca7b0e20997bd124867ffa385940e7cdd3feed487e5397d63
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
curl -fsSL --retry 3 -o "$work/email.tgz" "$EMAIL_URL"
curl -fsSL --retry 3 -o "$work/dlib.tgz" "$DLIB_URL"
echo "$EMAIL_SHA  $work/email.tgz" | sha256sum -c -
echo "$DLIB_SHA  $work/dlib.tgz" | sha256sum -c -
mkdir "$work/src"
tar xzf "$work/email.tgz" -C "$work/src" --strip-components=1
tar xzf "$work/dlib.tgz" -C "$work/src/dlib" --strip-components=1
# -fcommon: the 2019 sources define globals in a header; current gcc defaults to -fno-common.
( cd "$work/src" && CFLAGS="-O2 -fcommon" ./configure --prefix=/usr/local --sysconfdir=/etc >/dev/null && make >/dev/null && make install >/dev/null )
command -v email >/dev/null

# --- the book's local rsync target, writable by the learner
install -d -o learner -g learner -m 0755 /var/nginx /var/nginx/staging /var/nginx/staging/website
