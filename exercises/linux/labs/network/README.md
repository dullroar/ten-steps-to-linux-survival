# Network lab

Run me when: you practise or check the examples of `Step07.md` ("The Whole Wide World"), or you reuse the SSH peer in another lab.

Every printed command of the chapter runs against a real local counterpart: `ssh`, `scp` and `rsync` talk to a real `sshd` on another container, `smbclient` to a real `smbd`, `curl`, `wget`, `lynx` and `telnet` to a real web server, `email` and `telnet` to a real SMTP server that keeps what it receives, `dig` to a real resolver, `whois` to a real WHOIS server. Nothing leaves the lab. The names the book uses (`google.com`, `www.yahoo.com`, `foocorp.com`, `winbox`, `smtp`, `remotehost`, `remoteserver`, `mysite.com`) resolve to these local endpoints, so the commands run as printed.

## Start

From the book directory on the host:

| Command | What you get |
| --- | --- |
| `bash exercises/linux/env/docker.sh shell network` | The reader's shell (user `learner`, no capabilities, no `sudo`), the services below and the SSH peer. `lab list network` lists the lessons. |
| `bash exercises/linux/env/docker.sh root --as learner network` | The same, with `sudo` for `learner` and a local `file:` apt repository, for `sudo apt-get update`. |
| `bash exercises/linux/env/docker.sh check network` | The replay of all rows, the legacy cases and the results check. |

Inside the container, `lab prepare network LESSON` sets up the state of a lesson (it is safe to repeat, and no lesson needs another). The replay calls the same command.

| Lesson | State it leaves |
| --- | --- |
| `clean` | The files the chapter's Try-it boxes create in `~/practice` are gone, so they can be run again. |
| `ssh-keys` | `~/.ssh` holds the lab key and the host key of `remoteserver` and `mysite.com` (not of `remotehost`): `ssh myuser@remoteserver` logs in with no question. |
| `ssh-first-connection` | No key and no `known_hosts`: `ssh myuser@remotehost` asks about the fingerprint, then for the password `mypassword`. |
| `forget-hosts` | Only `known_hosts` is deleted (reset the first-connection question; the key stays). |
| `foocorp-harmless`, `foocorp-bad-script`, `foocorp-good-script` | What `http://foocorp.com/installs/install.sh` serves: a script that only prints a line (the default), the book's bad script (read it, never run it), the book's good script. |
| `smb-download` | An empty `~/practice/winbox-downloads` to use as the current directory for `smbclient`. |
| `email` | `~/practice/badfiles.csv`. |
| `scp` | `~/practice/myfiles/{a.txt,sub/b.txt}` and the key login; `/home/myuser` on the peer has neither file. |
| `rsync-remote` | `~/dev/website` (index.html, css/site.css, .git/config, .bak) and, on the peer, `public_html` with an old index.html and extra.txt. |
| `rsync-local` | `~/dev/website` and `/var/nginx/staging/website` holding extra.txt. |

## What runs where

