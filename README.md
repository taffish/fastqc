# FastQC

FastQC checks read quality in FASTQ, SAM or BAM files and produces an offline HTML report and a ZIP archive for each input.

FastQC is developed by [Simon Andrews and contributors](https://github.com/s-andrews/FastQC). [TAFFISH](https://taffish.com) maintains this package and its container images.

> If you find TAFFISH useful in your research, please [cite our paper](https://doi.org/10.1093/bioinformatics/btag825).

**TAFFISH Tool** · `fastqc` · `0.13.0-r1`

📖 **Documentation** — Find installation instructions and package help on [TAFFISH Hub](https://taffish.github.io/en/apps/fastqc/0.13.0-r1/).\
📦 **Container images** — Available on [Docker Hub](https://hub.docker.com/r/taffish/fastqc) and [GHCR](https://github.com/taffish/fastqc/pkgs/container/fastqc).

**[Installation](#installation) · [Quick Start](#quick-start) · [Usage](#usage) · [Graphical Interface](#graphical-interface) · [Inputs and Outputs](#inputs-and-outputs) · [Technical Details](#technical-details) · [Citation](#license-and-citation)**

## What's Included

TAFFISH provides two entry points for **FastQC 0.13.0**.

- `fastqc` writes an HTML report and ZIP archive for each input. Put `fastqc` between the TAFFISH launcher and the first filename.
- `fastqc-gui` starts a desktop session. Open the displayed URL in your browser. Keep it on localhost because the session has no authentication.

## Installation

New to TAFFISH? [Install TAFFISH](https://github.com/taffish/taffish-docs/blob/main/en/quick-start.en.md#install-taffish) and prepare a supported container backend first.

```sh
taf update
taf install fastqc 0.13.0-r1
```

## Quick Start

Start in a writable directory containing `reads.fastq.gz`. Use a new `qc`
directory for this run: FastQC can overwrite reports with the same name.

```sh
mkdir qc &&
  taf-fastqc-v0.13.0-r1 fastqc --outdir qc reads.fastq.gz
```

Open `qc/reads_fastqc.html` in your browser. The report is self-contained;
you do not need to start the desktop interface or a server. Use
`qc/reads_fastqc.zip` for the underlying metrics, summary and images.

## Usage

Name `fastqc` after the launcher, especially when the next argument is a
filename. For example, use `taf-fastqc fastqc reads.fq`, not `taf-fastqc reads.fq`:
command mode would try to run `reads.fq` as a program. The `taf-fastqc` alias
may point to another version; check it with `taf-fastqc --version`.

### Check multiple files or select a format

Create a separate, writable `qc` directory for each example. `--outdir` must
already exist. Without it, FastQC writes beside each input, which fails for
read-only input directories. Keep files with matching basenames in separate runs.

FastQC defaults to four threads in total and can use up to four per file.
For parallel files, increase `--threads` in multiples of four. `--memory` sets
the base Java heap per concurrent file (512 MB by default), not the container limit.

```sh
taf-fastqc-v0.13.0-r1 fastqc --threads 8 --outdir qc sample1.fq.gz sample2.fq.gz
taf-fastqc-v0.13.0-r1 fastqc --format bam --outdir qc aligned.bam
cat reads.fq | taf-fastqc-v0.13.0-r1 fastqc --format fastq --outdir qc stdin:reads.fq
```

### Change the plots or restrict read lengths

The first command embeds PNG plots in the HTML and extracts the ZIP. The
second limits analysis to reads 50–300 bases long. Run them in separate
output directories because both derive their report names from `reads.fq`.

```sh
mkdir qc-png &&
  taf-fastqc-v0.13.0-r1 fastqc --png --extract --outdir qc-png reads.fq
mkdir qc-length &&
  taf-fastqc-v0.13.0-r1 fastqc --min_length 50 --max_length 300 --outdir qc-length reads.fq
```

### Use paths with spaces

The tested launcher reconstructs the command. Keep the inner literal quotes
around paths containing spaces:

```sh
mkdir -p 'qc output'
taf-fastqc-v0.13.0-r1 fastqc --outdir "'qc output'" "'reads input.fq'"
```

<details>
<summary>Select a backend explicitly</summary>

Create a new `qc` directory, then choose one command. The FastQC arguments
are the same for Docker, Podman and Apptainer:

```sh
TAFFISH_CONTAINER_BACKEND=docker taf-fastqc-v0.13.0-r1 fastqc --outdir qc reads.fq
TAFFISH_CONTAINER_BACKEND=podman taf-fastqc-v0.13.0-r1 fastqc --outdir qc reads.fq
TAFFISH_CONTAINER_BACKEND=apptainer taf-fastqc-v0.13.0-r1 fastqc --outdir qc reads.fq
```

</details>

### Check versions and help

The first pair describes the installed TAFFISH package. The second pair
queries FastQC itself.

```sh
taf-fastqc-v0.13.0-r1 --version
taf-fastqc-v0.13.0-r1 --help

taf-fastqc-v0.13.0-r1 fastqc --version
taf-fastqc-v0.13.0-r1 fastqc --help
```

With the alias, `taf-fastqc -- --help` and `taf-fastqc -- --version` also
reach the upstream launcher through its default entry.

For the original help, run `taf-fastqc-v0.13.0-r1 fastqc --help`. See
[FastQC 0.13.0-r1 on TAFFISH Hub](https://taffish.github.io/en/apps/fastqc/0.13.0-r1/)
for structured guides, parameter descriptions and command previews where available.

## Graphical Interface

For an interactive session, `fastqc-gui` starts the official FastQC Swing
desktop in your browser. The helper manages the display, session, readiness,
ports, logs and signals. The FastQC application itself is unchanged.

**There is no authentication.** Keep the session on loopback. Docker and
Podman publish the container port only on `127.0.0.1` in these examples;
Apptainer shares the host network, so bind its listener to `127.0.0.1`.
Never expose a session on a public interface. Internal VNC always uses loopback.

Choose unused HTTP and VNC ports and a free display. The helper refuses busy
endpoints without removing them. `--host-port` changes only the printed URL;
it does not publish a port or change the listener. Select the backend explicitly:
`TAFFISH_DOCKER_RUN_ARGS` alone does not select Docker.

Start in the directory containing your reads. Save reports in a fresh, mounted
`gui-output` directory, not the private temporary home. Existing reports can
be overwritten. These examples keep diagnostic logs under `gui-logs`.
Choose **one** command:

```sh
TAFFISH_CONTAINER_BACKEND=docker TAFFISH_DOCKER_RUN_ARGS='-p 127.0.0.1:15800:5800' taf-fastqc-v0.13.0-r1 fastqc-gui --host-port 15800 --outdir gui-output --log-dir gui-logs
TAFFISH_CONTAINER_BACKEND=podman TAFFISH_PODMAN_RUN_ARGS='-p 127.0.0.1:15800:5800' taf-fastqc-v0.13.0-r1 fastqc-gui --host-port 15800 --outdir gui-output --log-dir gui-logs
TAFFISH_CONTAINER_BACKEND=apptainer taf-fastqc-v0.13.0-r1 fastqc-gui --port 15800 --bind-address 127.0.0.1 --display :87 --outdir gui-output --log-dir gui-logs
```

1. Read the startup URL, SSH and log instructions. Wait for the separate `ready` message.
2. For a remote host, first run `ssh -L 15800:127.0.0.1:15800 USER@HOST` on your computer. Open the printed loopback URL in your local browser.
3. Use **File > Open** to load reads and **File > Save Report** to save the HTML and ZIP in `gui-output`.
4. Press Ctrl-C in the launching terminal to stop the session before starting another.

<details>
<summary>Session size, logs and shutdown behavior</summary>

Ctrl-C exits 130, TERM exits 143; the session supervises Xvfb, the window manager,
VNC, the bridge and the actual Java application. Component failure is nonzero,
prints log tails and cleans only owned process groups/display endpoints.
The private session root is 0700. `--log-dir` retains it under an explicit
mounted parent after shutdown; without it logs are temporary and disappear
with a removed container. No shared HOME/cache/config changes are needed.
Desktop defaults to 1440x900, supports 1200x768 through 3840x2160, and the browser
can scale it. The window has space for decorations and the noVNC control tab.

</details>

## Inputs and Outputs

FastQC accepts plain, gzip and bzip2 FASTQ, including concatenated compressed
streams, as well as SAM and BAM. It does not download a database or model.

| Input | Meaning |
| --- | --- |
| FASTQ, SAM, BAM | Project-specific reads/alignments; not a downloadable fixed database |
| adapters / contaminants | Optional user-curated name-tab-sequence text |
| limits | Optional module thresholds/visibility; use bundled format |
| stdin:name.fq | Explicitly named FASTQ stdin stream; use `--format fastq` |

### Read the reports

Each input produces `*_fastqc.html` and `*_fastqc.zip`. ZIP includes
`fastqc_data.txt`, `summary.txt`, report images and HTML. The standalone HTML
embeds its images and styles; the ordinary upstream credit link is not a
runtime dependency. Open it directly in a local browser after the job finishes.

SVG is the default for HTML plots; `--png` selects embedded PNG. The ZIP
may contain both types even with `--png`: check the HTML, not filename presence,
when deciding which format was selected. `--extract` expands the ZIP;
`--delete` removes the ZIP only with extraction. Existing output can be
overwritten. Separate output roots also avoid basename collisions.

QC WARN/FAIL modules describe biological/library properties and do not by
themselves imply process failure. Tiny synthetic fixtures are not meaningful
biological QC datasets. Mean Length follows upstream integer rounding and the
median is the upstream convention, not a TAFFISH reimplementation.

### Use your own configuration

FastQC includes small, fixed adapter, contaminant and limit files in the
image. There is no separate catalog, network installer, automatic discovery,
resumable download or system-wide model installation. The upstream files and
GPL/JHDF5 notices remain in `/opt/FastQC`.

`--adapters`, `--contaminants`, and `--limits` are resource-type-specific
overrides. Omit them to use bundled defaults; no discovery needs disabling.
Use the same flags with readable personal files in the current project.
User-owned inputs keep their own redistribution/privacy constraints; do not
bundle clinical or restricted data in the image.

<details>
<summary>Mount a shared configuration directory read-only</summary>

Administrators may prepare a versioned, readable directory such as
`/srv/fastqc-config/project-v1` once; ordinary users can reuse it read-only.
Use directory traversal/read permissions suitable for the site's users, never
make a shared configuration tree writable merely to run FastQC. Record hashes
and provenance of custom configurations with the scientific project. TAFFISH
does not choose scientific adapters or modify these files automatically.

Create a fresh `qc` output directory first. Choose one backend and replace
`/srv/fastqc-config` with the directory containing `adapters.txt`:

```sh
TAFFISH_CONTAINER_BACKEND=docker TAFFISH_DOCKER_RUN_ARGS='-v /srv/fastqc-config:/config:ro' taf-fastqc-v0.13.0-r1 fastqc --adapters /config/adapters.txt --outdir qc reads.fq
TAFFISH_CONTAINER_BACKEND=podman TAFFISH_PODMAN_RUN_ARGS='-v /srv/fastqc-config:/config:ro' taf-fastqc-v0.13.0-r1 fastqc --adapters /config/adapters.txt --outdir qc reads.fq
TAFFISH_CONTAINER_BACKEND=apptainer TAFFISH_APPTAINER_RUN_ARGS='--bind /srv/fastqc-config:/config:ro' taf-fastqc-v0.13.0-r1 fastqc --adapters /config/adapters.txt --outdir qc reads.fq
```

</details>

FastQC leaves `/opt/FastQC` and `/usr` unchanged. Java writes temporary font
and rendering data to `/tmp` or an existing writable directory set with
`--dir`. Python test fixtures use their own temporary directories. Save results
in the launcher's mounted working directory or an explicit writable mount.

## Technical Details

The `ghcr.io/taffish/fastqc:0.13.0-r1` image contains the official compiled
FastQC 0.13.0 distribution. TAFFISH leaves the analysis algorithms and Python 3
launcher unchanged. The default command is `fastqc ::*ARGV*::`; Java performs
analysis and renders reports. The wrapper sets `--init` for Docker and Podman.

[Official 0.13.0 release](https://github.com/s-andrews/FastQC/releases/tag/v0.13.0);
tag commit `da2674c2687d1e3296b34a696421b33b93cc8123`.
Compiled ZIP SHA256:
`c9504d47752e79ecfe61691e09bf367fc3f15167ac3fe83d9e33534fffbcc301`.

Legacy FAST5 requires the bundled native JHDF5 library. Its Linux natives are
x86/x86_64, not arm64. FAST5 is not validated for this release; use exported
FASTQ on all three backends. The new launcher also requires a value after
`--fast5`; old `--nano` examples no longer apply. No FAST5 equivalence or
modern multi-read FAST5 support is claimed.

<details>
<summary>Container contents and image sizes</summary>

- `fastqc`: official Python 3 launcher and compiled Java classes.
- OpenJDK 17 with desktop support, Python 3 standard library, fontconfig/DejaVu fonts.
- `fastqc-gui`, Xvfb, Openbox, x11vnc and noVNC/websockify for the official GUI.
- Upstream htsjdk, Commons IO/Compress and JHDF5 jars.
- Upstream Configuration, Templates, Help and license notices.
- gzip, bzip2 and unzip for files and report inspection.
- `/usr/local/libexec/fastqc/smoke.py`: independent offline QA fixture modes,
  not a runtime wrapper or scientific preprocessing layer.

Size profile: amd64 779,815,137 bytes; arm64 779,997,433 bytes (about 744 MiB).
OpenJDK desktop is about 185/186 MiB; FastQC is 15 MiB; noVNC static assets 1.2 MiB.
The build extracts the official Debian noVNC web payload and retains its license,
avoiding unrelated Node/OpenStack CLI dependencies. Compared with the initial
amd64 GUI image (924,828,530 bytes), this saves 145,013,393 bytes. Required Java,
font, X11/GTK and graphics libraries remain; apt caches are cleared in-layer.
The runtime tests were repeated after this size reduction.

</details>

<details>
<summary>Backend coverage and runtime checks (2026-10-03)</summary>

| Capability | Docker | Podman | Apptainer |
| --- | --- | --- | --- |
| CLI / HTML generation | PASS, native amd64/arm64 | PASS, native amd64/arm64 | PASS, native amd64, read-only SIF |
| Shared custom configuration | PASS, read-only actual bind | PASS, read-only actual bind | PASS, read-only actual bind |
| Desktop GUI lifecycle | PASS, native amd64/arm64 | PASS, native amd64/arm64 | PASS, native amd64, host loopback |
| Legacy FAST5 | not validated; use FASTQ | not validated; use FASTQ | not validated; use FASTQ |

The native targets are Linux amd64 and arm64. The Apptainer tests used an
amd64 SIF, which does not run natively on arm64. Emulation does not count
as native ARM evidence. No backend exception was requested or approved.

Manifest smoke independently checks version/help/interpreters, FASTQ, gzip,
bzip2, SAM, BAM, length filtering including zero reads, Phred+64, PNG/SVG HTML,
extraction/deletion, stdin, read-only copied configuration and input errors.
Each test starts fresh/offline. Smoke does not replace scientific validation.

- Nine exact direct-smoke axes, 38 probes each: 342/342 PASS. Docker and Podman
  normal/read-only root on both native platforms; same-OCI ordinary-user amd64 SIF.
- Five actual-wrapper axes: 97 CLI checks and 75 GUI/PTY checks PASS. These cover
  ordinary users, real read-only configuration binds, persistent output, quoted
  paths, earliest/ready Ctrl-C=130, TERM=143, conflicts and same-port restart.
- Both native Docker images passed 13 extra GUI failure/cleanup cases each,
  including forced termination of every critical component and stuck Xvfb.
- Real browser pointer menus, FASTQ loading (120 reads), statistics/quality plot
  and HTML/ZIP export passed on native amd64 and arm64 Docker. Podman/Apptainer
  web transport and lifecycle passed; their identical browser UI was not
  separately pointer-tested. Desktop 1440x900 within viewport 1280x720 has
  expected letterboxing, with menus clear of noVNC chrome.
- The noVNC Debian payload omits optional `package.json`: its caught 404 only
  hides the noVNC version label. No required UI asset failed during these tests.
- Static report structure, embedded SVG/PNG and anchors are checked separately.
  The maintainer confirmed local-file report viewing, plots and navigation on
  2026-10-03. Browser automation itself did not open `file://`; manual acceptance
  is recorded separately, and is not a claim of scientific validation.

The release checks also passed `taf check`, the documentation checks,
`hubctl --no-write` and a remote-checked publication dry run. The documentation
follow-up clarified Docker selection, pinned installation and local GUI commands
in the README, installed help and release notes. It reused the tested images:
container inputs, upstream code, manifest smoke tests and workflow did not change.

</details>

<details>
<summary>Build from a source checkout and test the desktop launcher</summary>

Builds must use `docker build -f docker/Dockerfile .` from the app root.
Build-time checks are limited to version/help/interpreter imports; full report
generation is deliberately runtime-only on both native architectures.

The build workflow was replaced in full with the byte-identical file from a
fresh `taf new` template, without app-specific edits. Source, checks and
validation limits belong here and in release notes, not in installed help.

For local development, run from the app checkout with the matching image
already available to the chosen backend (a matching cached SIF for Apptainer).
`taf build` builds the command wrapper, not the container image. Choose one
session command and stop it with Ctrl-C before starting another:

```sh
taf build
TAFFISH_CONTAINER_BACKEND=docker TAFFISH_DOCKER_RUN_ARGS='-p 127.0.0.1:15800:5800' target/taf-fastqc-v0.13.0-r1 fastqc-gui --host-port 15800 --outdir gui-output --log-dir gui-logs
TAFFISH_CONTAINER_BACKEND=podman TAFFISH_PODMAN_RUN_ARGS='-p 127.0.0.1:15800:5800' target/taf-fastqc-v0.13.0-r1 fastqc-gui --host-port 15800 --outdir gui-output --log-dir gui-logs
TAFFISH_CONTAINER_BACKEND=apptainer target/taf-fastqc-v0.13.0-r1 fastqc-gui --port 15800 --bind-address 127.0.0.1 --display :87 --outdir gui-output --log-dir gui-logs
```

Read the printed host URL and wait for ready. The same loopback, SSH and
persistent-output rules above apply. Always select the backend explicitly when
using its run-argument variable; setting `TAFFISH_DOCKER_RUN_ARGS` alone does
not select Docker.

Short CLI `taf run -b docker` report generation passed. For long GUI sessions,
the TAFFISH 0.11.0 development `taf run` probe did not show startup output before
interruption and left a container after Ctrl-C. Do not use that development
entry for the GUI; use the built wrapper above or the installed wrapper. Their
startup output, Ctrl-C=130, TERM=143 and cleanup are independently validated.

</details>

## Troubleshooting

- Missing output directory: create it first; do not mount shared input writable.
- Unknown old option: inspect `taf-fastqc-v0.13.0-r1 fastqc --help` and the migration notes.
- Paths with spaces: use the literal-quote form shown above.
- Memory failure: increase `--memory` within site/container limits; reduce threads
  or avoid `--nogroup` on long reads.
- Missing desktop display: launch `fastqc-gui`, not bare `fastqc` without input.
  HTML reports remain the simpler CLI viewing path.

### Migrating to FastQC 0.13.0

The upstream launcher changed from Perl to Python 3. Old `-o`, `--svg`,
`--kmers`, `--casava`, `--nofilter`, `--expgroup`, `--noextract`,
`--nano`, and `--minlength` are not accepted by the new launcher.
Use `--outdir`, default SVG / `--png`, and the current upstream help.
The new `--min_length` / `--max_length` filter reads; they are not aliases
for the former chart-grouping option.

### Interpreting the quality offset warning

The default quality offset is Phred+33. Explicit `--phred64` is required only
for known obsolete encoding. Upstream diagnostic text incorrectly spells this
as “Phred32” and reports one-off apparent quality in that warning; the actual
score offset is 33 (synthetic I produces score 40). The launcher and analysis
are retained unchanged, and tests assert output scores rather than warning prose.

## License and Citation

TAFFISH packaging: Apache-2.0. FastQC: GPL-3.0-or-later; bundled jars retain
their respective notices (including `LICENSE_JHDF5.txt`). Cite:
Andrews S. FastQC: a quality control tool for high throughput sequence data. 2010.
See the [official site](https://www.bioinformatics.babraham.ac.uk/projects/fastqc/).

### Citing TAFFISH

Han K et al. [TAFFISH: shell-native command-level reproducibility for bioinformatics](https://doi.org/10.1093/bioinformatics/btag825). *Bioinformatics*. 2026;42(12):btag825.
