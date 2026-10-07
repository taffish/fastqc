ARG BASE=debian:12-slim@sha256:3783cc01769c7b2b1b83a5c5ad96c815348e28ed7da68e2e3687004faa906251
FROM ${BASE} AS base
RUN apt-get -o Acquire::Retries=3 update \
 && apt-get -o Acquire::Retries=3 install -y --no-install-recommends ca-certificates \
 && sed -i 's|http://deb.debian.org|https://deb.debian.org|g' /etc/apt/sources.list.d/debian.sources \
 && rm -rf /var/lib/apt/lists/* /var/cache/apt/archives/*
FROM base AS fetcher
RUN apt-get -o Acquire::Retries=3 update \
 && apt-get -o Acquire::Retries=3 install -y --no-install-recommends ca-certificates curl unzip \
 && cd /tmp && apt-get download novnc=1:1.3.0-1 \
 && dpkg-deb -x novnc_*.deb /opt/novnc-payload \
 && rm -rf /var/lib/apt/lists/*
RUN curl -fL --retry 3 https://github.com/s-andrews/FastQC/releases/download/v0.13.0/fastqc_v0.13.0.zip -o /tmp/fastqc.zip \
 && echo 'c9504d47752e79ecfe61691e09bf367fc3f15167ac3fe83d9e33534fffbcc301  /tmp/fastqc.zip' | sha256sum -c - \
 && unzip -q /tmp/fastqc.zip -d /opt \
 && chmod 0755 /opt/FastQC/fastqc

FROM base
RUN apt-get -o Acquire::Retries=3 update \
 && apt-get -o Acquire::Retries=3 install -y --no-install-recommends \
      python3 openjdk-17-jre-headless fontconfig fonts-dejavu-core unzip gzip bzip2 \
 && rm -rf /var/lib/apt/lists/* /var/cache/apt/archives/*
# noVNC 仅需静态网页；不把 Debian novnc 元包的 Node/OpenStack CLI 依赖带入 runtime。
RUN apt-get -o Acquire::Retries=3 update \
 && apt-get -o Acquire::Retries=3 install -y --no-install-recommends \
      openjdk-17-jre xvfb x11-utils openbox x11vnc websockify python3-websockify xdotool \
 && rm -rf /var/lib/apt/lists/* /var/cache/apt/archives/*
COPY --from=fetcher /opt/FastQC /opt/FastQC
COPY --from=fetcher /opt/novnc-payload/usr/share/novnc /usr/share/novnc
COPY --from=fetcher /opt/novnc-payload/usr/share/doc/novnc/copyright /usr/share/novnc/DEBIAN-COPYRIGHT
COPY docker/smoke.py /usr/local/libexec/fastqc/smoke.py
COPY docker/rfb-probe.py docker/gui-test.py /usr/local/libexec/fastqc/
COPY docker/fastqc-gui /usr/local/bin/fastqc-gui
ENV PATH=/opt/FastQC:${PATH} \
    PYTHONDONTWRITEBYTECODE=1 \
    TAFFISH_ENV=TAFFISH \
    TAFFISH_NAME=fastqc
# 构建门只验证稳定的版本、帮助与解释器；HTML/PNG/SVG 全部留给离线 runtime smoke。
RUN chmod 0755 /usr/local/bin/fastqc-gui \
 && fastqc-gui --help >/dev/null \
 && fastqc --version | grep -Fx 'FastQC v0.13.0' \
 && fastqc --help | grep -F -- '--phred64' \
 && python3 -c 'import argparse, gzip, bz2, zipfile' \
 && java -version
WORKDIR /tmp
