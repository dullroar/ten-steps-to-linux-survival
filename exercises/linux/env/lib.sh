# Shared helpers. Run me when: a lab script or entry.sh needs them.
#
# Source this file inside the lab container (root or learner):
#     . /book/exercises/linux/env/lib.sh
# It sets the LAB_* variables, then defines helpers for services, for running
# a command as the learner and for writing a replay report. See CONTRACT.md.

LAB_BOOK=${LAB_BOOK:-/book}
LAB_LABS=${LAB_LABS:-$LAB_BOOK/${LAB_LABS_DIR:-exercises/linux/labs}}
LAB_ENV=$LAB_BOOK/exercises/linux/env
LAB_RUN=${LAB_RUN:-/run/lab}
LAB_LOG=${LAB_LOG:-/var/log/lab}
LAB_REPORT_DIR=${LAB_REPORT_DIR:-/var/lab/report}
LAB_PRACTICE=${LAB_PRACTICE:-/home/learner/practice}
LAB_PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin

# Legacy case groups of each lab group (plans/archive/docker-self-study/plan.md).
lab_legacy_groups() {
    case $1 in
        start) echo "intro shell" ;;
        files) echo "files" ;;
        search) echo "find grep pipes" ;;
        editor) echo "vi" ;;
        network) echo "network" ;;
        operations) echo "process help" ;;
        admin) echo "scripts appendix" ;;
        *) echo "" ;;
    esac
}
lab_all_groups() { echo "start files search editor network operations admin"; }

lab_log() { printf 'lab: %s\n' "$*" >&2; }

# lab_as USER CMD...   Run CMD as learner or root with a clean environment.
#   LAB_STRICT=1 (default for the learner): empty capability sets and no_new_privs.
#   LAB_STRICT=0: keep the container's capabilities so that sudo works.
lab_as() {
    local user=$1; shift
    local home=/home/learner drop=()
    [ "$user" = root ] && home=/root
    if [ "$user" = learner ] && [ "${LAB_STRICT:-1}" = 1 ]; then
        drop=(--bounding-set=-all --inh-caps=-all --no-new-privs)
    fi
    setpriv --reuid="$user" --regid="$user" --init-groups "${drop[@]}" -- \
        env -i "HOME=$home" "USER=$user" "LOGNAME=$user" SHELL=/bin/bash \
        LANG=en_US.UTF-8 LANGUAGE=en_US:en "PATH=$LAB_PATH" "TERM=${TERM:-xterm}" \
        "LAB_BOOK=$LAB_BOOK" "LAB_PRACTICE=$LAB_PRACTICE" "LAB_GROUP=${LAB_GROUP:-}" "LAB_LABS_DIR=${LAB_LABS_DIR:-exercises/linux/labs}" \
        "$@"
}
# Strict learner: what the reader's own shell is. No sudo.
lab_learner() { LAB_STRICT=1 lab_as learner "$@"; }
# Learner in the root exercise environment: the container's capabilities stay
# in the bounding set, so sudo (with the lab's sudoers file) works.
lab_learner_priv() { LAB_STRICT=0 lab_as learner "$@"; }

# lab_pty "COMMAND LINE"   Run it as the learner on a pseudo-terminal, like the reader's shell.
# Some commands (ps -a) need a terminal to behave as the book shows. See pty-run.sh.
lab_pty() { lab_learner bash "$LAB_ENV/pty-run.sh" "$1"; }

# lab_practice_start   Seed the practice root with the existing workspace.sh.
lab_practice_start() { lab_learner bash "$LAB_BOOK/exercises/linux/workspace.sh" start >/dev/null; }

