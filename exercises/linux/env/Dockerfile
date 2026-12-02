# syntax=docker/dockerfile:1
# Reader image. Build with docker.sh build (it passes the build arguments).
ARG BASE_IMAGE=ubuntu:24.04

FROM ${BASE_IMAGE} AS system
ENV DEBIAN_FRONTEND=noninteractive
ARG EXTRA_PACKAGES=""
COPY exercises/linux/env/packages.txt /tmp/lab-packages.txt
# 1. Remove the minimized-base excludes and reinstall what the base already
#    holds, so man pages, info pages and docs come back.
# 2. Install the reader tools and the packages that labs list.
# 3. Account, locale and indexes.
RUN set -eux; \
    rm -f /etc/dpkg/dpkg.cfg.d/excludes; \
    apt-get update; \
    dpkg-query -W -f='${binary:Package}\n' | xargs apt-get install -y --reinstall --no-install-recommends; \
    apt-get install -y --no-install-recommends $(sed 's/#.*//' /tmp/lab-packages.txt) ${EXTRA_PACKAGES}; \
    rm -f /usr/bin/man; dpkg-divert --quiet --remove --rename /usr/bin/man; \
    userdel -r ubuntu; \
    useradd --create-home --uid 1000 --shell /bin/bash --comment 'Lab learner' learner; \
    locale-gen en_US.UTF-8; update-locale LANG=en_US.UTF-8; \
    mandb -q; \
    rm -rf /var/lib/apt/lists/* /tmp/lab-packages.txt

FROM system AS book
ARG CONTENT_HASH
ARG LABS_DIR=exercises/linux/labs
COPY Step*.md Appendices.md Colophon.md metadata.yaml /book/
COPY samples /book/samples
COPY exercises /book/exercises
# The tag of the image is the hash of these files. Fail if the context differs.
RUN set -eux; cd /book; \
    got=$(find . -type f -print0 | LC_ALL=C sort -z | xargs -0 sha256sum | sha256sum | cut -d' ' -f1); \
    test "$got" = "$CONTENT_HASH" || { echo "content hash mismatch: $got != $CONTENT_HASH" >&2; exit 1; }
RUN set -eux; \
    install -o learner -g learner -m 0644 /book/exercises/linux/env/learner.bashrc /home/learner/.bashrc; \
    ln -s /book/exercises/linux/env/lab.sh /usr/local/bin/lab; \
    install -d -m 0755 /opt/lab /var/lab /var/lab/report /var/log/lab; \
    LAB_LABS=/book/${LABS_DIR} bash /book/exercises/linux/env/build-labs.sh; \
    chown -R root:root /book; chmod -R a+rX,go-w /book

ENV LANG=en_US.UTF-8 LANGUAGE=en_US:en LAB_LABS_DIR=${LABS_DIR}
LABEL io.tensteps.lab.reader=1 io.tensteps.lab.content=${CONTENT_HASH}
WORKDIR /book
USER learner
ENTRYPOINT ["/book/exercises/linux/env/entry.sh"]
CMD ["shell"]
