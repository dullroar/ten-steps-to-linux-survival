#!/bin/bash
# Run me when: you want the disposable Linux practice lab, or you check it.
#
# Reader commands (see ../README.md):
#   docker.sh build                 build the reader image from this checkout
#   docker.sh shell [GROUP|all]     new container, ordinary account, fixtures ready
#   docker.sh root [--as root|learner] [GROUP]   disposable root exercise environment
#   docker.sh machine up|shell|status|down GROUP [NAME]   lab machine with a real init
#   docker.sh test                  workspace test, verifier tests and cases, dispatcher self-test
#   docker.sh smoke                 build, enter, check identity and reset, no source mount
# Lab and release checks (see CONTRACT.md):
#   docker.sh check GROUP|all       replay a group, run its legacy cases, check the results
#   docker.sh run [--root] [--as USER] [GROUP] -- CMD...   one command, no TTY needed
#   docker.sh selftest              test the dispatcher with the fixture under selftest/
#   docker.sh info                  image tag, IDs, base digest, tool versions
#
# Every container is removed when it exits. "shell" is the reset command: a new
# shell starts from the initial state. Set PRACTICE_IMAGE to use another image:
# an image built by this script is used as it is; any other image gets the book
# exercises and samples as read-only mounts (the older behaviour).
# Run state and reports go outside the checkout: LAB_STATE_DIR (default
# $XDG_STATE_HOME/ten-steps-linux-lab, else ~/.local/state/ten-steps-linux-lab).

set -u
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
repo=$(cd -- "$here/../../.." && pwd)
self=$here/docker.sh

LABS_DIR_DEFAULT=exercises/linux/labs
LAB_LABS_DIR=${LAB_LABS_DIR:-$LABS_DIR_DEFAULT}   # selftest overrides this for its own groups
STATE=${LAB_STATE_DIR:-${XDG_STATE_HOME:-$HOME/.local/state}/ten-steps-linux-lab}
T_BUILD=${LAB_BUILD_TIMEOUT:-2400}
T_RUN=${LAB_TIMEOUT:-1800}
CAPS_LEARNER=(SETUID SETGID SETPCAP)
CAPS_SERVICE=(CHOWN DAC_OVERRIDE FOWNER FSETID KILL SETGID SETUID SETPCAP NET_BIND_SERVICE SYS_CHROOT AUDIT_WRITE)
# Allowed lab declarations (runtime.conf, machine.conf). CAP_SYSLOG is never allowed.
ALLOWED_SYSCTL=(net.ipv4.ping_group_range net.ipv4.ip_unprivileged_port_start)
ALLOWED_ROOT_CAPS=(NET_RAW MKNOD SYS_PTRACE SYS_BOOT)

say() { printf '%s\n' "$*" >&2; }
die() { say "docker.sh: $*"; exit "${2:-1}"; }
need_docker() { command -v docker >/dev/null || die "docker is not installed" 69; timeout 20 docker info >/dev/null 2>&1 || die "cannot reach the Docker engine" 69; }

# ---- content-specific image tag ---------------------------------------------
inputs() { ( cd "$repo" && find ./Step*.md ./Appendices.md ./Colophon.md ./metadata.yaml ./samples ./exercises \
    \( -name __pycache__ -o -name '*.pyc' \) -prune -o -type f -print0 ); }
