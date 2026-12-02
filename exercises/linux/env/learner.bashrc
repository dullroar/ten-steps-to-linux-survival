# Learner shell settings for the reader image. No aliases, so the commands
# behave as the book prints them (for example type ls shows a file).
case $- in *i*) ;; *) return ;; esac
HISTCONTROL=ignoredups
HISTSIZE=1000
shopt -s histappend checkwinsize
PS1='\u@\h:\w\$ '

# "lab reset" deletes and rebuilds the practice root. A command cannot change the
# directory of the shell that runs it, so in the interactive shell "lab" is a function:
# it runs the script from / (nothing is deleted under it), then returns this shell to the
# same directory if it exists again, else to the practice root. Scripts and "bash -c"
# use the program /usr/local/bin/lab, which this function leaves alone.
lab() {
    if [ "${1:-}" != reset ]; then command lab "$@"; return; fi
    local here=$PWD root rc
    root=$(command lab where) || return
    case $here/ in "$root"/*) ;; *) command lab reset; return ;; esac
    ( cd / && command lab reset ); rc=$?
    cd "$here" 2>/dev/null || cd "$root" 2>/dev/null || cd
    return $rc
}
