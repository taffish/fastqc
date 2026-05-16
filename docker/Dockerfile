ARG FASTQC_VERSION=0.12.1

FROM debian:12-slim AS fetcher

ENV DEBIAN_FRONTEND=noninteractive
ARG FASTQC_VERSION

RUN set -eux; \
    for attempt in 1 2 3; do \
      if apt-get -o Acquire::Retries=3 update \
       && apt-get -o Acquire::Retries=3 install -y --no-install-recommends \
            ca-certificates \
            curl \
            unzip; then \
        break; \
      fi; \
      if [ "$attempt" = "3" ]; then exit 1; fi; \
      apt-get clean; \
      rm -rf /var/lib/apt/lists/*; \
      sleep 5; \
    done; \
    rm -rf /var/lib/apt/lists/*

WORKDIR /tmp/build

RUN curl -fsSL "https://www.bioinformatics.babraham.ac.uk/projects/fastqc/fastqc_v${FASTQC_VERSION}.zip" \
      -o fastqc.zip \
 && unzip -q fastqc.zip -d /opt \
 && chmod 0755 /opt/FastQC/fastqc \
 && find /opt/FastQC/Help -type d -name .svn -prune -exec rm -rf {} +

FROM debian:12-slim

ENV DEBIAN_FRONTEND=noninteractive
ARG FASTQC_VERSION

RUN set -eux; \
    for attempt in 1 2 3; do \
      if apt-get -o Acquire::Retries=3 update \
       && apt-get -o Acquire::Retries=3 install -y --no-install-recommends \
            bzip2 \
            fontconfig \
            fonts-dejavu-core \
            gzip \
            openjdk-17-jre-headless \
            perl \
            unzip; then \
        break; \
      fi; \
      if [ "$attempt" = "3" ]; then exit 1; fi; \
      apt-get clean; \
      rm -rf /var/lib/apt/lists/*; \
      sleep 5; \
    done; \
    rm -rf /var/lib/apt/lists/*

COPY --from=fetcher /opt/FastQC /opt/FastQC

ENV PATH=/opt/FastQC:${PATH}

RUN fastqc --version | grep -Fx "FastQC v${FASTQC_VERSION}" >/dev/null \
 && fastqc --help 2>&1 | grep -F "FastQC - A high throughput sequence QC analysis tool" >/dev/null \
 && java -version 2>&1 | grep -E "version|openjdk" >/dev/null \
 && perl -MFindBin -MGetopt::Long -e 'print qq(ok\n)' | grep -Fx ok >/dev/null

RUN set -eux; \
    mkdir -p /tmp/fastqc-test/out; \
    cd /tmp/fastqc-test; \
    printf "@r1\nACGTACGTACGTACGTACGTACGT\n+\nFFFFFFFFFFFFFFFFFFFFFFFF\n@r2\nTGCATGCATGCATGCATGCATGCA\n+\nFFFFFFFFFFFFFFFFFFFFFFFF\n" > reads.fq; \
    fastqc --quiet --outdir out reads.fq; \
    test -s out/reads_fastqc.html; \
    test -s out/reads_fastqc.zip; \
    unzip -p out/reads_fastqc.zip reads_fastqc/summary.txt | grep -F "Basic Statistics" >/dev/null; \
    gzip -c reads.fq > reads.fastq.gz; \
    mkdir -p gzout; \
    fastqc --quiet --outdir gzout reads.fastq.gz; \
    test -s gzout/reads_fastqc.html; \
    test -s gzout/reads_fastqc.zip; \
    bzip2 -c reads.fq > reads.fastq.bz2; \
    mkdir -p bzout; \
    fastqc --quiet --outdir bzout reads.fastq.bz2; \
    test -s bzout/reads_fastqc.html; \
    test -s bzout/reads_fastqc.zip; \
    printf "@HD\tVN:1.0\tSO:unsorted\n@SQ\tSN:chr1\tLN:1000\nr1\t0\tchr1\t1\t60\t24M\t*\t0\t0\tACGTACGTACGTACGTACGTACGT\tFFFFFFFFFFFFFFFFFFFFFFFF\n" > reads.sam; \
    mkdir -p samout; \
    fastqc --quiet --format sam --outdir samout reads.sam; \
    test -s samout/reads_fastqc.html; \
    test -s samout/reads_fastqc.zip; \
    printf "Adapter1\tACGTACGTACGT\n" > adapters.txt; \
    mkdir -p optout; \
    fastqc --quiet --nogroup --svg --kmers 5 --memory 256 --threads 1 --adapters adapters.txt --outdir optout reads.fq; \
    test -s optout/reads_fastqc.html; \
    test -s optout/reads_fastqc.zip; \
    unzip -l optout/reads_fastqc.zip | grep -F ".svg" >/dev/null; \
    mkdir -p extractout; \
    fastqc --quiet --extract --outdir extractout reads.fq; \
    test -d extractout/reads_fastqc; \
    test -s extractout/reads_fastqc/fastqc_data.txt; \
    cd /; \
    rm -rf /tmp/fastqc-test

WORKDIR /root

ENV TAFFISH_ENV=TAFFISH
ENV TAFFISH_NAME=fastqc
