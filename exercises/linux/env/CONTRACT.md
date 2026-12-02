# Lab contract

For lab authors. Run me when: you write `exercises/linux/labs/GROUP/` for a group (start, files, search, editor, network, operations, admin). A lab cannot edit `exercises/linux/env/`. Everything it needs from the image is a file in its own folder, found by the names below. Reader commands are in [../README.md](../README.md).

## The image

One pinned Ubuntu image (`base-image.txt`, a digest). The ordinary account is `learner` (uid 1000, HOME `/home/learner`, `USER` and `LOGNAME` set, `LANG=en_US.UTF-8`, no shell aliases). `/book` holds the baked, read-only book Markdown, `samples/` and `exercises/` (coverage, labs, cases). There is no Git history, no Docker socket and no host mount. Man pages, info pages and their indexes are installed. `packages.txt` here lists the tools of the common image (shell, coreutils, archive, PTY (tmux, expect, pexpect), man, ssh, rsync, curl, lynx, telnet, dig, ping, tracepath, traceroute, ifconfig, smbclient, samba, dnsmasq, aiosmtpd, git, build tools, cmake, vim as vi, nano, plocate, cron, sudo). The practice root `~/practice` is seeded by `workspace.sh start`.

The image tag is `tsl-reader:<hash>`. The hash covers `Step*.md`, `Appendices.md`, `Colophon.md`, `metadata.yaml`, `samples/` and `exercises/`, including files that are not committed. The build fails if the context differs from the hash.

## Files of a lab: `exercises/linux/labs/GROUP/`

All names are optional except `replay.sh`. Scripts must be executable.

| File | Runs | Purpose |
| --- | --- | --- |
| `packages.txt` | at image build, in the common image | One apt package per line (`#` comments). The union of all labs is installed for everyone. Use it for packages that every reader may have. |
| `packages.layer.txt` | at image build, in this lab's own layer | Packages that only this lab's environment has. |
| `absent.txt` | at image build, in this lab's own layer | Packages that must be absent: `apt-get purge` runs and the build fails if one stays. The common image keeps them. |
| `build.sh` | at image build, as root, in the common image | Build-time inputs and fixtures. Env: `LAB_GROUP`, `LAB_OUT=/opt/lab/GROUP` (write fixtures here; world-readable after the build). Network is allowed. Run `apt-get update` first if you need apt. Apt lists are removed afterwards. |
| `layer.sh` | at image build, as root, in this lab's own layer | Like `build.sh`, for state that only this lab's environment has. Runs after `packages.layer.txt` and `absent.txt`. |
| `prepare.sh` | as `learner`, cwd `~/practice` | The lesson entry point. `prepare.sh --list` prints lesson names, one per line. `prepare.sh [LESSON]` seeds the fixtures of that lesson and must be safe to repeat. The reader runs it as `lab prepare GROUP [LESSON]`; the replay calls the same script, so the reader sees the same fixtures. Exit non-zero on error. |
| `services/NAME/{start,ready,stop}` | as root, same container, loopback | A disposable service. See below. |
| `peers/NAME/{peer.conf,start,ready,stop}` | as root, own container on a private network | A peer host. See below. |
| `runtime.conf` | by the launcher | Declared runtime needs (below). |
| `sudoers` | as root, root exercise environment only | Sudoers lines for `learner`. Default: `learner ALL=(ALL) NOPASSWD:ALL`. |
| `root-setup.sh` | as root, root exercise environment only | One-time setup before the session or replay (create users, local apt repository, ...). |
| `machines/NAME/` | host launcher | A machine whose PID 1 is a real init that the lab owns. See below. |
| `replay.sh` | as root, in the root exercise environment | Executes the group's catalog rows and writes the report. Required. |

A group fails `check GROUP` when its folder or `replay.sh` is absent. It never passes or skips.

## Dispatch: `docker.sh check GROUP`

