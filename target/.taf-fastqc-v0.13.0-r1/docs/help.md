fastqc 0.13.0-r1

Purpose:
  Check FASTQ, SAM or BAM read quality and create offline HTML/ZIP reports.

Usage:
  mkdir -p qc
  taf-fastqc fastqc --outdir qc reads.fastq.gz
  taf-fastqc -- --help

Common tasks:
  taf-fastqc fastqc --threads 8 --outdir qc sample1.fq.gz sample2.fq.gz
  taf-fastqc fastqc --png --outdir qc reads.fq
  taf-fastqc fastqc --extract --delete --outdir qc reads.fq
  taf-fastqc fastqc --format bam --outdir qc aligned.bam
  cat reads.fq | taf-fastqc fastqc --format fastq --outdir qc stdin:reads.fq
  taf-fastqc fastqc --min_length 50 --max_length 300 --outdir qc reads.fq
  taf-fastqc fastqc --adapters adapters.txt --outdir qc reads.fq

Required inputs:
  FASTQ (plain, gzip or bzip2), SAM or BAM; input files must be readable.
  --outdir must already exist. Without it, output is beside each input.

Common options:
  --threads N        Total threads; up to 4 per file, use multiples of 4 above 4.
  --memory MB        Base heap per concurrent file (default 512 MB).
  --png              Embed PNG instead of the default SVG plots in HTML.
  --phred64          Only for known legacy Phred+64 data; default is Phred+33.
  --min_length N     Ignore reads shorter than N bases.
  --max_length N     Ignore reads longer than N bases.
  --adapters FILE    Custom name-tab-sequence adapter list.
  --contaminants F   Custom name-tab-sequence contaminant list.
  --limits FILE     Custom QC limits; mirror the bundled limits.txt format.
  --dir DIR         Existing writable scratch directory.
  --nogroup         Per-base plots; avoid this for very long reads.

Key outputs:
  qc/reads_fastqc.html     Open directly in a local web browser.
  qc/reads_fastqc.zip      Metrics, summary and report images.
  --extract creates reads_fastqc/; --delete removes the ZIP after extraction.

Backend-specific use:
  Docker:    TAFFISH_CONTAINER_BACKEND=docker taf-fastqc fastqc --outdir qc reads.fq
  Podman:    TAFFISH_CONTAINER_BACKEND=podman taf-fastqc fastqc --outdir qc reads.fq
  Apptainer: TAFFISH_CONTAINER_BACKEND=apptainer taf-fastqc fastqc --outdir qc reads.fq
  Shared site config (administrator prepares readable /srv/fastqc-config):
  Docker: TAFFISH_CONTAINER_BACKEND=docker TAFFISH_DOCKER_RUN_ARGS='-v /srv/fastqc-config:/config:ro' taf-fastqc fastqc --adapters /config/adapters.txt --outdir qc reads.fq
  Podman: TAFFISH_CONTAINER_BACKEND=podman TAFFISH_PODMAN_RUN_ARGS='-v /srv/fastqc-config:/config:ro' taf-fastqc fastqc --adapters /config/adapters.txt --outdir qc reads.fq
  Apptainer: TAFFISH_CONTAINER_BACKEND=apptainer TAFFISH_APPTAINER_RUN_ARGS='--bind /srv/fastqc-config:/config:ro' taf-fastqc fastqc --adapters /config/adapters.txt --outdir qc reads.fq

Immediate notes:
  Input-leading calls need the explicit fastqc command shown above.
  Same-named reports can be overwritten: use a separate output directory per run.
  Do not use old -o, --svg, --kmers, --nano or --minlength flags with 0.13.0.
  WARN/FAIL QC modules are scientific flags, not necessarily execution failures.
  The upstream warning spelling "Phred32" means Phred+33; check known encoding.
  Legacy FAST5 is not validated here; use FASTQ for reproducible QC.
  For paths with spaces, see the tested quoting examples in the README.

Desktop GUI:
  Docker: TAFFISH_CONTAINER_BACKEND=docker TAFFISH_DOCKER_RUN_ARGS='-p 127.0.0.1:15800:5800' taf-fastqc fastqc-gui --host-port 15800 --outdir gui-output --log-dir gui-logs
  Podman: TAFFISH_CONTAINER_BACKEND=podman TAFFISH_PODMAN_RUN_ARGS='-p 127.0.0.1:15800:5800' taf-fastqc fastqc-gui --host-port 15800 --outdir gui-output --log-dir gui-logs
  Apptainer: TAFFISH_CONTAINER_BACKEND=apptainer taf-fastqc fastqc-gui --port 15800 --bind-address 127.0.0.1 --display :87 --outdir gui-output --log-dir gui-logs
  Wait for ready, then open the printed host URL in your browser.
  Open reads with File > Open; save with File > Save Report to gui-output.
  Ctrl-C stops this session; --log-dir keeps private diagnostic logs.
  Remote: ssh -L 15800:127.0.0.1:15800 USER@HOST, then open the local URL.
  No authentication: never expose the port publicly. Choose other ports if busy.
  Do not run bare fastqc without input; use fastqc-gui for desktop sessions.

More help:
  taf-fastqc -- --help
  https://github.com/taffish/fastqc

Wrapper options:
  taf-fastqc --help       Show this TAFFISH help.
  taf-fastqc --version    Show wrapper version.
  taf-fastqc --compile    Print generated shell.
  taf-fastqc -- --version Show upstream version.
