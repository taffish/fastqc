# fastqc

`fastqc` packages FastQC for TAFFISH.

> If you use TAFFISH in your research, please [cite the TAFFISH paper](https://doi.org/10.1093/bioinformatics/btag825).

- Package/command: `fastqc` / `taf-fastqc`
- Candidate identity: `0.13.0-r1`; upstream `FastQC v0.13.0`
- Packaging license: Apache-2.0; upstream: GPL-3.0-or-later
- Upstream: [FastQC](https://github.com/s-andrews/FastQC)

## What This App Packages

The official compiled FastQC 0.13.0 distribution, without changes to the
analysis algorithms or upstream Python launcher. The default entry is the thin
`fastqc ::*ARGV*::` tool wrapper. Java handles analysis and report rendering;
Python 3 handles the new upstream command-line interface.

## Scope

CLI analysis of FASTQ (plain, gzip and concatenated gzip/bzip2), SAM and BAM,
read-length filtering, custom configuration, and self-contained HTML/ZIP
reports. Static HTML is a result viewer, not a server.

The official package also has a Swing desktop GUI, available through the
independent `fastqc-gui` helper. CLI remains the default. The helper only manages
display/session/readiness/ports/logs/signals; it launches the unchanged official
`fastqc` GUI and does not implement a replacement application. CLI and desktop
runtime validation is complete. The maintainer confirmed local HTML viewing,
plots and navigation on 2026-10-03; this is separate from scientific validation.

Legacy FAST5 requires the bundled native JHDF5 library. Its Linux natives are
x86/x86_64, not arm64. FAST5 is not validated for this candidate; use exported
FASTQ on all three backends. The new launcher also requires a value after
`--fast5`; old `--nano` examples no longer apply. No FAST5 equivalence or
modern multi-read FAST5 support is claimed.

## Container Contents

- `fastqc`: official Python 3 launcher and compiled Java classes.
- OpenJDK 17 with desktop support, Python 3 standard library, fontconfig/DejaVu fonts.
- `fastqc-gui`, Xvfb, Openbox, x11vnc and noVNC/websockify for the official GUI.
- Upstream htsjdk, Commons IO/Compress and JHDF5 jars.
- Upstream Configuration, Templates, Help and license notices.
- gzip, bzip2 and unzip for files and report inspection.
- `/usr/local/libexec/fastqc/smoke.py`: independent offline QA fixture modes,
  not a runtime wrapper or scientific preprocessing layer.

## Usage

After this release is published and indexed, install the pinned version:

```sh
taf update
taf install fastqc 0.13.0-r1
taf-fastqc-v0.13.0-r1 --version
```

The examples below use the `taf-fastqc` alias. Check `taf-fastqc --version`, or
use `taf-fastqc-v0.13.0-r1` to select this exact installed version explicitly.
For an unpublished local candidate, use the development wrapper described below.

```sh
mkdir -p qc
taf-fastqc fastqc --outdir qc reads.fastq.gz
taf-fastqc fastqc --threads 8 --outdir qc sample1.fq.gz sample2.fq.gz
taf-fastqc -- --help
taf-fastqc -- --version
```

`--outdir` must exist. Without it, outputs are beside each input; use an explicit
writable output directory for shared read-only input. Total threads default to
4; one file can use up to 4, and more files can run concurrently in groups of 4.
`--memory` is the base heap per concurrent file, not the total container limit.

```sh
taf-fastqc fastqc --format bam --outdir qc aligned.bam
taf-fastqc fastqc --png --extract --outdir qc reads.fq
taf-fastqc fastqc --min_length 50 --max_length 300 --outdir qc reads.fq
cat reads.fq | taf-fastqc fastqc --format fastq --outdir qc stdin:reads.fq
```

## Command Mode

For an input-leading invocation, write `taf-fastqc fastqc reads.fq`, not
`taf-fastqc reads.fq`: automatic command mode otherwise interprets the filename
as an executable. Wrapper `--help`/ `--version` and upstream
`-- --help`/ `-- --version` are separate interfaces.

Current TAFFISH preserves literal quotes when rebuilding the command. For a
path containing spaces, use this form (wrapper validation is recorded below):

```sh
mkdir -p 'qc output'
taf-fastqc fastqc --outdir "'qc output'" "'reads input.fq'"
```

## Backend Usage and Capability Matrix

CLI/report generation uses the same FastQC arguments. Choose the backend:

```sh
TAFFISH_CONTAINER_BACKEND=docker taf-fastqc fastqc --outdir qc reads.fq
TAFFISH_CONTAINER_BACKEND=podman taf-fastqc fastqc --outdir qc reads.fq
TAFFISH_CONTAINER_BACKEND=apptainer taf-fastqc fastqc --outdir qc reads.fq
```

| Capability | Docker | Podman | Apptainer |
| --- | --- | --- | --- |
| CLI / HTML generation | PASS, native amd64/arm64 | PASS, native amd64/arm64 | PASS, native amd64, read-only SIF |
| Shared custom configuration | PASS, read-only actual bind | PASS, read-only actual bind | PASS, read-only actual bind |
| Desktop GUI lifecycle | PASS, native amd64/arm64 | PASS, native amd64/arm64 | PASS, native amd64, host loopback |
| Legacy FAST5 | not validated; use FASTQ | not validated; use FASTQ | not validated; use FASTQ |

The declared native platforms remain Linux amd64 and arm64. ARM Linux
Apptainer is not separately validated; an amd64 SIF does not run natively on
arm64. No emulation result is reported as native ARM evidence.

## Desktop GUI and Remote Sessions

From a directory containing the input reads, start the backend-specific session:

```sh
TAFFISH_CONTAINER_BACKEND=docker TAFFISH_DOCKER_RUN_ARGS='-p 127.0.0.1:15800:5800' taf-fastqc fastqc-gui --host-port 15800 --outdir gui-output --log-dir gui-logs
TAFFISH_CONTAINER_BACKEND=podman TAFFISH_PODMAN_RUN_ARGS='-p 127.0.0.1:15800:5800' taf-fastqc fastqc-gui --host-port 15800 --outdir gui-output --log-dir gui-logs
TAFFISH_CONTAINER_BACKEND=apptainer taf-fastqc fastqc-gui --port 15800 --bind-address 127.0.0.1 --display :87 --outdir gui-output --log-dir gui-logs
```

Read the early starting/host URL/SSH/log instructions, wait for the separate
ready marker, then open the printed URL. Use File > Open to load reads;
File > Save Report saves HTML/ZIP. Save into the mounted project/output tree,
not the private temporary home. Existing report files can be overwritten.
For a remote machine, forward the host port with
`ssh -L 15800:127.0.0.1:15800 USER@HOST` and open the local printed URL.

There is no authentication. Docker/Podman examples publish on host loopback
only; the helper listens inside the isolated container. Apptainer shares the
host network, so bind its listener to 127.0.0.1. Do not publish an unauthenticated
session on a public interface. Internal VNC always binds loopback. Choose unused
HTTP/VNC ports and a display when another session exists; occupied endpoints
are refused and never removed. `--host-port` changes the printed URL only,
not port publication or the listening port.

Ctrl-C exits 130, TERM exits 143; the session supervises Xvfb, the window manager,
VNC, the bridge and the actual Java application. Component failure is nonzero,
prints log tails and cleans only owned process groups/display endpoints.
The private session root is 0700. `--log-dir` retains it under an explicit
mounted parent after shutdown; without it logs are temporary and disappear
with a removed container. No shared HOME/cache/config changes are needed.
Desktop defaults to 1440x900, supports 1200x768 through 3840x2160, and the browser
can scale it. The window has space for decorations and the noVNC control tab.

For local development, run from the app checkout with the candidate image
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

## Inputs

| Input | Meaning |
| --- | --- |
| FASTQ, SAM, BAM | Project-specific reads/alignments; not a downloadable fixed database |
| adapters / contaminants | Optional user-curated name-tab-sequence text |
| limits | Optional module thresholds/visibility; use bundled format |
| stdin:name.fq | Explicitly named FASTQ stdin stream; use `--format fastq` |

No normal analysis path downloads a database or model.

## Output Notes

Each input produces `*_fastqc.html` and `*_fastqc.zip`. ZIP includes
`fastqc_data.txt`, `summary.txt`, report images and HTML. The standalone HTML
embeds its images and styles; the ordinary upstream credit link is not a
runtime dependency. Open it directly in a local browser after the job finishes.

SVG is now the default for HTML plots; `--png` selects embedded PNG. The ZIP
may contain both types even with `--png`: check the HTML, not filename presence,
when deciding which format was selected. `--extract` expands the ZIP;
`--delete` removes the ZIP only with extraction. Existing output can be
overwritten. Separate output roots also avoid basename collisions.

QC WARN/FAIL modules describe biological/library properties and do not by
themselves imply process failure. Tiny synthetic fixtures are not meaningful
biological QC datasets. Mean Length follows upstream integer rounding and the
median is the upstream convention, not a TAFFISH reimplementation.

## Resources, Databases, and Platform

Resource classification: small immutable built-in adapter/contaminant/limit
files, plus project/site-specific optional configuration. These are not a
large downloadable database or model collection. The image already distributes the
fixed upstream seeds, so automatic discovery, network installer, catalog
selection, download resume and system-wide model-install helpers are N/A.
The upstream files and GPL/JHDF5 notices remain in `/opt/FastQC`.

Administrators may prepare a versioned, readable directory such as
`/srv/fastqc-config/project-v1` once; ordinary users can reuse it read-only.
Use directory traversal/read permissions suitable for the site's users, never
make a shared configuration tree writable merely to run FastQC. Record hashes
and provenance of custom configurations with the scientific project. TAFFISH
does not choose scientific adapters or modify these files automatically.

Manual site bind (change the source directory to the chosen versioned root):

```sh
TAFFISH_CONTAINER_BACKEND=docker TAFFISH_DOCKER_RUN_ARGS='-v /srv/fastqc-config:/config:ro' taf-fastqc fastqc --adapters /config/adapters.txt --outdir qc reads.fq
TAFFISH_CONTAINER_BACKEND=podman TAFFISH_PODMAN_RUN_ARGS='-v /srv/fastqc-config:/config:ro' taf-fastqc fastqc --adapters /config/adapters.txt --outdir qc reads.fq
TAFFISH_CONTAINER_BACKEND=apptainer TAFFISH_APPTAINER_RUN_ARGS='--bind /srv/fastqc-config:/config:ro' taf-fastqc fastqc --adapters /config/adapters.txt --outdir qc reads.fq
```

`--adapters`, `--contaminants`, and `--limits` are resource-type-specific
overrides. Omit them to use bundled defaults; no discovery needs disabling.
Use the same flags with readable personal files in the current project.
User-owned inputs keep their own redistribution/privacy constraints; do not
bundle clinical or restricted data in the image.

Write map: immutable `/opt/FastQC` and `/usr`; explicit output directory;
Java font/render temporary data in `/tmp` or `--dir`; disposable Python fixture
scratch only in unique temporary directories. Persistent output uses the real
wrapper's current-directory mount or an explicit site bind.

## Boundaries and 0.13.0 Migration

The upstream launcher changed from Perl to Python 3. Old `-o`, `--svg`,
`--kmers`, `--casava`, `--nofilter`, `--expgroup`, `--noextract`,
`--nano`, and `--minlength` are not accepted by the new launcher.
Use `--outdir`, default SVG / `--png`, and the current upstream help.
The new `--min_length` / `--max_length` filter reads; they are not aliases
for the former chart-grouping option.

The default quality offset is Phred+33. Explicit `--phred64` is required only
for known obsolete encoding. Upstream diagnostic text incorrectly spells this
as “Phred32” and reports one-off apparent quality in that warning; the actual
score offset is 33 (synthetic I produces score 40). The launcher and analysis
are retained unchanged, and tests assert output scores rather than warning prose.

## Troubleshooting

- Missing output directory: create it first; do not mount shared input writable.
- Unknown old option: inspect `taf-fastqc -- --help` and the migration notes.
- Paths with spaces: use the literal-quote form shown above.
- Memory failure: increase `--memory` within site/container limits; reduce threads
  or avoid `--nogroup` on long reads.
- Missing desktop display: launch `fastqc-gui`, not bare `fastqc` without input.
  HTML reports remain the simpler CLI viewing path.

## Testing

Builds must use `docker build -f docker/Dockerfile .` from the app root.
Build-time checks are limited to version/help/interpreter imports; full report
generation is deliberately runtime-only on both native architectures.

Manifest smoke independently checks version/help/interpreters, FASTQ, gzip,
bzip2, SAM, BAM, length filtering including zero reads, Phred+64, PNG/SVG HTML,
extraction/deletion, stdin, read-only copied configuration and input errors.
Each test starts fresh/offline. Smoke does not replace scientific validation.

Current candidate runtime evidence (2026-10-03):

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
  The maintainer confirmed local-file report viewing and navigation on
  2026-10-03. Browser automation itself did not open `file://`; manual acceptance
  is recorded separately, and is not a claim of scientific validation.
- The documentation follow-up changes only README, installed help and release
  notes: explicit Docker selection, pinned installation and complete local GUI
  wrapper examples. Container build inputs, upstream code, manifest smoke and
  canonical Action are unchanged; the same validated candidate images are reused.

Size profile: amd64 779,815,137 bytes; arm64 779,997,433 bytes (about 744 MiB).
OpenJDK desktop is about 185/186 MiB; FastQC is 15 MiB; noVNC static assets 1.2 MiB.
The build extracts the official Debian noVNC web payload and retains its license,
avoiding unrelated Node/OpenStack CLI dependencies. Compared with the initial
amd64 GUI image (924,828,530 bytes), this saves 145,013,393 bytes. Required Java,
font, X11/GTK and graphics libraries remain; apt caches are cleared in-layer.
All current runtime tests were rerun after this slimming.

`taf check`, documentation checks, `hubctl --no-write` and remote-checked publish
dry-run pass. Dry-run is not publication. No current-release backend exception
has been requested or approved; arm64 Apptainer is not separately validated.

## License and Citation

TAFFISH packaging: Apache-2.0. FastQC: GPL-3.0-or-later; bundled jars retain
their respective notices (including `LICENSE_JHDF5.txt`). Cite:
Andrews S. FastQC: a quality control tool for high throughput sequence data. 2010.
See the [official site](https://www.bioinformatics.babraham.ac.uk/projects/fastqc/).

## Provenance

[Official 0.13.0 release](https://github.com/s-andrews/FastQC/releases/tag/v0.13.0);
tag commit `da2674c2687d1e3296b34a696421b33b93cc8123`.
Compiled ZIP SHA256:
`c9504d47752e79ecfe61691e09bf367fc3f15167ac3fe83d9e33534fffbcc301`.

The old standard workflow was replaced as one byte-identical file from a fresh
`taf new` template; no app-specific workflow edits. Source, checks and
validation limits belong here and in release notes, not in installed help.

## Citing TAFFISH

Han K et al. [TAFFISH: shell-native command-level reproducibility for bioinformatics](https://doi.org/10.1093/bioinformatics/btag825). *Bioinformatics*. 2026;42(12):btag825.