# ---- report -----------------------------------------------------------------
LAB_REPORT_COLUMNS='row	status	assertions	expected_status	observed_status	command	diagnostic	scenario	seq	detail'
lab_report_init() { printf '%s\n' "$LAB_REPORT_COLUMNS" > "$1"; }
# lab_report_row FILE ROW STATUS ASSERTIONS EXPECTED OBSERVED COMMAND DIAGNOSTIC SCENARIO SEQ [DETAIL]
lab_report_row() {
    local file=$1; shift
    local out="" f i=0
    for f in "$@"; do
        f=${f//$'\t'/ }; f=${f//$'\n'/ }
        out+=${out:+$'\t'}$f
        i=$((i + 1))
    done
    while [ "$i" -lt 10 ]; do out+=$'\t'; i=$((i + 1)); done
    printf '%s\n' "$out" >> "$file"
}

# ---- services (same container, loopback) ------------------------------------
# labs/GROUP/services/NAME/{start,ready,stop}. See CONTRACT.md.
lab_hook() { # TIMEOUT LOGNAME PATH [ARG...]   run a hook as root, log to LAB_LOG
    local t=$1 name=$2 path=$3; shift 3
    timeout --kill-after=5 "$t" "$path" "$@" >> "$LAB_LOG/$name.log" 2>&1
}
lab_service_names() { # GROUP
    local d
    for d in "$LAB_LABS/$1"/services/*/; do [ -d "$d" ] && basename "$d"; done | LC_ALL=C sort
}
lab_service_start() { # GROUP NAME   start, then poll ready. Return 0 or 1.
    local g=$1 n=$2 d="$LAB_LABS/$1/services/$2" t=30 end
    [ -f "$d/ready-timeout" ] && t=$(tr -dc '0-9' < "$d/ready-timeout")
    export LAB_GROUP=$g LAB_SERVICE=$n LAB_SERVICE_DIR="$LAB_RUN/$g/$n"
    mkdir -p "$LAB_SERVICE_DIR"
    echo "$g/$n" >> "$LAB_RUN/started"
    if ! lab_hook 60 "$g-$n" "$d/start"; then lab_log "service $g/$n: start failed (see $LAB_LOG/$g-$n.log)"; return 1; fi
    end=$((SECONDS + t))
    while ! lab_hook 10 "$g-$n" "$d/ready"; do
        if [ $SECONDS -ge $end ]; then lab_log "service $g/$n: not ready after ${t}s"; return 1; fi
        sleep 0.25
    done
    lab_log "service $g/$n ready"
}
lab_services_start() { # GROUP...
    local g n
    mkdir -p "$LAB_RUN" "$LAB_LOG"
    for g in "$@"; do
        for n in $(lab_service_names "$g"); do lab_service_start "$g" "$n" || return 1; done
    done
}
lab_services_stop() { # stop in reverse order; return 1 if any stop failed
    local rc=0 line g n
    [ -f "$LAB_RUN/started" ] || return 0
    while read -r line; do
        g=${line%%/*}; n=${line#*/}
        export LAB_GROUP=$g LAB_SERVICE=$n LAB_SERVICE_DIR="$LAB_RUN/$g/$n"
        if ! lab_hook 20 "$g-$n" "$LAB_LABS/$g/services/$n/stop"; then
            lab_log "service $g/$n: stop failed (see $LAB_LOG/$g-$n.log)"; rc=1
        fi
    done < <(tac "$LAB_RUN/started")
    rm -f "$LAB_RUN/started"
    return $rc
}

# ---- root exercise environment ----------------------------------------------
# lab_rootenv_setup GROUP...  sudoers files and root-setup hooks.
lab_rootenv_setup() {
    local g f any=0
    mkdir -p "$LAB_RUN" "$LAB_LOG"
    for g in "$@"; do
        f="$LAB_LABS/$g/sudoers"
        if [ -f "$f" ]; then
            any=1
            install -m 0440 -o root -g root "$f" "/etc/sudoers.d/90-lab-$g"
            visudo -cf "/etc/sudoers.d/90-lab-$g" >/dev/null || { lab_log "bad sudoers file of $g"; return 1; }
        fi
    done
    if [ $any = 0 ]; then
        echo 'learner ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/90-lab-default
        chmod 0440 /etc/sudoers.d/90-lab-default
    fi
    for g in "$@"; do
        f="$LAB_LABS/$g/root-setup.sh"
        if [ -f "$f" ]; then
            LAB_GROUP=$g lab_hook 120 "$g-root-setup" bash "$f" || { lab_log "root-setup.sh of $g failed"; return 1; }
        fi
    done
}

# lab_finish_build   Final build-time step: indexes, versions, cleanup.
lab_finish_build() {
    command -v mandb >/dev/null && mandb -q || true
    command -v updatedb >/dev/null && updatedb || true
    {
        . /etc/os-release; echo "os: $PRETTY_NAME"
        for p in bash coreutils python3 vim-common vim man-db info procps openssh-client curl sudo findutils grep tar zip unzip; do
            v=$(dpkg-query -W -f='${Version}' "$p" 2>/dev/null) && echo "$p: $v"
        done
        echo "bash: $(bash --version | head -1)"
        echo "python3: $(python3 --version)"
        echo "vi: $(readlink -f "$(command -v vi)")"
    } > /etc/lab-versions.txt
    rm -rf /var/lib/apt/lists/*
    chmod -R a+rX /opt/lab 2>/dev/null || true
}