| Name | Endpoint | Real server |
| --- | --- | --- |
| `google.com`, `yahoo.com`, `www.yahoo.com` | 127.0.0.2 | HTTP/1.1 server on port 80 (a small Python server, a stand-in page with the Google links and search box, so `lynx` shows a page like the book's). Log: `/var/log/lab/web-google.access` |
| `foocorp.com` | 127.0.0.3 | the same server, docroot `/srv/lab-web/foocorp`; the install script is owned by `learner`. Log: `/var/log/lab/web-foocorp.access` |
| `winbox` | 127.0.0.4 port 445 | Samba `smbd`; share `myshare` (account `myuser`, password `mypassword`); `configs/app.config`, `configs/web.config`, `configs/readme.txt` |
| `smtp` | 127.0.0.5 port 25 | `aiosmtpd` sink: accepts everything, delivers nothing. Messages stay in `/var/spool/lab-smtp` (`0001.eml` and the envelope `0001.env`), readable by everyone |
| `whois` for `.com` | 127.0.0.6 port 43 | a small WHOIS server; `/etc/whois.conf` sends `.com` there. Queries are logged in `/var/log/lab/whois-queries.log`. The record is a fixture shaped like the book's |
| DNS | 127.0.0.1 port 53 | `dnsmasq`: answers the names above, forwards other names (the peer) to the container's resolver. `/etc/resolv.conf` names it |
| `remotehost`, `remoteserver`, `mysite.com` | the SSH peer, port 22 | a second container on the private lab network (`peers/remotehost`): `sshd` with a fresh host key at every start, accounts `learner` (password `learnerpw`) and `myuser` (password `mypassword`), the lab key accepted for both, `rsync` installed |

The lab passwords and the lab key (`/opt/lab/network/id_lab`) are public on purpose. They only open disposable endpoints inside the lab network. The peer never has a route out.

## Reuse the SSH peer from another lab

The launcher reads peers only from the lab's own `peers/` folder (`docker.sh` `peers_up`), so a peer cannot be shared by name. Another lab (for example `start`) makes a four-file definition that runs this one in its own peer container. It edits nothing here:

```
labs/start/peers/remotehost/peer.conf    a copy of labs/network/peers/remotehost/peer.conf
labs/start/peers/remotehost/start        #!/bin/bash
                                         exec /book/exercises/linux/labs/network/peers/remotehost/start "$@"
labs/start/peers/remotehost/ready        the same with ready
labs/start/peers/remotehost/stop         the same with stop
```

(all executable). The scripts do not depend on the group name; they use only `LAB_SERVICE_DIR`. The learner side is the lesson `lab prepare network ssh-keys` (login with no question), `ssh-first-connection` or `forget-hosts` (the first-connection question). Those lessons are found by any group, because every lab is baked into the image, and they need only the peer. Docker's own resolver answers `remotehost`, `remoteserver` and `mysite.com` on the lab network, so the other lab needs no DNS service. Tested with a throw-away group that had only these four files.

## Adaptations (the printed commands are not changed)

| What | Why |
| --- | --- |
| Names resolve to lab endpoints (above). | No external network at runtime. |
| `email` is built from source. | Ubuntu 24.04 has no package. `build.sh` downloads the upstream `deanproxy/eMail` commit `fe8acf47` (3.2.3-git) and its `dlib` commit `dbf21342`, checks the SHA-256 sums, builds with `-fcommon` (the 2019 sources define globals in a header) and installs to `/usr/local`. The program is unchanged and sends the message over SMTP to the sink. |
| `ping` runs as `learner`. | `runtime.conf`: `sysctl net.ipv4.ping_group_range=0 2147483647` (allowed by the contract: ICMP echo sockets without a capability) and `build.sh` removes the file capability of `/usr/bin/ping` (a learner session has an empty bounding set). No capability is granted. |
| `apt-get update` as `learner` fails as printed. | The image build deletes `/var/lib/apt/lists/*`; `services/05-apt` restores the lock file and `partial` directory with their usual owners, so the failure is "could not open lock file" and not "directory missing". The output has two `E:` lines (current apt) where the 2015 text has four. |
| `sudo apt-get update` runs against a local `file:` repository. | `root-setup.sh` (root exercise environment only) moves the Ubuntu sources away and writes `/etc/apt/sources.list.d/lab.list` for `/srv/lab-apt` (one small package). The output lists `file:/srv/lab-apt` where the book lists Linux Mint and Ubuntu mirrors. |
| `/etc/hosts`: the `::1` line no longer carries the name `localhost`. | So that `getent hosts localhost` prints `127.0.0.1 localhost`, as the book's check says (the stock container prints only `::1`). `services/10-dns` does it and its `stop` restores the file. |
| The scripts of `foocorp.com`. | The server serves one file. The default and `foocorp-harmless` are a script that only prints `bad guy: this line could have deleted your files`, the one the book's pipe examples run. The book's `rm -rf /*` script is served only after `lab prepare network foocorp-bad-script`; the replay only fetches and displays it. `replay.py` refuses to run a command that executes a script (`| bash`, `./`, `sh`, `source`) while the served or the local `install.sh` holds the bad text. |
| `smbclient` prints its `getting file` lines on standard error. | Real behaviour; the replay asserts on stderr. |
| `lynx http://google.com` shows a different page. | The stand-in page has the same links (Search, Images, ...) and search box; the help line `(NORMAL LINK) Use right-arrow or <return> to activate.` is the same. |
| `ssh` shows an ED25519 SHA256 fingerprint and `(yes/no/[fingerprint])`. | Modern OpenSSH; the book's text is from 2015. The question and the password prompt are the same. |
| Key login for `ssh myuser@remoteserver`. | The printed command asks for credentials. With the lesson `ssh-keys` the lab key answers; the password path is the `ssh-first-connection` lesson (`myuser@remotehost`). |

## The replay

`replay.sh` calls `replay.py`, which reads `scenarios.txt`, the table of ordered scenarios (their names are the `binding` of the catalog rows) and rows (catalog IDs). The command of a row is taken from the line numbers of the catalog row (`cur_loc`), so it is the text the chapter prints (prompt removed); a row writes `cmd` only where the catalog row has no command of its own (a Try-it box, a prose variation, a check). The expected exit status comes from the catalog.

- A scenario starts with `lab prepare network LESSON` as `learner`. It runs its rows in one persistent shell, so `cd`, `$server`, `exec 3<>...` and background jobs carry over as in the book. Standard output and standard error of each row go to separate files.
- A `session=tty` row runs in an interactive login shell on a real terminal (tmux, `TERM=xterm`) and asserts the screen text: `ping` then Ctrl-C, `lynx`, `telnet`, `ssh`.
- The user is `learner` with no capabilities and `no_new_privs`, like the reader's shell. Only `network/apt-sudo` uses the privileged learner (sudo works).
- Assertions are in the table: output text, files and their bytes, state on the peer (through `ssh`), the captured mail (`mailcheck.py`), server logs, listening sockets and the exit status at that point. `setup` and `rootsetup` lines are harness lines that restore the start state of a row (for example emptying a log) and are not reader actions. `NETLAB_ONLY=scenario,scenario` and `NETLAB_DUMP=file` help when debugging inside a container.

Fixtures the replay uses come from `build.sh` (key pair, `email`, staging directory), the services, `root-setup.sh` and the lessons above, never from the replay alone.

## The account `myuser` is shared with the files lab

The files lab's `build.sh` makes `myuser` (group `mygroup`, home `/home/myuser`) in the common image. `lib/accounts.sh` makes the account only when it is missing, and the Samba share and the SSH peer use whatever primary group the account has (`id -gn myuser`). Do not assume a group named `myuser`: the first merged run of `check network` failed with `install: invalid group 'myuser'` in `services/50-smb/start` for that reason.
