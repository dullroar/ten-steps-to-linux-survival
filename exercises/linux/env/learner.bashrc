# Learner shell settings for the reader image. No aliases, so the commands
# behave as the book prints them (for example type ls shows a file).
case $- in *i*) ;; *) return ;; esac
HISTCONTROL=ignoredups
HISTSIZE=1000
shopt -s histappend checkwinsize
PS1='\u@\h:\w\$ '
