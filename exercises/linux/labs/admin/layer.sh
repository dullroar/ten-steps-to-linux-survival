#!/bin/bash
# Layer step of the admin lab: state that only the admin environment has. Runs as root, after
# packages.layer.txt (finit) and absent.txt (traceroute is purged). See README.md.
set -eu
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
p=$here/provision

# --- a second real account for `sudo crontab -e -u otheruser`
id otheruser >/dev/null 2>&1 || useradd --create-home --shell /bin/bash --comment 'Second account of the admin lab' otheruser
passwd --lock otheruser >/dev/null

# --- locate and crontab work for the learner's own session. The learner shell has no_new_privs,
# so the setgid bit of /usr/bin/plocate and /usr/bin/crontab is of no use there: supplementary
# groups do the same job. (plocate.db is readable by group plocate; the crontab spool by crontab.)
usermod -aG plocate,crontab learner

# --- /etc/init.d/samba (Ubuntu 24.04 has smbd and nmbd scripts, not this name) and a loopback smb.conf
install -m 0755 "$p/samba.init" /etc/init.d/samba
install -m 0644 "$p/smb.conf" /etc/samba/smb.conf
install -d -m 0755 /var/log/samba

# --- the lab machine: finit as PID 1.
# The Ubuntu container image diverts /sbin/initctl to a stub that does nothing (it keeps package
# scripts quiet). finit-sysv makes reboot, shutdown, halt and poweroff links to the real initctl,
# so give the real one back.
rm -f /sbin/initctl
dpkg-divert --quiet --remove --rename /sbin/initctl
# A container has no RTC, no random-seed device, no modules, no network events: set those plugins aside.
install -d /lib/finit/disabled
for pl in urandom rtc modprobe modules-load netlink alsa-utils dbus x11-common procps resolvconf tty; do
    [ -e "/lib/finit/plugins/$pl.so" ] && mv "/lib/finit/plugins/$pl.so" /lib/finit/disabled/
done
# The machine runs cron (a real service) and labsvc (a service that needs two seconds to stop).
install -d /etc/finit.d/disabled
for f in /etc/finit.d/*.conf; do [ -e "$f" ] && mv "$f" /etc/finit.d/disabled/; done
install -m 0755 "$p/labsvc" /usr/local/sbin/labsvc
install -m 0755 "$p/init" /usr/local/sbin/lab-init
cat > /etc/finit.d/lab.conf <<'C'
service [2345] cron -f -- cron daemon
service [2345] kill:5 /usr/local/sbin/labsvc -- lab service (flushes for two seconds when stopped)
C
chmod -R a+rX /etc/finit.d

# --- the local FreeRDP stand-in repository belongs to root; let git clone it for any user
git config --system --add safe.directory /opt/lab/admin/FreeRDP.git
