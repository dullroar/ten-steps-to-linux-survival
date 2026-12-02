# Accounts of the lab, sourced by service and peer hooks (as root).
# Lab passwords are public on purpose: the endpoints are disposable, local and
# unreachable from outside the container network.
LAB_MYUSER_PASSWORD=mypassword
LAB_LEARNER_PEER_PASSWORD=learnerpw
lab_ensure_myuser() {
    id myuser >/dev/null 2>&1 || useradd --create-home --uid 1001 --shell /bin/bash --comment 'Lab account myuser' myuser
}
