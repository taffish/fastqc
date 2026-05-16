taf-fastqc 0.12.1-r1

TAFFISH wrapper for FastQC, a quality-control tool for high-throughput
sequencing data.

Usage:
  taf-fastqc [TAF-APP-OPTION]
  taf-fastqc [FASTQC-CMD] [FASTQC-ARGS...]
  taf-fastqc [FASTQC-OPTION] [FASTQC-ARGS...]

TAF app options:
  -h, --help       Show this help text
  -v, --version    Show package and command version
  --compile        Print generated shell code instead of running it
  --               Stop parsing TAFFISH wrapper options

Upstream option calls:
  taf-fastqc -- --version
  taf-fastqc -- --help
  taf-fastqc --outdir fastqc_reports reads.fq.gz

Upstream commands:
  taf-fastqc fastqc --version
  taf-fastqc fastqc --help
  taf-fastqc fastqc reads.fq.gz

Recommended examples:
  taf-fastqc --version
  taf-fastqc fastqc --version
  taf-fastqc fastqc reads.fq.gz
  taf-fastqc fastqc --outdir fastqc_reports reads.fq.gz
  taf-fastqc fastqc --threads 4 --memory 512 --outdir fastqc_reports sample_R1.fq.gz sample_R2.fq.gz
  taf-fastqc fastqc --extract --svg --outdir fastqc_reports reads.fq.gz
  taf-fastqc fastqc --format sam --outdir fastqc_reports alignments.sam
  taf-fastqc fastqc --adapters adapters.txt --contaminants contaminants.txt reads.fq.gz
  taf-fastqc fastqc --limits limits.txt reads.fq.gz

Common FastQC options:
  -o, --outdir             Existing output directory for reports
  --extract                Extract the report zip after creation
  --noextract              Keep only the HTML and zip outputs
  --delete                 Delete the zip after --extract
  -f, --format             Force fastq, sam, bam, sam_mapped, or bam_mapped
  -t, --threads            Number of files processed in parallel
  --memory                 Base memory in MB per thread
  --svg                    Use SVG graphs in reports
  --nogroup                Disable base grouping for reads longer than 50 bp
  --expgroup               Use exponential base grouping
  --kmers                  K-mer length, 2 to 10
  --min_length             Artificial lower bound for sequence length grouping
  --dup_length             Sequence truncation length for duplicate detection
  --casava                 Treat input as raw Casava FASTQ groups
  --nofilter               Keep Casava reads flagged as poor quality
  --nano                   Treat input directories as Nanopore FAST5 data
  -c, --contaminants       Custom contaminant file
  -a, --adapters           Custom adapter file
  -l, --limits             Custom module limits file
  -d, --dir                Temporary directory
  -q, --quiet              Suppress progress messages
  -j, --java               Custom java executable path

Notes:
  - This command runs FastQC inside the TAFFISH container image.
  - The clearest command-mode form is taf-fastqc fastqc ...
  - taf-fastqc --help and taf-fastqc --version are handled by the TAFFISH
    command wrapper. Use taf-fastqc fastqc --version or taf-fastqc -- --version
    for the upstream FastQC version.
  - If the first argument is a FastQC option, taf-fastqc forwards it to fastqc,
    so taf-fastqc --outdir fastqc_reports reads.fq.gz also works.
  - The common option list above is not exhaustive. The wrapper calls the
    upstream fastqc script directly, so official FastQC command-line options
    can be used as upstream implements them.
  - FastQC writes one *_fastqc.html report and one *_fastqc.zip archive per
    input file unless --extract and --delete change this behavior.
  - The --outdir directory must already exist; FastQC will not create it.
  - The app targets non-interactive command-line FastQC. Upstream no-argument
    GUI mode is not useful inside a normal TAFFISH container.
  - Standard FASTQ, gzip FASTQ, bzip2 FASTQ, SAM, and BAM report paths are
    supported. Native arm64 validation does not cover --nano FAST5 mode because
    upstream JHDF5 native libraries are bundled for Linux amd64/i386.
  - For --nano FAST5 processing on arm64 hosts, use Docker/Podman amd64
    platform emulation.
  - Input and output paths should be accessible from the current working
    directory or from mounted user paths.

Container:
  image: ghcr.io/taffish/fastqc:0.12.1-r1
  supported backends: apptainer, podman, docker
  supported platforms: linux/amd64, linux/arm64

Upstream:
  project: FastQC
  homepage: https://www.bioinformatics.babraham.ac.uk/projects/fastqc/
  source:   https://github.com/s-andrews/FastQC
  release:  https://github.com/s-andrews/FastQC/releases/tag/v0.12.1
  license: GPL-3.0-or-later
  citation: Andrews S. FastQC: a quality control tool for high throughput sequence data. 2010.
