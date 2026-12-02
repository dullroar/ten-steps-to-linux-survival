# Lab: admin (Step10.md, Appendices.md)

Run me when: you work on the admin chapter (`Step10.md`), the appendix examples, or their replay.

The catalog (`../../coverage/catalog/admin.tsv`, 121 rows) lists what the book asks. The replay runs 119 bound rows (8 intended errors) in 16 scenarios (15 in the container, 1 on the host); two rows (reboot, shutdown) run on the host against a lab machine. Gate: `bash exercises/linux/env/docker.sh check admin`.

## For the reader

```sh
bash exercises/linux/env/docker.sh shell admin        # the practice shell (no sudo): which, find, locate, signals, status codes
bash exercises/linux/env/docker.sh root --as learner admin   # sudo works: apt-get, dpkg, updatedb, crontab -u, installrdp
bash exercises/linux/env/docker.sh root admin         # root at a `#` prompt: /etc/init.d/samba
bash exercises/linux/env/docker.sh machine up admin   # the lab machine (a real init); then: machine shell admin ... machine down admin
```

Inside: `lab list admin`, `lab prepare admin LESSON`, `lab reset`. Each lesson works in `~/practice/admin/LESSON` and does not depend on another.

| Lesson | Rows | State it makes |
| --- | --- | --- |
| `etc` | Step10 001-007, App 001-002 | empty scratch directory |
| `services` | 008-011 | (root env) starts samba, waits for port 445 |
| `packages` | 012-019 | (root env) scratch with `somesoftware.deb` |
| `which` | 020-025 | scratch |
| `locate` | 026-034 | scratch (the locate database was built at image build time) |
| `foo-book` | 035-038 | `~/foo`, mode 770, prints `foo ran` |
| `foo-try` | 039-046 | scratch |
| `cron` | 047-054 | scratch (root env for the last row) |
| `signals` | 057-071 | scratch |
| `status` | 072-102 | scratch holding an empty `foo` |
| `markdown` | App 004-006 | `one.md`, `two.md` for the grep chain |
| `chain` | App 007-016 | scratch |
| `installrdp` | App 017-019 | (root env) the container version of the script; runs `apt-get update` |
| `machine` | 055-056 | host side, see below |

## Image pieces

- Layer image (`absent.txt`, `packages.layer.txt`, `layer.sh`): `traceroute` is purged, so it is absent until `sudo apt-get install traceroute` installs it from the local repository. Adds `finit`, `finit-sysv`, `finit-plugins`, the account `otheruser`, `/etc/init.d/samba`, a loopback `smb.conf`, and puts `learner` in the groups `plocate` and `crontab` (the learner shell has `no_new_privs`, so the setgid bits of `locate` and `crontab` do nothing; the groups give the same access).
- `build.sh` (common image, network allowed): `/opt/lab/admin/repo` is a tiny `file:` apt repository (`Packages` index) of real Ubuntu packages: `traceroute` and `libcunit1-dev` (+ `libcunit1`); `somesoftware.deb` (built with `dpkg-deb`, installs `/usr/local/bin/somesoftware`); `FreeRDP.git`, a bare Git repository of the small CMake project in `fixtures/FreeRDP`.
- `root-setup.sh` (root environment and machine): the local repository becomes the only apt source. `sudoers`: passwordless sudo and `EDITOR`/`VISUAL` kept.
- No runtime.conf grant. `SYS_BOOT` is declared only by the machine (`machines/box/machine.conf`): the kernel checks it for `reboot(2)`; in the container's own PID namespace the call ends PID 1 only. No `--privileged`, never `SYSLOG`.

## How the replay works

`run.py` reads the scenario tables `scenarios/*.py` (copy of the files-lab engine with a `priv` user: the learner with sudo, and `T` rows). For every scenario it runs the reader's own `lab reset` and `lab prepare admin LESSON`, then runs rows in one persistent Bash per user (`learner` strict: empty capabilities, `no_new_privs`; `priv`; `root`), so `$?`, `$!` and `cd` carry. `T` rows and `K` rows run on a real pseudo-terminal (tmux, TERM xterm-256color, the reader's `bash -l`): all apt/dpkg rows (apt prints `Done` and asks `[Y/n]` on a terminal), `man`, `info`, and `sudo crontab -e -u otheruser` in real vi. Every row writes its own report line with its own command, status and assertion count.

- Packages: real `apt-get update/dist-upgrade/upgrade/--simulate/install/remove/purge` against the local repository; traceroute is asserted absent, then installed (real `.deb`), run (`traceroute -n -m 1 127.0.0.1`), removed, reinstalled and purged. `sudo dpkg -i somesoftware.deb` installs the real package and the program runs. A learner without sudo gets `Permission denied` (asserted).
- Services: `/etc/init.d/samba` is a real LSB-style script (start-stop-daemon) for the real `nmbd`/`smbd`. After each action the replay checks pid files (new PIDs), `/proc/PID/comm`, `pgrep`, `status` and the listening port 127.0.0.1:445.
- cron: `crontab -e` with `EDITOR=cat`; `sudo crontab -e -u otheruser` in vi, then `sudo crontab -l -u otheruser` shows the line and `crontab -l` for the learner still says no crontab.
- locate: `locate md5demo` finds nothing (exit 1) until `sudo updatedb`; then it prints the path.
- installrdp: a real build as root via `sudo bash ./installrdp`: `git clone` from the local bare repository, `apt-get install` from the local repository (libcunit1-dev installed for real, cmake finds it and builds `freerdp-tests`), `cmake`, `make`, `make install` (library into `/usr/local/lib/freerdp`, no RPATH), the `ld.so.conf.d` file, `ldconfig`, `xfreerdp --version`. The replay also removes the config file and runs `ldconfig`: the program then fails with `libfreerdp.so.1: cannot open shared object file`; it restores the file. The fixture script is compared with the book's fence: only the clone line and the package list differ.
- Machine (`machines/box`, host replay `replay_host.py`): PID 1 is `finit` (packaged init). `lab-init` only moves aside `/.dockerenv`, because finit then believes it runs in a container and ends with status 0 instead of calling `reboot(2)`; with the file hidden it stops its services and calls `reboot(2)` as on a real machine (exit 129 for reboot, 130 for halt, per CONTRACT). Services: real `cron` and `labsvc` (needs 2 s to stop; its persistent log shows the SIGTERM and the clean stop). The replay types `sudo reboot` and `sudo shutdown -h now` into `docker.sh machine shell admin` on a pty. Reboot: the session ends, boots 2 without a manual start, PID 1 start time newer, `/run` and `/tmp` markers gone, marker in `~` survives, init stopped cron and labsvc, a new login works. Halt: the session ends, init stops the services (console log and the service log), the container is exited with 130, stays down 15 s, a login is refused, and it runs only after `docker start`.

## Adaptations and stale text

| Row | Printed text, reproduced failure | Handling |
| --- | --- | --- |
| C-Appendices-017 | `sudo echo ... > /etc/ld.so.conf.d/freerdp.conf` (also `>>`): as an ordinary user the replay gets `Permission denied` and no file. | Book: `echo ... \| sudo tee [-a] file > /dev/null`, marked "Corrected". |
| C-Appendices-017, -019 | `git clone git://github.com/FreeRDP/FreeRDP.git`; the package list `build-essential git-core cmake libssl-dev libx11-dev libxext-dev libxinerama-dev libxcursor-dev libxdamage-dev libxv-dev libxkbfile-dev libasound2-dev libcups2-dev libxml2 libxml2-dev libxrandr-dev libgstreamer0.10-dev libgstreamer-plugins-base0.10-dev libxi-dev libgstreamer-plugins-base1.0-dev libavutil-dev libavcodec-dev libcunit1-dev libdirectfb-dev xmlto doxygen libxtst-dev`. | Lab: local clone URL and `build-essential cmake libssl-dev libcunit1-dev`. Obsolete or gone: `git-core` (now `git`), `libgstreamer0.10-dev`, `libgstreamer-plugins-base0.10-dev` (no longer in Ubuntu). The rest exist but only the real FreeRDP needs them (X11, ALSA, CUPS, ffmpeg, DirectFB, docs tools); the stand-in needs a compiler, cmake, OpenSSL and CUnit, so the lab installs those. The book shows the container version. |
| C-Step10-034 | `find / -name \*pattern*\` (stray backslash, unquoted star). | Book: `find / -name '*pattern*'`. Replay as root: as the learner `find /` exits 1 (Permission denied on unreadable directories, asserted). |
| C-Step10-036, -042 | The list of suggestions comes from `command-not-found` (2015 names). The image prints `foo: command not found`, status 127. | Book: a short note. |
| C-Step10-074 | `ls: cannot access bar:` is unquoted in the book; today `'bar'`. | Book: a short note. Replay asserts the quoted form. |
| C-Step10-009..011 | Ubuntu has no `/etc/init.d/samba`. | Provisioned (script above); the book text is unchanged. Output `[ ok ] Stopping Samba daemons: nmbd smbd.` is reproduced by the script. |
| C-Step10-055, -056 | Real reboot/halt of a machine. | Owner decision: the lab machine (a container with a real init). Book: a short note. |
| C-Step10-057..059 | `kill -s 9 14302` (made-up PID). | Replay kills its own `sleep` through `$!` (existing adaptation). |

## Catalog edits beyond binding (kind d, action text)

See the step evidence and report: C-Step10-055/056 expected_status `0` to `n/a`; C-Step10-034 start_state; C-Step10-100 and C-Appendices-018 action text (prose actions had no command word); new row C-Appendices-019; legacy bindings of 11 rows replaced by `admin/...` scenarios (the legacy cases still run in the image gate).
