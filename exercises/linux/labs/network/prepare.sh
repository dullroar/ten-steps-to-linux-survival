#!/bin/bash
# Lesson entry point of the network lab: prepare.sh --list | prepare.sh [LESSON]
# Runs as the learner in ~/practice (lab prepare network [LESSON]). Safe to repeat.
# Every lesson says what it leaves behind; none relies on another lesson.
set -u
lab=/opt/lab/network
home=${HOME:-/home/learner}
website_files() { # ~/dev/website as the rsync examples expect it
    rm -rf "$home/dev/website"
    mkdir -p "$home/dev/website/css" "$home/dev/website/.git"
    echo "<h1>home</h1>" > "$home/dev/website/index.html"
    echo "body {}" > "$home/dev/website/css/site.css"
    echo "[core]" > "$home/dev/website/.git/config"
    echo "backup" > "$home/dev/website/.bak"
}
ssh_keys() { # the lab key as ~/.ssh/id_ed25519
    mkdir -p "$home/.ssh" && chmod 700 "$home/.ssh"
    install -m 0600 "$lab/id_lab" "$home/.ssh/id_ed25519"
    install -m 0644 "$lab/id_lab.pub" "$home/.ssh/id_ed25519.pub"
}
known_hosts() { # NAME... : record the CURRENT host key of the SSH peer under these names
    local t; t=$(mktemp)
    ssh-keyscan -T 5 -t ed25519 "$@" > "$t" 2>/dev/null
    [ -s "$t" ] || { rm -f "$t"; echo "prepare: the SSH peer does not answer (is the lab running?)" >&2; return 1; }
    mkdir -p "$home/.ssh" && chmod 700 "$home/.ssh"
    install -m 0644 "$t" "$home/.ssh/known_hosts"; rm -f "$t"
}
foocorp() { # KIND : what http://foocorp.com/installs/install.sh serves
    local f=/srv/lab-web/foocorp/installs/install.sh
    case $1 in
        harmless) printf '%s\n' '#!/bin/bash' "# I'm a script from a bad guy, check out the next line!" 'echo "bad guy: this line could have deleted your files"' > "$f" ;;
        bad)      printf '%s\n' '#!/bin/bash' "# I'm a script from a bad guy, check out the next line!" 'rm -rf /*' > "$f" ;;
        good)     printf '%s\n' '#!/bin/bash' "# I'm a script from a good guy." '# Do some stuff...' > "$f" ;;
    esac
}
ssh_remote() { ssh -o BatchMode=yes myuser@mysite.com "$@"; }
case ${1:-help} in
    --list) printf '%s\n' clean ssh-keys ssh-first-connection forget-hosts foocorp-harmless foocorp-bad-script foocorp-good-script smb-download email scp rsync-remote rsync-local ;;
    clean)
        # Removes what the book's Try-it boxes of this chapter create, so that they can be run again.
        rm -rf locked.txt install.sh foocorp www fakesmtp.py website staging myfiles badfiles.csv winbox-downloads
        echo "prepared network/clean: the Try-it files of the network chapter are gone" ;;
    ssh-keys)
        # ~/.ssh holds the lab key and knows the host key of remoteserver and mysite.com (not remotehost).
        ssh_keys && known_hosts remoteserver mysite.com && echo "prepared network/ssh-keys: key login to myuser@remoteserver and myuser@mysite.com works" ;;
    ssh-first-connection)
        # No key and an empty known_hosts: ssh asks about the host key, then for the password (myuser: mypassword).
        rm -f "$home/.ssh/id_ed25519" "$home/.ssh/id_ed25519.pub" "$home/.ssh/known_hosts"
        echo "prepared network/ssh-first-connection: ssh myuser@remotehost shows the fingerprint question and asks for the password mypassword" ;;
    forget-hosts)
        # Forget every host key; keep the key pair. The next ssh to any lab host asks the first-connection question.
        rm -f "$home/.ssh/known_hosts"
        echo "prepared network/forget-hosts: known_hosts is gone" ;;
    foocorp-harmless) foocorp harmless && echo "prepared network/foocorp-harmless: foocorp.com serves a script that only prints a line" ;;
    foocorp-bad-script) foocorp bad && echo "prepared network/foocorp-bad-script: foocorp.com serves the book's bad script. Read it, never run it" ;;
    foocorp-good-script) foocorp good && echo "prepared network/foocorp-good-script: foocorp.com serves the book's good script" ;;
    smb-download)
        # An empty ~/practice/winbox-downloads to use as the current directory.
        rm -rf winbox-downloads && mkdir winbox-downloads && echo "prepared network/smb-download: empty ~/practice/winbox-downloads" ;;
    email)
        printf 'file,problem\nb1.dat,checksum\n' > badfiles.csv && echo "prepared network/email: ~/practice/badfiles.csv (two CSV lines)" ;;
    scp)
        ssh_keys && known_hosts remoteserver mysite.com || exit 1
        rm -rf myfiles && mkdir -p myfiles/sub && printf 'alpha file\n' > myfiles/a.txt && printf 'beta file in a folder\n' > myfiles/sub/b.txt
        ssh_remote 'rm -rf a.txt sub' || exit 1
        echo "prepared network/scp: ~/practice/myfiles holds a.txt and sub/b.txt; /home/myuser on the peer has neither" ;;
    rsync-remote)
        # ~/dev/website locally; public_html on the peer holds an old index.html and extra.txt.
        ssh_keys && known_hosts remoteserver mysite.com || exit 1
        website_files
        ssh_remote 'rm -rf public_html && mkdir public_html && echo old > public_html/index.html && echo extra > public_html/extra.txt' || exit 1
        echo "prepared network/rsync-remote: ~/dev/website (index.html, css/site.css, .git/config, .bak); peer public_html holds index.html (old) and extra.txt" ;;
    rsync-local)
        # ~/dev/website as above; /var/nginx/staging/website holds extra.txt.
        website_files
        rm -rf /var/nginx/staging/website && mkdir -p /var/nginx/staging/website && echo extra > /var/nginx/staging/website/extra.txt
        echo "prepared network/rsync-local: ~/dev/website and /var/nginx/staging/website (extra.txt)" ;;
    help|*) echo "usage: prepare.sh --list | LESSON" >&2; [ "${1:-help}" = help ] && exit 0; exit 1 ;;
esac