1. The launcher builds the image (and this lab's layer when `packages.layer.txt`, `absent.txt` or `layer.sh` exist). The environment is the root exercise environment (below), on `--network none`, or on a private `--internal` network when the lab has peers.
2. In the container `entry.sh check GROUP`: start the services in name order (each `start`, then poll `ready`); install `sudoers` and run `root-setup.sh`; seed the practice root; run `replay.sh REPORT`; stop the services in reverse order; run the legacy verifier groups of this group on a PTY as `learner` (plan table: start intro shell, files files, search find grep pipes, editor vi, network network, operations process help, admin scripts appendix).
3. The launcher copies the report out, runs the host-side replay of each machine and appends its rows, and runs `coverage/check.py results GROUP REPORT` in the image on the fresh report.
4. Any failure counts: a service that does not start or become ready, a stop hook that fails, a replay that exits non-zero or writes no report, a failed legacy case, a failed results check, a failed cleanup. The launcher stops the peers and removes only the containers and networks of this invocation (label `io.tensteps.lab.run`).

`docker.sh check all` runs the seven groups, then `test_verify.py` and `verify.py --all` in the image, then `coverage/check.py results all` on the merged reports. A group without a lab fails. Rows in kind `blocked` fail `results` by contract.

## Replay entry point: `replay.sh REPORT`

Runs as root, cwd `/`, in the container. Source the helpers: `. /book/exercises/linux/env/lib.sh`. Environment: `LAB_GROUP`, `LAB_BOOK=/book`, `LAB_PRACTICE=/home/learner/practice`, `LAB_REPORT`, `LAB_RUN` (`/run/lab`), `LAB_LOG` (`/var/log/lab`). The wall-clock limit is `LAB_REPLAY_TIMEOUT` (default 1500 s). Exit status 0 means that the replay ran; a row that fails is a `fail` row in the report. A non-zero exit fails the check.

Helpers (`lib.sh`):

| Function | Use |
| --- | --- |
| `lab_learner CMD...` | Run as `learner` with a clean environment and the reader's limits: empty capability sets, `no_new_privs`. Use it for every example whose result is a denial. |
| `lab_learner_priv CMD...` | Run as `learner` in the root exercise environment. `sudo` works, within the lab's `sudoers`. |
| `lab_pty "COMMAND LINE"` | Run it as `learner` on a pseudo-terminal (`pty-run.sh`). For interactive editors drive tmux or pexpect from inside the environment. |
| `lab_report_init FILE` | Write the report header. |
| `lab_report_row FILE ROW STATUS ASSERTIONS EXPECTED OBSERVED COMMAND DIAGNOSTIC SCENARIO SEQ [DETAIL]` | Append one row of the coverage report. Tabs and newlines in a field become spaces. |

The report is the tab-separated file that `coverage/check.py` documents. Write it to the path in `$1`. In the container the path is `/var/lab/report/GROUP.tsv`. On the host the launcher copies it to `$LAB_STATE_DIR/reports/<image-hash>/<stamp>/GROUP.tsv` (default `$XDG_STATE_HOME/ten-steps-linux-lab`, else `~/.local/state/ten-steps-linux-lab`), outside the checkout, and prints the path. `check all` also writes `all.tsv`.

## Services (same container, loopback)

`services/NAME/start`, `ready` and `stop`, executable, run as root with cwd `/` and these variables: `LAB_GROUP`, `LAB_SERVICE`, `LAB_SERVICE_DIR` (a private run directory, for pid files). Output goes to `/var/log/lab/GROUP-NAME.log`.

- `start` must return within 60 s. Daemonise the service (background it).
- `ready` exits 0 when the service answers. It is polled every 0.25 s until the limit: 30 s, or the number of seconds in `ready-timeout` in the same folder. Each call is limited to 10 s.
- `stop` exits 0 when the service is gone (limit 20 s). A non-zero status fails the run.

The same services start for `docker.sh shell GROUP` and `docker.sh root GROUP`, so a reader gets what the replay uses. They run as root, and the learner shell has no capabilities. Services bind to loopback addresses (all of `127.0.0.0/8` is local) and may use ports below 1024 (`NET_BIND_SERVICE`).

## Peers (own container, private internal network)

`peers/NAME/peer.conf` holds `alias = name1,name2` (network aliases, which may contain dots) and optional `timeout = SECONDS`. `start`, `ready`, `stop` work as for services, in a container of the group's image. The launcher starts each peer on a private `docker network create --internal` network, with no published port and no external route. The learner or replay container joins the same network, so a peer is reachable by its aliases. Both are removed at the end. A peer's `stop` runs on `SIGTERM`; a non-zero status fails the run.

## `runtime.conf`

| Line | Effect | Allowed |
| --- | --- | --- |
| `sysctl KEY=VALUE` | namespaced sysctl of the container | `net.ipv4.ping_group_range`, `net.ipv4.ip_unprivileged_port_start` |
| `tmpfs /mnt/NAME [SIZE]` | a separate tmpfs (`nosuid,nodev`, default 16m). A real device boundary for `mv`, `df`, `ln`. | paths under `/mnt`, `/media`, `/srv` |
| `root_cap CAP` | adds a capability in the root exercise environment and in machines. Never in the reader's learner session. | `NET_RAW`, `MKNOD`, `SYS_PTRACE`, `SYS_BOOT` |

Anything else stops the launcher. `SYSLOG` is never granted, so `dmesg` fails with `Operation not permitted` for everyone. For `ping` use the sysctl `net.ipv4.ping_group_range=0 2147483647` (the learner may then send ICMP echo on the loopback and the internal network) and remove the file capability in `build.sh` (`setcap -r /usr/bin/ping`), because a learner session has an empty bounding set.

## Environments

| Command | User | Capabilities | Use |
| --- | --- | --- | --- |
| `docker.sh shell [GROUP\|all]` | `learner` | none (a bounding set of 0, `no_new_privs`, no sudo) | The reader's session, and every example that must be denied. The container itself starts as root with `SETUID SETGID SETPCAP` (plus the service set when services start), only to start services and drop to the learner. |
| `docker.sh root [--as root\|learner] [GROUP]` and `check` | root, or `learner` with the lab's sudoers | `CHOWN DAC_OVERRIDE FOWNER FSETID KILL SETGID SETUID SETPCAP NET_BIND_SERVICE SYS_CHROOT AUDIT_WRITE` plus the lab's `root_cap` lines | Package installs, service control, `chown` at a `#` prompt. A separate, disposable container. It is not privileged, it has no device, no mount from the host and no network egress. Root inside it is not root on the host. |

Nothing ever gets `--privileged`, `SYS_ADMIN`, `NET_ADMIN`, `SYSLOG`, a device, the Docker socket or a host mount. Memory 2 GiB, 1024 processes.

### Per-lab environments: the `traceroute` conflict

The common image has `traceroute` (the network lab uses it with no setup). The admin lab needs it absent until `sudo apt-get install traceroute` installs it from a local `file:` repository. Admin therefore has `absent.txt` with the line `traceroute`, and `build.sh` fetches the package into its fixtures first (`apt-get update && apt-get download traceroute` into `$LAB_OUT/repo`, then `dpkg-scanpackages` or `apt-ftparchive`). Its `check admin` and `docker.sh shell admin` use the layer image built from the common image, where `traceroute` is purged. `check network` and `docker.sh shell` use the common image.

## Machines (a real init as PID 1)

For `sudo reboot` and `sudo shutdown -h now`. `machines/NAME/machine.conf`:

```
init = init.py          # lab-owned PID 1; path relative to this folder, or absolute inside the image
cap = SYS_BOOT          # needed by the init's reboot(2); only entries of the allowed list
runtime = /run /tmp     # tmpfs paths that are empty after a reboot (default: /run /tmp)
stop_signal = SIGTERM   # used by "docker stop" (default SIGTERM)
timeout = 60            # seconds for the first boot
```

And `ready` (run in the machine as root; exit 0 when it has booted), and `replay-host.sh`.

- No `--init` and no wrapper: the lab's `init` is PID 1. The launcher gives the machine the root exercise environment (the capabilities above plus `cap`), the lab's tmpfs and sysctl lines and the group's peers.
- `SYS_BOOT` is what the kernel checks for `reboot(2)`. In a container's own PID namespace `reboot(2)` does not reboot anything: it ends the container's PID 1. `RB_AUTOBOOT` (reboot) ends it with `SIGHUP`, so Docker reports 129. `RB_POWER_OFF` and `RB_HALT_SYSTEM` use `SIGINT`: 130. Docker's seccomp profile blocks `kexec_load` and `kexec_file_load` (both return `EPERM`; checked).
- Reboot only: the launcher's restart supervisor (`docker.sh __supervise`, started with `setsid` so it survives the shell, the process group and the terminal of the `machine up` that made it) restarts a machine that exited with 129 and counts the boot. `docker.sh selftest` proves this with `reader_machine_test.py`: `machine up` from a shell that exits, `machine shell` on a PTY, `sudo reboot`, re-entry, `sudo shutdown -h now`, `machine down`. It never uses a Docker restart policy. Exit 130 (halt), 0 and anything else stay stopped. At most `LAB_MACHINE_MAX_BOOTS` (default 20) boots.
- State: the container filesystem is kept across boots, so files outside the tmpfs paths persist. `runtime` paths are tmpfs and start empty after every boot.
- The init is lab code. The self-test fixture (`selftest/labs/selftest/machines/box/`) is a 40-line Python init that reboots on `SIGUSR1` and halts on `SIGUSR2`; a lab can ship `systemd` or `sysvinit` in its layer instead.

Host commands (the replay of a machine runs on the host, because the replay container has no Docker access; bounded waits):

| Command | Result |
| --- | --- |
| `docker.sh machine up GROUP [NAME]` | Create and boot it, wait for `ready`. |
| `docker.sh machine shell [--root] GROUP [NAME]` | Enter it (a TTY, `learner` with sudo, or root). Run it again after a reboot. |
| `docker.sh machine exec [--root] GROUP [NAME] -- CMD...` | One command inside. |
| `docker.sh machine status\|state\|boots GROUP [NAME]` | `state running boots 2 exit-code 130`; `running`, `exited`, `missing`; the boot count. |
| `docker.sh machine wait GROUP NAME state STATE SECONDS` / `boots N SECONDS` / `ready SECONDS` | Wait, bounded. Exit status 1 on time-out. |
| `docker.sh machine down GROUP [NAME]` | Remove it, its peers and its network. |

`replay-host.sh` runs on the host (bash), cwd the report folder, after `check`'s container run, with `LAB_DOCKER_SH` (path of `docker.sh`), `LAB_GROUP`, `LAB_MACHINE`, `LAB_HOST_REPORT` and `LAB_MACHINE_INSTANCE` set; the machine is already up. Call `"$LAB_DOCKER_SH" machine ...`. Append report rows (tab-separated, no header) to `$LAB_HOST_REPORT`. The launcher appends them to the group's report, then removes the machine. Limit: `LAB_MACHINE_HOOK_TIMEOUT` (600 s). A group with a machine and no `replay-host.sh` fails. Reader machines are named per `LAB_MACHINE_INSTANCE`. The default is `reader-UID-HASH`: the invoking user's id and the first six hex digits of the SHA-256 of the checkout path, so two users or two checkouts on one host never share a machine. `machine name GROUP [NAME]` prints the container name; `machine supervisor GROUP [NAME]` prints the pid of the restart supervisor while it runs.

## Isolation

Every invocation has a unique key. Containers and networks are `tsl-<key>-...` and carry `io.tensteps.lab.owner`, `io.tensteps.lab.run=<key>` and `io.tensteps.lab.suite`. No host port is published. The EXIT trap removes only the resources with its own key, and a failure of that cleanup fails the command. Image tags come from the content hash, so another worktree never gets your image, and equal content shares one. Timeouts: build `LAB_BUILD_TIMEOUT` (2400 s), a container `LAB_TIMEOUT` (1800 s), a `run` command `LAB_RUN_TIMEOUT` (300 s). The interactive `shell` is the one command with no limit.

## Test the dispatcher

`docker.sh selftest` (also part of `docker.sh test`) runs `check` against the fixture in `selftest/labs/`: a lab with a layer, a build hook, a prepare script, a real echo service, a peer, a tmpfs, a sysctl, a sudoers file, a machine that reboots and halts, and five broken labs that must fail (no replay, service never ready, stop hook fails, no report, a failed row). It also runs two checks at once and looks for left-over resources.