content_hash() { # the same recipe runs in the Dockerfile
    ( cd "$repo" && inputs | LC_ALL=C sort -z | xargs -0 sha256sum | sha256sum | cut -d' ' -f1 )
}
base_image() { echo "${LAB_BASE_IMAGE:-$(tr -d '\n' < "$here/base-image.txt")}"; }
CONTENT=""; TAG=""; EXTRA=""
resolve_tag() {
    [ -n "$TAG" ] && return 0
    CONTENT=$(content_hash)
    EXTRA=$(cat "$repo/$LABS_DIR_DEFAULT"/*/packages.txt 2>/dev/null | sed 's/#.*//' | tr -s ' \t\n' '\n' | LC_ALL=C sort -u | tr '\n' ' ')
    local key; key=$(printf '%s\n%s\n' "$CONTENT" "$(base_image)" | sha256sum | cut -c1-16)
    TAG=tsl-reader:$key
}
run_build() { # LOGFILE CMD...  bounded; the log goes to the state directory, the tail to stderr on failure
    local log=$1; shift
    mkdir -p "$STATE"
    if timeout --kill-after=30 "$T_BUILD" "$@" --progress=plain > "$log" 2>&1; then return 0; fi
    tail -40 "$log" >&2; say "build log: $log"; return 1
}
build_common() {
    resolve_tag
    say "build: $TAG (content ${CONTENT:0:12}, base $(base_image))"
    run_build "$STATE/build-${TAG#*:}.log" docker build -f "$here/Dockerfile" \
        --build-arg BASE_IMAGE="$(base_image)" --build-arg CONTENT_HASH="$CONTENT" \
        --build-arg EXTRA_PACKAGES="$EXTRA" --build-arg LABS_DIR="$LABS_DIR_DEFAULT" \
        -t "$TAG" "$repo" || die "image build failed"
}
ensure_common() { resolve_tag; docker image inspect "$TAG" >/dev/null 2>&1 || build_common; }
labs_host() { echo "$repo/$LAB_LABS_DIR"; }
needs_layer() { local d; d=$(labs_host)/$1; [ -f "$d/packages.layer.txt" ] || [ -f "$d/absent.txt" ] || [ -f "$d/layer.sh" ]; }
group_image() { # GROUP -> prints the image to use
    ensure_common
    if needs_layer "$1"; then
        local ltag; ltag=tsl-lab-$1:$(printf '%s\n%s\n%s\n' "$TAG" "$LAB_LABS_DIR" "$(cat "$(labs_host)/$1"/{packages.layer.txt,absent.txt,layer.sh,build.sh} 2>/dev/null | sha256sum)" | sha256sum | cut -c1-16)
        if ! docker image inspect "$ltag" >/dev/null 2>&1; then
            say "build: lab layer $ltag"
            local rb=0; [ "$LAB_LABS_DIR" != "$LABS_DIR_DEFAULT" ] && rb=1
            local ctx; ctx=$(mktemp -d)
            run_build "$STATE/build-${ltag#*:}.log" docker build -f "$here/Dockerfile.layer" \
                --build-arg COMMON="$TAG" --build-arg GROUP="$1" --build-arg LABS="/book/$LAB_LABS_DIR" \
                --build-arg RUN_BUILD="$rb" -t "$ltag" "$ctx" || { rmdir "$ctx"; die "lab layer build failed for $1"; }
            rmdir "$ctx"
        fi
        echo "$ltag"
    else
        echo "$TAG"
    fi
}

# ---- per-invocation resources -------------------------------------------------
RUN_KEY=""; PFX=""; NET=""; USE_NET=0; LABELS=(); PEER_ALIASES=" "
begin_run() { # KEY: unique per invocation unless a stable key is given
    RUN_KEY=${1:-$(date +%s)-$$-$RANDOM}
    PFX=tsl-$RUN_KEY; NET=$PFX-net; USE_NET=0; PEER_ALIASES=" "
    LABELS=(--label io.tensteps.lab.owner=ten-steps-linux --label "io.tensteps.lab.run=$RUN_KEY" --label "io.tensteps.lab.suite=${LAB_SUITE:-none}")
}
cleanup_rc=0
cleanup_run() { # remove only what this run created (by label)
    local ids n
    [ -n "$RUN_KEY" ] || return 0
    stop_supervisors
    ids=$(docker ps -aq --filter "label=io.tensteps.lab.run=$RUN_KEY" 2>/dev/null)
    [ -n "$ids" ] && { docker stop -t 10 $ids >/dev/null 2>&1; docker rm -f -v $ids >/dev/null 2>&1 || cleanup_rc=1; }
    for n in $(docker network ls -q --filter "label=io.tensteps.lab.run=$RUN_KEY" 2>/dev/null); do
        docker network rm "$n" >/dev/null 2>&1 || cleanup_rc=1
    done
    return 0
}
on_exit() { local rc=$?; trap - EXIT INT TERM; cleanup_run; if [ $rc = 0 ] && [ $cleanup_rc != 0 ]; then say "docker.sh: cleanup failed"; rc=1; fi; exit $rc; }
trap on_exit EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

# ---- lab declarations -----------------------------------------------------------
RT_ARGS=(); RT_ROOT_CAPS=()
in_list() { local x=$1; shift; local y; for y in "$@"; do [ "$x" = "$y" ] && return 0; done; return 1; }
read_runtime() { # GROUP...   parse runtime.conf files
    local g f line key a b
    RT_ARGS=(); RT_ROOT_CAPS=()
    for g in "$@"; do
        f=$(labs_host)/$g/runtime.conf; [ -f "$f" ] || continue
        while IFS= read -r line; do
            line=${line%%#*}; [ -n "${line//[[:space:]]/}" ] || continue
            read -r key a b <<<"$line"
            case $key in
                sysctl) in_list "${a%%=*}" "${ALLOWED_SYSCTL[@]}" || die "$g: sysctl ${a%%=*} is not allowed"
                        RT_ARGS+=(--sysctl "$a${b:+ $b}") ;;
                tmpfs)  case $a in /mnt/*|/media/*|/srv/*) ;; *) die "$g: tmpfs path $a must be under /mnt, /media or /srv" ;; esac
                        RT_ARGS+=(--tmpfs "$a:rw,nosuid,nodev,mode=1777,size=${b:-16m}") ;;
                root_cap) in_list "$a" "${ALLOWED_ROOT_CAPS[@]}" || die "$g: capability $a is not allowed"
                        RT_ROOT_CAPS+=("$a") ;;
                *) die "$g: unknown runtime.conf directive $key" ;;
            esac
        done < "$f"
    done
}
conf_get() { # FILE KEY DEFAULT
    local v; v=$(sed -n "s/^[[:space:]]*$2[[:space:]]*=[[:space:]]*//p" "$1" 2>/dev/null | head -1)
    echo "${v:-$3}"
}
group_exists() { [ -d "$(labs_host)/$1" ]; }
all_lab_groups() { local d; for d in "$(labs_host)"/*/; do [ -d "$d" ] && basename "$d"; done 2>/dev/null; }
peer_names() { local d; for d in "$(labs_host)/$1"/peers/*/; do [ -d "$d" ] && basename "$d"; done 2>/dev/null; }
has_services() { local d; for d in "$(labs_host)/$1"/services/*/; do [ -d "$d" ] && return 0; done; return 1; }

# container flags: kind = learner | rootenv
CA=()
container_args() { # KIND AS "GROUPS" [extra caps...]
    local kind=$1 as=$2 groups=$3; shift 3
    local caps=("${CAPS_LEARNER[@]}") c
    CA=(--init --user 0:0 --hostname lab "${LABELS[@]}" --pids-limit 1024 --memory 2g --memory-swap 2g
        --stop-timeout 20 --cap-drop ALL)
    if [ "$kind" = rootenv ] || [ -n "$groups" ]; then caps=("${CAPS_SERVICE[@]}"); fi
    [ "$kind" = rootenv ] && caps+=("${RT_ROOT_CAPS[@]}")
    caps+=("$@")
    for c in "${caps[@]}"; do CA+=(--cap-add "$c"); done
    [ "$kind" = learner ] && CA+=(--security-opt no-new-privileges)
    if [ $USE_NET = 1 ]; then CA+=(--network "$NET"); else CA+=(--network none); fi
    CA+=("${RT_ARGS[@]}" -e "LAB_KIND=$kind" -e "LAB_AS=$as" -e "LAB_GROUPS=$groups" -e "LAB_LABS_DIR=$LAB_LABS_DIR" -e "TERM=${TERM:-xterm}")
}

# ---- peers: containers on a private --internal network ----------------------------
peers_up() { # GROUP... (image per group)
    local g n d img aliases a args t end dup
    for g in "$@"; do
        for n in $(peer_names "$g"); do
            if [ $USE_NET = 0 ]; then
                docker network create --internal --label io.tensteps.lab.owner=ten-steps-linux \
                    --label "io.tensteps.lab.run=$RUN_KEY" --label "io.tensteps.lab.suite=${LAB_SUITE:-none}" "$NET" >/dev/null || die "cannot create network $NET"
                USE_NET=1
            fi
            d=$(labs_host)/$g/peers/$n
            aliases=$(conf_get "$d/peer.conf" alias "$n")
            # Two labs may ship the same peer (start reuses the network lab's SSH host). One name must
            # reach one host, or the host key would change between two connections: start it once.
            dup=0; for a in ${aliases//,/ }; do case $PEER_ALIASES in *" $a "*) dup=1 ;; esac; done
            if [ $dup = 1 ]; then say "peer: $g/$n shares its names with a peer that is already up; not started twice"; continue; fi
            for a in ${aliases//,/ }; do PEER_ALIASES+="$a "; done
            args=(); for a in ${aliases//,/ }; do args+=(--network-alias "$a"); done
            img=$(group_image "$g")
            say "peer: $g/$n aliases $aliases"
            docker run -d --init --user 0:0 --hostname "$n" --name "$PFX-peer-$g-$n" "${LABELS[@]}" \
                --pids-limit 512 --memory 1g --cap-drop ALL $(printf -- '--cap-add %s ' "${CAPS_SERVICE[@]}") \
                --network "$NET" "${args[@]}" -e "LAB_LABS_DIR=$LAB_LABS_DIR" \
                "$img" peer "$g" "$n" >/dev/null || die "cannot start peer $g/$n"
            t=$(conf_get "$d/peer.conf" timeout 60); end=$((SECONDS + t))
            until docker exec "$PFX-peer-$g-$n" test -e /run/lab/peer.ready 2>/dev/null; do
                if [ "$(docker inspect -f '{{.State.Status}}' "$PFX-peer-$g-$n")" != running ] || [ $SECONDS -ge $end ]; then
                    docker logs "$PFX-peer-$g-$n" >&2 2>&1; die "peer $g/$n did not become ready"
                fi
                sleep 0.5
            done
        done
    done
}
peers_down() { # stop peers politely, check exit status of their stop hook
    local c rc=0 code
    for c in $(docker ps -aq --filter "label=io.tensteps.lab.run=$RUN_KEY" --filter "name=$PFX-peer-"); do
        docker stop -t 20 "$c" >/dev/null 2>&1
        code=$(docker inspect -f '{{.State.ExitCode}}' "$c" 2>/dev/null || echo 1)
        [ "$code" = 0 ] || { say "docker.sh: peer $(docker inspect -f '{{.Name}}' "$c") stop failed (exit $code)"; rc=1; }
    done
    return $rc
}

# ---- machines: a disposable container whose PID 1 is the lab's own init ---------------
supervise() { # NAME STATEDIR MAXBOOTS   (internal: "docker.sh __supervise ...")
    # Restart the machine after a reboot (exit 129). Halt (130), 0 and anything else leave it down.
    local name=$1 sd=$2 max=$3 code b
    trap '' HUP
    echo $$ > "$sd/supervisor.pid"
    while :; do
        code=$(docker wait "$name" 2>/dev/null) || exit 0
        echo "$(date +%H:%M:%S) exit $code" >> "$sd/log"
        if [ "$code" = 129 ]; then
            b=$(cat "$sd/boots"); [ "$b" -lt "$max" ] || exit 0
            echo $((b + 1)) > "$sd/boots"
            docker start "$name" >/dev/null 2>&1 || exit 0
        else
            echo "$code" > "$sd/last-exit"; exit 0
        fi
    done
}
supervisor_pid() { # STATEDIR -> prints the pid and returns 0 if the supervisor runs
    local p; p=$(cat "$1/supervisor.pid" 2>/dev/null) || return 1
    [ -n "$p" ] && kill -0 "$p" 2>/dev/null && echo "$p"
}
stop_supervisors() { # the supervisors of this run's machines (a failed "up" cleans up after itself)
    local f; for f in "$STATE/machines/$PFX-m-"*/supervisor.pid; do [ -f "$f" ] && kill "$(cat "$f")" 2>/dev/null; done; return 0
}
machine_dir() { echo "$(labs_host)/$1/machines/$2"; }
machine_names() { local d; for d in "$(labs_host)/$1"/machines/*/; do [ -d "$d" ] && basename "$d"; done 2>/dev/null; }
mname() { echo "$PFX-m-$1-$2"; }
mstate_dir() { echo "$STATE/machines/$PFX-m-$1-$2"; }
machine_up() { # GROUP NAME
    local g=$1 n=$2 d img name sd init stop_sig caps=() extra=() c rt t end
    d=$(machine_dir "$g" "$n"); [ -f "$d/machine.conf" ] || die "no machine $g/$n (missing $d/machine.conf)" 66
    read_runtime "$g"
    init=$(conf_get "$d/machine.conf" init "")
    [ -n "$init" ] || die "$g/$n: machine.conf needs init="
    case $init in /*) ;; *) init=/book/$LAB_LABS_DIR/$g/machines/$n/$init ;; esac
    stop_sig=$(conf_get "$d/machine.conf" stop_signal SIGTERM)
    for c in $(conf_get "$d/machine.conf" cap ""); do
        in_list "$c" "${ALLOWED_ROOT_CAPS[@]}" || die "$g/$n: capability $c is not allowed"; caps+=("$c")
    done
    for rt in $(conf_get "$d/machine.conf" runtime "/run /tmp"); do extra+=(--tmpfs "$rt:rw,nosuid,nodev,mode=1777,size=64m"); done
    img=$(group_image "$g"); name=$(mname "$g" "$n"); sd=$(mstate_dir "$g" "$n")
    peers_up "$g"
    mkdir -p "$sd"; echo 1 > "$sd/boots"
    container_args rootenv root "$g" "${caps[@]}"
    # No --init: the lab's init is PID 1. No restart policy: this launcher restarts after reboot only.
    local a=() skip=0
    for c in "${CA[@]}"; do
        if [ $skip = 1 ]; then skip=0; continue; fi
        case $c in --init|--stop-timeout) [ "$c" = --stop-timeout ] && skip=1; continue ;; esac
        a+=("$c")
    done
    docker create --name "$name" --entrypoint "$init" --stop-signal "$stop_sig" --stop-timeout 20 \
        "${a[@]}" "${extra[@]}" -e "LAB_GROUP=$g" -e "LAB_MACHINE=$n" "$img" >/dev/null || die "cannot create machine $g/$n"
    docker start "$name" >/dev/null || die "cannot start machine $g/$n"
    # The restart supervisor is a program of its own in its own session (setsid): it must outlive
    # this command, the shell that ran it and the terminal that shell had. It writes its own pid.
    rm -f "$sd/supervisor.pid"
    setsid nohup "$self" __supervise "$name" "$sd" "${LAB_MACHINE_MAX_BOOTS:-20}" </dev/null >/dev/null 2>&1 &
    end=$((SECONDS + 10)); until [ -s "$sd/supervisor.pid" ]; do [ $SECONDS -ge $end ] && break; sleep 0.1; done
    machine_wait_ready "$g" "$n" "$(conf_get "$d/machine.conf" timeout 60)" || { docker logs "$name" >&2 2>&1; die "machine $g/$n did not become ready"; }
}
machine_exec() { # GROUP NAME AS [-t] -- CMD...
    local g=$1 n=$2 as=$3; shift 3
    local tty=()
    [ "${1:-}" = -t ] && { tty=(-it); shift; }
    [ "${1:-}" = -- ] && shift
    docker exec "${tty[@]}" -u 0 -e LAB_KIND=rootenv -e "LAB_AS=$as" -e "LAB_GROUPS=$g" -e "LAB_LABS_DIR=$LAB_LABS_DIR" \
        -e "TERM=${TERM:-xterm}" "$(mname "$g" "$n")" /book/exercises/linux/env/entry.sh session -- "$@"
}
machine_state() { local s; if s=$(docker container inspect -f '{{.State.Status}}' "$(mname "$1" "$2")" 2>/dev/null); then echo "$s"; else echo missing; fi; }
machine_boots() { cat "$(mstate_dir "$1" "$2")/boots" 2>/dev/null || echo 0; }
machine_wait_ready() { # GROUP NAME TIMEOUT
    local g=$1 n=$2 t=$3 end ready
    ready=/book/$LAB_LABS_DIR/$g/machines/$n/ready; end=$((SECONDS + t))
    until [ "$(machine_state "$g" "$n")" = running ] && docker exec -u 0 "$(mname "$g" "$n")" timeout 10 "$ready" >/dev/null 2>&1; do
        [ $SECONDS -ge $end ] && return 1; sleep 0.5
    done
}
machine_wait() { # GROUP NAME state STATE T | boots N T | ready T
    local g=$1 n=$2 what=$3; shift 3
    local end
    case $what in
        state) end=$((SECONDS + $2)); until [ "$(machine_state "$g" "$n")" = "$1" ]; do [ $SECONDS -ge $end ] && return 1; sleep 0.5; done ;;
        boots) end=$((SECONDS + $2)); until [ "$(machine_boots "$g" "$n")" -ge "$1" ]; do [ $SECONDS -ge $end ] && return 1; sleep 0.5; done ;;
        ready) machine_wait_ready "$g" "$n" "$1" ;;
    esac
}
machine_instance() { # one machine name for each user and each checkout; LAB_MACHINE_INSTANCE overrides it
    if [ -n "${LAB_MACHINE_INSTANCE:-}" ]; then echo "$LAB_MACHINE_INSTANCE"
    else echo "reader-$(id -u)-$(printf '%s' "$repo" | sha256sum | cut -c1-6)"; fi
}
machine_cmd() { # reader-facing: docker.sh machine up|shell|exec|status|state|boots|wait|down GROUP [NAME]
    local sub=${1:-}; shift || true
    local as=learner
    while [ $# -gt 0 ]; do case $1 in --root) as=root; shift ;; *) break ;; esac; done
    local g=${1:-}; [ -n "$g" ] || die "usage: docker.sh machine up|shell|status|down GROUP [NAME]" 64
    local n=""; shift
    if [ $# -gt 0 ] && [ -d "$(machine_dir "$g" "$1")" ]; then n=$1; shift; fi
    group_exists "$g" || die "no lab $g" 66
    if [ -z "$n" ]; then n=$(machine_names "$g" | head -1); fi
    [ -n "$n" ] || die "lab $g declares no machine" 66
    resolve_tag
    begin_run "$(machine_instance)-${TAG#*:}-$g"   # stable key: the reader finds it again
    # A reader machine outlives this command: only "down" (or a failed "up") removes it.
    case $sub in
        up)
            [ "$(machine_state "$g" "$n")" = missing ] || { RUN_KEY=""; die "machine $g/$n already exists; use: docker.sh machine down $g $n"; }
            machine_up "$g" "$n"
            say "machine $g/$n is up (boot 1). Enter it: docker.sh machine shell $g $n"
            RUN_KEY=""   # keep the machine: disable cleanup on exit
            exit 0 ;;
        shell) RUN_KEY=""; [ "$(machine_state "$g" "$n")" = running ] || die "machine $g/$n is not running (state $(machine_state "$g" "$n")); use: docker.sh machine up $g $n"
               machine_exec "$g" "$n" "$as" -t --; exit $? ;;
        exec)  RUN_KEY=""; [ "${1:-}" = -- ] && shift; machine_exec "$g" "$n" "$as" -- "$@"; exit $? ;;
        status) RUN_KEY=""; echo "state $(machine_state "$g" "$n") boots $(machine_boots "$g" "$n") exit-code $(docker inspect -f '{{.State.ExitCode}}' "$(mname "$g" "$n")" 2>/dev/null || echo -)"; exit 0 ;;
        state)  RUN_KEY=""; machine_state "$g" "$n"; exit 0 ;;
        name)   echo "$(mname "$g" "$n")"; RUN_KEY=""; exit 0 ;;
        supervisor) RUN_KEY=""; supervisor_pid "$(mstate_dir "$g" "$n")"; exit $? ;;
        boots)  RUN_KEY=""; machine_boots "$g" "$n"; exit 0 ;;
        wait)   RUN_KEY=""; machine_wait "$g" "$n" "$@"; exit $? ;;
        down) [ -f "$(mstate_dir "$g" "$n")/supervisor.pid" ] && kill "$(cat "$(mstate_dir "$g" "$n")/supervisor.pid")" 2>/dev/null
              peers_down >/dev/null 2>&1 || true; cleanup_run; rm -rf "$(mstate_dir "$g" "$n")"; RUN_KEY=""; exit $cleanup_rc ;;
        *) RUN_KEY=""; die "usage: docker.sh machine up|shell|exec|status|state|name|supervisor|boots|wait|down GROUP [NAME]" 64 ;;
    esac
}

# ---- interactive and one-shot containers ------------------------------------------------
legacy_run() { # PRACTICE_IMAGE that this script did not build: ro mounts, as before
    local image=$1; shift
    docker run --rm --user 1000:1000 -e HOME=/tmp/home \
        -v "$repo/exercises:/book/exercises:ro" -v "$repo/samples:/book/samples:ro" "$@"
}
override_is_reader() { docker image inspect --format '{{index .Config.Labels "io.tensteps.lab.reader"}}' "$1" 2>/dev/null | grep -qx 1; }

pick_groups() { # arg -> sets SEL_GROUPS and SEL_IMAGE
    SEL_GROUPS=""; SEL_IMAGE=""
    local arg=${1:-none} g
    case $arg in
        none) ensure_common; SEL_IMAGE=$TAG ;;
        all)  ensure_common; SEL_IMAGE=$TAG
              for g in $(all_lab_groups); do
                  if needs_layer "$g"; then say "docker.sh: $g needs its own environment; skipped in 'all' (use: docker.sh shell $g)"; else SEL_GROUPS+="$g "; fi
              done ;;
        *)    group_exists "$arg" || die "no lab named $arg (labs: $(all_lab_groups | tr '\n' ' '))" 66
              SEL_GROUPS=$arg; SEL_IMAGE=$(group_image "$arg") ;;
    esac
    if [ -n "${PRACTICE_IMAGE:-}" ] && override_is_reader "$PRACTICE_IMAGE"; then SEL_IMAGE=$PRACTICE_IMAGE; fi
    SEL_GROUPS=${SEL_GROUPS% }
}
start_env() { # sets up peers for SEL_GROUPS
    local g
    for g in $SEL_GROUPS; do peers_up "$g"; done
    # shellcheck disable=SC2086
    read_runtime $SEL_GROUPS
}
cmd_shell() { # [--root-env] ...
    local kind=learner as=learner arg=none
    while [ $# -gt 0 ]; do
        case $1 in --rootenv) kind=rootenv; as=root ;; --as) as=$2; shift ;; *) arg=$1 ;; esac; shift
    done
    need_docker
    if [ -n "${PRACTICE_IMAGE:-}" ] && ! override_is_reader "$PRACTICE_IMAGE"; then
        legacy_run "$PRACTICE_IMAGE" -it -w /tmp/home "$PRACTICE_IMAGE" bash -c \
            'mkdir -p "$HOME" && bash /book/exercises/linux/workspace.sh start && cd "$HOME/practice" && exec bash'
        return $?
    fi
    begin_run; pick_groups "$arg"; start_env
    container_args "$kind" "$as" "$SEL_GROUPS"
    local t=(); [ -t 0 ] && t=(-it) || t=(-i)
    docker run --rm --name "$PFX-session" "${t[@]}" "${CA[@]}" "$SEL_IMAGE" shell
    local rc=$?
    peers_down || rc=${rc/#0/1}
    return $rc
}
cmd_run() { # [--root] [--as USER] [GROUP|all] -- CMD...
    local kind=learner as=learner arg=none
    while [ $# -gt 0 ] && [ "$1" != -- ]; do
        case $1 in --root) kind=rootenv; as=root ;; --as) as=$2; shift ;; *) arg=$1 ;; esac; shift
    done
    [ "${1:-}" = -- ] && shift
    [ $# -gt 0 ] || die "usage: docker.sh run [--root] [--as USER] [GROUP] -- CMD..." 64
    need_docker
    begin_run; pick_groups "$arg"; start_env
    [ "$as" = root ] && kind=rootenv
    container_args "$kind" "$as" "$SEL_GROUPS"
    CA+=(-e "LAB_RUN_TIMEOUT=${LAB_RUN_TIMEOUT:-300}")
    local t=(-i); [ -t 0 ] && [ -t 1 ] && t=(-it)
    timeout --kill-after=15 "$T_RUN" docker run --rm --name "$PFX-run" "${t[@]}" "${CA[@]}" "$SEL_IMAGE" run -- "$@"
    local rc=$?
    peers_down || rc=${rc/#0/1}
    return $rc
}

# ---- check ------------------------------------------------------------------------------------
REPORT_ROOT=""
copy_out() { docker cp "$1:$2" "$3" >/dev/null 2>&1; }
results_in_image() { # IMAGE GROUP|all REPORT   run coverage/check.py results in the image
    local img=$1 what=$2 report=$3 name rc
    name=$PFX-results
    container_args learner learner ""
    docker create --name "$name" "${CA[@]}" "$img" results "$what" /var/lab/report/in.tsv >/dev/null || return 1
    docker cp "$report" "$name:/var/lab/report/in.tsv" >/dev/null || return 1
    timeout --kill-after=10 600 docker start -a "$name"; rc=$?
    docker rm -f "$name" >/dev/null 2>&1
    return $rc
}
validate_selftest_report() { # the coverage catalog does not know the fixture group
    awk -F'\t' 'NR==1 { if ($1!="row"||$2!="status"||$3!="assertions"||$4!="expected_status"||$5!="observed_status"||$8!="scenario") { print "bad header"; bad=1 } next }
        { n++; if ($2!="pass"||$3<1) { print "row " $1 " is not a pass with assertions"; bad=1 } }
        END { if (n<1) { print "no rows"; bad=1 } exit bad }' "$1"
}
machine_phase() { # GROUP OUTDIR   host-side replay of the machines a lab declares
    local g=$1 out=$2 n d rc=0 frag
    for n in $(machine_names "$g"); do
        d=$(machine_dir "$g" "$n"); frag=$out/$g.machine-$n.tsv
        if [ ! -f "$d/replay-host.sh" ]; then say "FAIL [$g] machine $n has no replay-host.sh"; rc=1; continue; fi
        export LAB_MACHINE_INSTANCE=$RUN_KEY
        if ! "$self" machine up "$g" "$n"; then say "FAIL [$g] machine $n did not start"; rc=1; "$self" machine down "$g" "$n"; continue; fi
        : > "$frag"
        ( cd "$out" && LAB_DOCKER_SH=$self LAB_GROUP=$g LAB_MACHINE=$n LAB_HOST_REPORT=$frag \
            timeout --kill-after=10 "${LAB_MACHINE_HOOK_TIMEOUT:-600}" bash "$d/replay-host.sh" ) \
            || { say "FAIL [$g] machine $n replay-host.sh failed"; rc=1; }
        "$self" machine down "$g" "$n" || { say "FAIL [$g] machine $n teardown failed"; rc=1; }
        grep -v '^#' "$frag" | grep -v '^row	' >> "$out/$g.tsv" 2>/dev/null
    done
    return $rc
}
check_group() { # GROUP OUTDIR -> 0 or 1 ; report in OUTDIR/GROUP.tsv
    local g=$1 out=$2 rc=0 img name
    mkdir -p "$out"
    if ! group_exists "$g"; then say "FAIL [$g] no lab directory $(labs_host)/$g (labs/$g is missing: the group does not pass)"; return 1; fi
    if [ ! -f "$(labs_host)/$g/replay.sh" ]; then say "FAIL [$g] no replay entry point labs/$g/replay.sh"; return 1; fi
    begin_run
    img=$(group_image "$g") || return 1
    peers_up "$g"
    read_runtime "$g"
    container_args rootenv root "$g"
    CA+=(-e "LAB_REPLAY_TIMEOUT=${LAB_REPLAY_TIMEOUT:-1500}")
    name=$PFX-check
    say "== check $g (run $RUN_KEY, image $img)"
    timeout --kill-after=20 "$T_RUN" docker run --name "$name" "${CA[@]}" "$img" check "$g" || rc=1
    copy_out "$name" "/var/lab/report/$g.tsv" "$out/$g.tsv" || { say "FAIL [$g] no report could be copied out"; rc=1; }
    [ -s "$out/$g.tsv" ] || { [ $rc = 0 ] && say "FAIL [$g] empty report"; rc=1; }
    if [ -s "$out/$g.tsv" ]; then
        machine_phase "$g" "$out" || rc=1
        if [ "$LAB_LABS_DIR" = "$LABS_DIR_DEFAULT" ]; then
            results_in_image "$img" "$g" "$out/$g.tsv" || { say "FAIL [$g] results check"; rc=1; }
        else
            validate_selftest_report "$out/$g.tsv" || { say "FAIL [$g] report check"; rc=1; }
        fi
    fi
    peers_down || { say "FAIL [$g] peer teardown failed"; rc=1; }
    cleanup_run
    [ $cleanup_rc = 0 ] || rc=1
    say "report: $out/$g.tsv"
    return $rc
}
cmd_check() {
    local what=${1:-}; [ -n "$what" ] || die "usage: docker.sh check GROUP|all" 64
    need_docker
    resolve_tag
    local stamp out rc=0 g
    stamp=$(date +%Y%m%d-%H%M%S)-$$-$RANDOM
    out=$STATE/reports/${TAG#*:}/$stamp
    if [ "$what" != all ]; then
        case " $(lab_groups_all) " in *" $what "*) ;; *) [ "$LAB_LABS_DIR" != "$LABS_DIR_DEFAULT" ] || die "unknown group $what (groups: $(lab_groups_all))" 64 ;; esac
        check_group "$what" "$out"; rc=$?
        [ $rc = 0 ] && say "check $what: PASS" || say "check $what: FAIL"
        return $rc
    fi
    for g in $(lab_groups_all); do check_group "$g" "$out" || { rc=1; say "check $g: FAIL"; }; done
    ensure_common
    say "== verifier tests and the full legacy case suite in the image"
    "$self" run -- python3 -I /book/exercises/linux/test_verify.py || { say "FAIL test_verify.py"; rc=1; }
    "$self" run -- bash /book/exercises/linux/env/pty-run.sh 'python3 -I /book/exercises/linux/verify.py --all' || { say "FAIL verify.py --all"; rc=1; }
    # merge the reports and check the whole catalog
    local all=$out/all.tsv first=1 f
    : > "$all"
    for g in $(lab_groups_all); do
        f=$out/$g.tsv; [ -s "$f" ] || continue
        if [ $first = 1 ]; then cat "$f" >> "$all"; first=0; else tail -n +2 "$f" >> "$all"; fi
    done
    begin_run
    if [ -s "$all" ]; then results_in_image "$TAG" all "$all" || { say "FAIL results all"; rc=1; }; else say "FAIL results all: no report at all"; rc=1; fi
    cleanup_run
    say "reports: $out"
    [ $rc = 0 ] && say "check all: PASS" || say "check all: FAIL"
    return $rc
}
lab_groups_all() { echo "start files search editor network operations admin"; }

# ---- test, smoke, selftest, info -----------------------------------------------------------------
cmd_test() {
    need_docker; local rc=0
    if [ -n "${PRACTICE_IMAGE:-}" ] && ! override_is_reader "$PRACTICE_IMAGE"; then
        legacy_run "$PRACTICE_IMAGE" "$PRACTICE_IMAGE" bash -c 'mkdir -p "$HOME" && bash /book/exercises/linux/test_workspace.sh'
        return $?
    fi
    ensure_common
    say "== test_workspace.sh in the image"
    "$self" run -- bash /book/exercises/linux/test_workspace.sh || rc=1
    say "== test_verify.py in the image"
    "$self" run -- python3 -I /book/exercises/linux/test_verify.py || rc=1
    say "== verify.py --all (the pre-existing case suite) in the image"
    LAB_RUN_TIMEOUT=900 "$self" run -- bash /book/exercises/linux/env/pty-run.sh 'python3 -I /book/exercises/linux/verify.py --all' || rc=1
    say "== dispatcher self-test"
    cmd_selftest || rc=1
    [ $rc = 0 ] && say "test: PASS" || say "test: FAIL"
    return $rc
}
cmd_smoke() {
    need_docker; ensure_common; local rc=0 out
    say "== smoke: image $TAG"
    # 1. container flags: no mounts, no devices, not privileged, no socket
    begin_run; container_args learner learner ""
    docker create --name "$PFX-inspect" "${CA[@]}" "$TAG" shell >/dev/null || die "docker create failed"
    out=$(docker inspect -f 'binds={{len .HostConfig.Binds}} mounts={{len .Mounts}} priv={{.HostConfig.Privileged}} devices={{len .HostConfig.Devices}} net={{.HostConfig.NetworkMode}} pid={{.HostConfig.PidMode}} capadd={{.HostConfig.CapAdd}}' "$PFX-inspect")
    docker rm -f "$PFX-inspect" >/dev/null
    say "container flags: $out"
    case $out in
        "binds=0 mounts=0 priv=false devices=0 net=none pid= capadd=[CAP_SETGID CAP_SETPCAP CAP_SETUID]") say "ok   no source bind mount, no device, not privileged, no network" ;;
        *) say "FAIL unexpected container flags"; rc=1 ;;
    esac
    # 2. first session through the launcher, with a TTY
    say "== session 1 (new shell)"
    python3 "$here/pty_drive.py" --timeout 90 -- bash "$self" shell <<'STEPS' || rc=1
id -un	^learner$
id -u	^1000$
echo "$USER $LOGNAME $HOME"	^learner learner /home/learner$
pwd	^/home/learner/practice$
test -w "$HOME" && test -d /book && echo writable	^writable$
echo $LANG; locale -a | grep -c '^en_US.utf8$'	^en_US.UTF-8\n1$
m=$(for t in bash python3 vi vim ls cp mv rm mkdir ln find grep awk sed sort tar gzip zip unzip file diff less man info ps ssh scp rsync curl wget tmux ping traceroute ip ifconfig dig; do command -v $t >/dev/null || printf '%s ' $t; done); echo "missing:[$m]"	^missing:\[\]$
for f in ElevatorTrucks FarmCombines FarmTractors; do awk '{s += $NF} END {print s}' Invoices/$f; done | tr '\n' ' '	^1500 4400 3300 $
ls -1 Foo | tr '\n' ' '	^a b c d $
python3 -c 'print(6*7)'	^42$
vi --version | head -1	^VIM - Vi IMproved
type ls | head -1	^ls is (hashed \()?/(usr/)?bin/ls
man -w ls	/usr/share/man/man1/ls\.1\.gz
man -k passwd | grep -c .	^[1-9][0-9]*$
info --version | head -1	^info \(GNU texinfo\)
test -f /book/Step01.md && test -f /book/exercises/linux/workspace.sh && test -f /book/samples/setup && test ! -e /book/.git && echo book-ok	^book-ok$
touch /book/x	denied|Read-only	1
ls /home | tr '\n' ' '	^learner myuser $
test ! -S /var/run/docker.sock && test ! -e /var/run/docker.sock && echo nosocket	^nosocket$
grep CapEff /proc/self/status	0000000000000000$
ls /sys/class/net	^lo$
timeout 5 bash -c 'exec 3<>/dev/tcp/1.1.1.1/53' 2>&1	unreachable|refused|timed out|Network	1
cat /etc/shadow	Permission denied	1
dmesg 2>&1	Operation not permitted	1
sudo -n true 2>&1	.	1
apt-get update 2>&1	Permission denied	100
echo sentinel > ~/practice/SENTINEL; echo sentinel > ~/SENTINEL2; touch /tmp/SENTINEL3; ls ~/practice ~/SENTINEL2 /tmp/SENTINEL3	SENTINEL
STEPS
    # 3. second session: a new shell is back to the initial state
    say "== session 2 (new shell: reset)"
    python3 "$here/pty_drive.py" --timeout 90 -- bash "$self" shell <<'STEPS' || rc=1
test ! -e ~/practice/SENTINEL && test ! -e ~/SENTINEL2 && test ! -e /tmp/SENTINEL3 && echo reset	^reset$
for f in ElevatorTrucks FarmCombines FarmTractors; do awk '{s += $NF} END {print s}' Invoices/$f; done | tr '\n' ' '	^1500 4400 3300 $
echo scratch > Foo/a; lab reset | head -1	^Practice root ready:
test ! -s Foo/a && echo restored	^restored$
lab where	^/home/learner/practice$
STEPS
    # 3b. lab reset typed in the reader's interactive shell, inside the practice root: no error, valid cwd
    say "== lab reset from inside the practice root"
    python3 "$here/pty_drive.py" --timeout 90 -- bash "$self" shell <<'STEPS' || rc=1
echo keep > Foo/a; mkdir -p Foo/gone; cd ~/practice; lab reset 2>&1; echo "after:$PWD"	^Practice root ready:[^\n]*\nafter:/home/learner/practice$
test -s Foo/a || echo rebuilt; ls Foo | tr '\n' ' '; ls Invoices | wc -l	^rebuilt\na b c d 3$
mkdir -p Foo/gone; cd Foo/gone; lab reset 2>&1; echo "rc=$? pwd=$PWD"; pwd	^Practice root ready:[^\n]*\nrc=0 pwd=/home/learner/practice\n/home/learner/practice$
mkdir -p ~/practice/tmpdir; cd ~/practice/tmpdir; lab reset >/dev/null 2>/tmp/err; echo "rc=$? err=$(wc -c </tmp/err)"; pwd; ls Foo | tr '\n' ' '	^rc=0 err=0\n/home/learner/practice\na b c d $
cd /tmp; lab reset >/dev/null 2>&1; pwd	^/tmp$
STEPS
    # 4. root exercise environment is separate from the learner session
    say "== root exercise environment"
    local r
    r=$("$self" run -- id -un) && [ "$r" = learner ] && say "ok   run: learner" || { say "FAIL run as learner: $r"; rc=1; }
    r=$("$self" run --root -- id -un) && [ "$r" = root ] && say "ok   root environment: root" || { say "FAIL root env: $r"; rc=1; }
    r=$("$self" run --root --as learner -- sudo -n id -un) && [ "$r" = root ] && say "ok   root environment: learner can sudo" || { say "FAIL sudo in root env: $r"; rc=1; }
    "$self" run -- cat /etc/shadow >/dev/null 2>&1 && { say "FAIL learner read /etc/shadow"; rc=1; } || say "ok   learner session: /etc/shadow is denied"
    "$self" run --root -- head -c1 /etc/shadow >/dev/null 2>&1 && say "ok   root environment: /etc/shadow is readable" || { say "FAIL root cannot read /etc/shadow"; rc=1; }
    "$self" run --root -- dmesg >/dev/null 2>&1 && { say "FAIL dmesg works in the root environment (CAP_SYSLOG must never be granted)"; rc=1; } || say "ok   root environment: dmesg is denied (no CAP_SYSLOG)"
    # 5. image is the content that is in this checkout
    r=$(docker image inspect -f '{{index .Config.Labels "io.tensteps.lab.content"}}' "$TAG")
    [ "$r" = "$CONTENT" ] && say "ok   image content hash equals the checkout (${r:0:12})" || { say "FAIL image content label $r"; rc=1; }
    [ $rc = 0 ] && say "smoke: PASS" || say "smoke: FAIL"
    return $rc
}
cmd_info() {
    need_docker; ensure_common
    echo "tag: $TAG"
    echo "image id: $(docker image inspect -f '{{.Id}}' "$TAG")"
    echo "base: $(base_image)"
    echo "base resolved: $(docker image inspect -f '{{index .RepoDigests 0}}' "$(base_image | cut -d@ -f1)" 2>/dev/null || echo unknown)"
    echo "content hash: $CONTENT"
    "$self" run -- cat /etc/lab-versions.txt
}

cmd_selftest() {
    need_docker; ensure_common
    local rc=0 suite=st-$$-$RANDOM out g left
    export LAB_SUITE=$suite
    local ST=exercises/linux/env/selftest/labs
    ok() { say "ok   $*"; }
    bad() { say "FAIL $*"; rc=1; }
    say "== self-test of the dispatcher (suite $suite)"
    # 1. a group without a lab directory must fail, never pass or skip
    out=$(LAB_LABS_DIR=$ST "$self" check start 2>&1); st=$?   # the fixture folder has no lab named start
    if [ $st != 0 ] && grep -q 'FAIL \[start\]' <<<"$out"; then ok "check start fails in a labs folder that has no start lab"; else bad "check start did not fail ($st): $out"; fi
    LAB_LABS_DIR=$LABS_DIR_DEFAULT "$self" check nosuchgroup >/dev/null 2>&1; st=$?
    [ $st = 64 ] && ok "check nosuchgroup is a usage error" || bad "check nosuchgroup returned $st"
    # 2. the complete fixture lab
    out=$(LAB_LABS_DIR=$ST "$self" check selftest 2>&1); st=$?
    echo "$out" | tail -25 >&2
    [ $st = 0 ] && ok "check selftest passes" || bad "check selftest failed ($st)"
    # 3. broken labs must fail
    for g in noreplay badready stopfail noreport failrow; do
        out=$(LAB_LABS_DIR=$ST "$self" check "$g" 2>&1); st=$?
        if [ $st != 0 ]; then ok "check $g fails ($(grep -m1 'FAIL' <<<"$out" | cut -c1-90))"; else bad "check $g passed"; fi
    done
    # 4. the same environment for the reader: services, prepare, layer, declared runtime
    out=$(LAB_LABS_DIR=$ST "$self" run selftest -- bash -c 'exec 3<>/dev/tcp/127.0.0.1/7077; echo hi >&3; read -t 2 -u 3 x; echo "echo:$x"; lab prepare selftest demo; cat selftest/fixture.txt; command -v traceroute || echo no-traceroute; command -v figlet >/dev/null && echo figlet; cat /proc/sys/net/ipv4/ping_group_range' 2>&1)
    for want in 'echo:hi' 'prepared fixture' 'no-traceroute' 'figlet' '0	2147483647'; do
        grep -q "$want" <<<"$out" && ok "reader environment: $want" || bad "reader environment lacks: $want ($out)"
    done
    out=$("$self" run -- bash -c "command -v traceroute" 2>&1) && ok "common image keeps traceroute: $out" || bad "common image lost traceroute"
    # 5. two invocations at the same time do not disturb each other
    ( LAB_LABS_DIR=$ST "$self" check selftest >"$STATE/par1.log" 2>&1 ) & local p1=$!
    ( LAB_LABS_DIR=$ST "$self" check selftest >"$STATE/par2.log" 2>&1 ) & local p2=$!
    wait $p1; local r1=$?; wait $p2; local r2=$?
    [ $r1 = 0 ] && [ $r2 = 0 ] && ok "two concurrent checks passed" || { bad "concurrent checks failed ($r1 $r2); see $STATE/par*.log"; }
    # 6. the reader path of a lab machine (admin): up from a shell that exits, a PTY session, reboot comes
    #    back, halt stays down, down cleans up. Also: the default machine name is per user and checkout.
    local nm uid h
    uid=$(id -u); h=$(printf '%s' "$repo" | sha256sum | cut -c1-6)
    nm=$(env -u LAB_MACHINE_INSTANCE "$self" machine name admin box 2>/dev/null)
    case $nm in tsl-reader-"$uid"-"$h"-*-admin-m-admin-box) ok "default machine name carries the user id and a checkout hash ($nm)" ;; *) bad "default machine name is $nm" ;; esac
    nm=$(LAB_MACHINE_INSTANCE=mine "$self" machine name admin box 2>/dev/null)
    case $nm in tsl-mine-*-admin-m-admin-box) ok "LAB_MACHINE_INSTANCE overrides the name" ;; *) bad "override gives $nm" ;; esac
    out=$(LAB_MACHINE_INSTANCE=$suite LAB_LABS_DIR=$LABS_DIR_DEFAULT python3 -I "$here/reader_machine_test.py" "$self" admin box 2>&1); st=$?
    echo "$out" | sed 's/^/     /' >&2
    [ $st = 0 ] && ok "reader machine test passes" || bad "reader machine test failed ($st)"
    LAB_MACHINE_INSTANCE=$suite "$self" machine down admin box >/dev/null 2>&1
    # 7. nothing of this suite is left over
    left=$(docker ps -aq --filter "label=io.tensteps.lab.suite=$suite" ; docker ps -aq --filter "name=tsl-$suite-"; docker network ls -q --filter "label=io.tensteps.lab.suite=$suite")
    [ -z "$left" ] && ok "no container of this suite is left" || bad "left over: $left"
    [ $rc = 0 ] && say "selftest: PASS" || say "selftest: FAIL"
    return $rc
}

# ---- dispatch ---------------------------------------------------------------------------------------
cmd=${1:-}; shift || true
case $cmd in
    build)    need_docker; build_common; resolve_tag; echo "$TAG" ;;
    shell)    cmd_shell "$@" ;;
    root)     cmd_shell --rootenv "$@" ;;
    run)      cmd_run "$@" ;;
    machine)  need_docker; machine_cmd "$@" ;;
    __supervise) supervise "$@" ;;
    check)    cmd_check "$@" ;;
    test)     cmd_test ;;
    smoke)    cmd_smoke ;;
    selftest) cmd_selftest ;;
    info)     cmd_info ;;
    *)
        echo "usage: docker.sh build | shell [GROUP|all] | root [--as root|learner] [GROUP] | machine up|shell|status|down GROUP [NAME]" >&2
        echo "       docker.sh test | smoke | check GROUP|all | run [--root] [--as USER] [GROUP] -- CMD... | selftest | info" >&2
        exit 64
        ;;
esac
