# DADA2

Run your own DADA2 script to process amplicon reads and produce sequence variant tables.

> If you use TAFFISH in your research, please [cite the TAFFISH paper](https://doi.org/10.1093/bioinformatics/btag825).

**TAFFISH Tool** · `dada2` · `1.42.0-r1` · [Upstream](https://benjjneb.github.io/dada2/) · [TAFFISH Hub](https://taffish.github.io/en/apps/dada2/1.42.0-r1/)

**[Installation](#installation) · [Quick Start](#quick-start) · [Usage](#usage) · [Inputs and Outputs](#inputs-and-outputs) · [Technical Details](#technical-details) · [Citation](#license-and-citation)**

## Installation

New to TAFFISH? [Install TAFFISH](https://github.com/taffish/taffish-docs/blob/main/en/quick-start.en.md#install-taffish) and prepare a supported container backend first.

Container platforms: `linux/amd64`, `linux/arm64`.

```sh
taf update
taf install dada2 1.42.0-r1
```

## Quick Start

Place the single-end example script in `pipeline.R` beside `sample.fastq.gz` in a new writable directory. The example settings are illustrative, not recommendations.

```sh
taf-dada2-v1.42.0-r1 Rscript pipeline.R
```

Check the files your script writes. The single-end example produces `filtered.fastq.gz` and the variant table `asv.tsv`.

## Usage

Use `Rscript` before the script name or `dada2-runtime-info` to inspect the installed runtime.

### Usage and command mode

Run a script in the current working directory:

```sh
taf-dada2 Rscript pipeline.R
taf-dada2 dada2-runtime-info
taf-dada2 -- --help
taf-dada2 -- --version
```

The default executable is Rscript. Non-option-leading arguments select an
executable inside the image: use `Rscript pipeline.R`, not just `pipeline.R`.
The wrapper uses shell command mode; preserve literal shell quotes for paths
with spaces:

```sh
taf-dada2 Rscript '"analysis with spaces.R"' '"output with spaces"'
```

Keep R expressions in a script rather than relying on nested `Rscript -e`
quoting. Command mode is not an opaque argument-vector interface: text containing
a semicolon can select shell-payload mode, whose additional shell expansion also
affects dollar signs inside quoted arguments. For arbitrary data or filenames
containing shell syntax, read them from a project file in your R script instead
of composing a command string. `--compile` lets you inspect the generated shell.
`taf-dada2 R` requires an interactive terminal/backend; noninteractive
batch use should use Rscript. `--help` and `--version` belong to the wrapper;
`-- --help` and `-- --version` reach Rscript; `--compile` prints the generated
wrapper shell.

Inputs are demultiplexed FASTQ, optional paired reads, appropriately formatted
taxonomy/species FASTA and your R script. Outputs are the filtered reads, R
objects, ASV tables, classifications and plots explicitly written by that
script. Files outside the current project directory need an explicit mount.

An illustrative single-end script (parameters are examples, not recommendations):

```r
library(dada2)
filterAndTrim("sample.fastq.gz", "filtered.fastq.gz",
              maxN = 0, maxEE = 2, truncQ = 2)
err <- learnErrors("filtered.fastq.gz", multithread = FALSE)
d <- dada(derepFastq("filtered.fastq.gz"), err = err, multithread = FALSE)
asv <- removeBimeraDenovo(makeSequenceTable(list(sample1 = d)),
                          method = "consensus", multithread = FALSE)
write.table(asv, "asv.tsv", sep = "\t", quote = FALSE)
```

Use explicit thread counts and memory budgets appropriate to your inputs.
Packaged tiny example reads test software operation, not production accuracy.

### TAFFISH help

```sh
taf-dada2-v1.42.0-r1 --help
```

See [this release on TAFFISH Hub](https://taffish.github.io/en/apps/dada2/1.42.0-r1/) for the original help and, where available, structured guides, parameters and command previews.

## Inputs and Outputs

The R script reads demultiplexed FASTQ files and determines which filtered reads, ASV tables, R objects and plots are saved. Files outside the project directory need an explicit mount.

## Technical Details

Release: [v1.42.0-r1](https://github.com/taffish/dada2/tree/v1.42.0-r1) · [Package manifest](https://github.com/taffish/dada2/blob/e76a5a992dbe4083e1da928bf4fe1c7109524d56/taffish.toml) · Image: `ghcr.io/taffish/dada2:1.42.0-r1`

<details>
<summary>Package overview</summary>

`dada2` packages the unmodified official DADA2 R package for TAFFISH.

- Command: `taf-dada2`; kind: `tool`; version: `1.42.0-r1`
- Image: `ghcr.io/taffish/dada2:1.42.0-r1`
- R 4.6.2 / Bioconductor 3.24; native Linux amd64 and arm64
- Packaging: Apache-2.0; upstream LGPL metadata inconsistency is noted below
- [Official tutorial](https://benjjneb.github.io/dada2/tutorial.html)

</details>

<details>
<summary>What this app packages</summary>

DADA2 1.42.0 is installed from the official Bioconductor 3.24 release archive,
SHA256 `a686934eda0b7552401817c986d32ac04281125e9c687b0ce638989f2e0c8049`.
The multi-platform official Bioconductor base is digest-pinned in the Dockerfile.
Required R dependencies include Biostrings, ShortRead, Rcpp, RcppParallel and
ggplot2. `dada2-runtime-info` prints installed runtime versions.
Source identity, documentation and licenses are under `/opt/dada2/share`;
R and system package inventories are under `/opt/dada2`.

The base and main source are fixed, but dependency repositories can change or
retire files. Package inventories are receipts, not a complete dependency lock
or a promise of indefinitely identical rebuilds. A missing or changed input
must be audited, not silently substituted or accepted by disabling checks.

</details>

<details>
<summary>Scope</summary>

Use ordinary R scripts for filtering, error learning, dereplication, ASV
inference, paired-end merging, chimera removal, taxonomy/species assignment
and upstream QC plots. This is not a new pipeline CLI and does not choose
scientific thresholds, trimming policies or taxonomy databases for you.

No production database, QIIME2, phyloseq pipeline, HTML report framework,
Jupyter, RStudio server or unrelated graphical service is provided.
DADA2's native plotting functions produce R/ggplot objects; save PNG/PDF in
your script and open them outside the container. No port or browser service
is required. The base image's RStudio service is not started.

</details>

<details>
<summary>Taxonomy resources</summary>

DADA2 requires user-selected FASTA for classification, not for denoising.
There is no automatic default database or analysis-time download.
`dada2-resources` is a packaging helper, separate from the upstream algorithm.
It installs unchanged, fixed source files, records their source/license and
checks every installed member before adding or exposing any member.

The fixed catalog follows the [upstream maintained reference links](https://benjjneb.github.io/dada2/training.html):

| Member ID | Version | Compressed bytes | Reader |
| --- | --- | ---: | --- |
| silva-138.2-genus | 138.2 | 139996892 | assignTaxonomy |
| silva-138.2-taxonomy-species | 138.2 | 141016498 | assignTaxonomy |
| silva-138.2-species | 138.2 | 69899323 | assignSpecies |
| rdp-19-genus | 19 | 6272191 | assignTaxonomy |
| rdp-19-taxonomy-species | 19 | 6490464 | assignTaxonomy |
| gg2-2024.09-genus | 2024.09 | 67750660 | assignTaxonomy |
| gg2-2024.09-taxonomy-species | 2024.09 | 69059212 | assignTaxonomy |

Each selected member is below 1 GiB compressed, but these reusable resources
are still persistent/shareable and must be explicitly selected. Nothing
downloads the whole family. Repeat `--resource ID` to select several members.
The complete offline catalog includes exact filenames, HTTPS URLs, byte
counts, official MD5, CC-BY-4.0 deposit license, attribution and purpose:

```sh
taf-dada2 dada2-resources --list
taf-dada2 dada2-resources --help
```

Zenodo record IDs are SILVA 14169026, RDP 14168771 and GreenGenes2 14169078.
Cite both the formatted deposit and the original database. Official MD5 is a
transport-integrity check, not an adversarial authenticity guarantee; the helper
also records SHA256 for every installed file. Keep verified source archives.
The reader loads/decompresses the FASTA in memory; install size does not bound
analysis RAM. The helper reserves source cache + installed copy + 64 MiB free
space per member and serializes installation within one root.

SILVA maintained 16S files target Bacteria/Archaea, not fungi/eukaryotes.
GTDB, UNITE and contributed reference sets are not automatically selected.
A species-rank taxonomy training set is not interchangeable with an
`assignSpecies` reference. Choose the appropriate upstream format.

#### Personal preparation

Set the backend as appropriate. Disable discovery during preparation, since
a new or recovering resource root is not yet valid. The helper requires a
persistent writable parent; it never installs into the image.

```sh
dada_parent="$HOME/.local/share/taffish/databases/dada2"
mkdir -p "$dada_parent"
TAFFISH_DADA2_DB_AUTO_MOUNT=0 taf-dada2 dada2-resources \
  --db-root /resource-setup/1.42 --resource rdp-19-genus --dry-run

# Docker:
TAFFISH_CONTAINER_BACKEND=docker TAFFISH_DADA2_DB_AUTO_MOUNT=0 \
  TAFFISH_DOCKER_RUN_ARGS="--user $(id -u):$(id -g) --volume=\"$dada_parent:/resource-setup\"" \
  taf-dada2 dada2-resources --db-root /resource-setup/1.42 \
    --resource rdp-19-genus --allow-network

# Podman:
TAFFISH_CONTAINER_BACKEND=podman TAFFISH_DADA2_DB_AUTO_MOUNT=0 \
  TAFFISH_PODMAN_RUN_ARGS="--userns keep-id --user $(id -u):$(id -g) --volume=\"$dada_parent:/resource-setup\"" \
  taf-dada2 dada2-resources --db-root /resource-setup/1.42 \
    --resource rdp-19-genus --allow-network

# Apptainer:
TAFFISH_CONTAINER_BACKEND=apptainer TAFFISH_DADA2_DB_AUTO_MOUNT=0 \
  TAFFISH_APPTAINER_RUN_ARGS="--bind=\"$dada_parent:/resource-setup\"" \
  taf-dada2 dada2-resources --db-root /resource-setup/1.42 \
    --resource rdp-19-genus --allow-network
```

`--dry-run` has no writes or network and prints identities, licenses and space
policy. Missing files fail by default; `--allow-network` explicitly enables
HTTPS setup. For offline setup, put the original named file under project
directory `archives/` and replace `--allow-network` with
`--archive-dir archives`. Both paths use the same full checks.

#### Administrator-once shared preparation

An administrator can create a dedicated parent writable by a nominated
resource maintainer, without giving ordinary users write access:

```sh
# Run once by a site administrator; use your actual account/group:
sudo install -d -m 0755 -o resourceadmin -g resourceadmin \
  /usr/local/share/taffish/databases/dada2
```

Then, as that resource maintainer (no container root required), set
`dada_parent=/usr/local/share/taffish/databases/dada2` and run the exact
Docker, Podman or Apptainer preparation command above. The alternative
site parent is `/opt/taffish/databases/dada2`. The helper creates public
resource directories 0755/files 0644 and a separate caller-owned 0700
download cache; it does not chmod existing parents. All ancestors must
permit ordinary-user traversal. Do not run recursive chmod/chown on a
shared library. Only administrators/maintainers install; consumers read.

#### Discovery and offline use

Discovery order is explicit `TAFFISH_DADA2_DB_PATH`, then:

1. `$HOME/.local/share/taffish/databases/dada2/1.42`
2. `/usr/local/share/taffish/databases/dada2/1.42`
3. `/opt/taffish/databases/dada2/1.42`

The first existing root must fully validate; a bad personal root does not
silently fall through to a good site root. A missing explicit root fails.
No discovered root is fine for analyses that use no shared taxonomy.
A valid root symlink is resolved physically; dangling roots and symlinks
inside the resource library fail. Host Python 3 is required for automatic
validation. Override or disable discovery explicitly:

```sh
TAFFISH_DADA2_DB_PATH=/shared/dada2/1.42 taf-dada2 Rscript pipeline.R
TAFFISH_DADA2_DB_AUTO_MOUNT=0 taf-dada2 Rscript local_reference_pipeline.R
taf-dada2 dada2-resources --db-root /dada2-resources --verify
```

Docker/Podman/Apptainer all expose the verified root read-only at
`/dada2-resources`. Your script must still select the member:

```r
tax <- assignTaxonomy(asv,
  "/dada2-resources/rdp-19-genus/rdp_19_toGenus_trainset.fa.gz",
  multithread = FALSE)
```

For manual mounts (including hosts without Python 3), set
`TAFFISH_DADA2_DB_AUTO_MOUNT=0` and use:
Docker `TAFFISH_DOCKER_RUN_ARGS='--volume=/shared/dada2/1.42:/dada2-resources:ro'`;
Podman `TAFFISH_PODMAN_RUN_ARGS='--volume=/shared/dada2/1.42:/dada2-resources:ro'`;
Apptainer `TAFFISH_APPTAINER_RUN_ARGS='--bind=/shared/dada2/1.42:/dada2-resources:ro'`.
With the chosen backend/variables exported, run the `--verify` command above
before `taf-dada2 Rscript pipeline.R`. This does not bypass identity checks.
Host paths containing colon/comma cannot use automatic mount syntax; move
to a compatible mount path. Spaces are supported; retain shell quotes as
shown for command arguments and mount values.

#### Custom references and recovery

`--recipe reference.json` accepts one JSON object with exactly:
`id, version, filename, url, checksum, size, license, attribution, purpose`.
Use a unique safe ID, a plain `.fa/.fasta[.gz]` filename, immutable HTTPS
source without query/credentials, exact positive byte size, `sha256:<64 hex>`
(preferred) or `md5:<32 hex>`, and reader `assignTaxonomy` or `assignSpecies`.
Fill in the resource's actual license and attribution. A built-in catalog ID
cannot be redefined. Offline-only recipes still record the canonical source
URL; `--archive-dir` never contacts it. A successful identity check does not
certify biological suitability or the correctness of custom FASTA formatting.

A library may contain only a selected subset, but every existing member must
validate (FORMAT, recipe, license, complete SHA256 inventory and READY).
Old or corrupt members are never overwritten, even with `--force`. Choose a
new root/ID or inspect and recover the old member first. No command deletes
old libraries or old staging directories automatically.

On SIGINT/SIGTERM/SIGHUP the helper stops its downloader, removes only its
own staging/lock claim and preserves reusable partial downloads. Retry the
same command for resume and idempotent reuse. `--force` resets only invalid
download cache/partial files, never installed members. SIGKILL/host crashes
cannot run cleanup: after confirming no installer is active, inspect the
private `.1.42.dada2-cache/install.active` claim and move a stale claim aside;
never blindly remove it. Do not modify a root while readers/installers use it.
Preserved diagnostics and nonzero exit status signal failed cleanup/races.

</details>

<details>
<summary>Testing and boundaries</summary>

Build-time checks cover identity, imports and helper help only. Runtime
checks cover single/paired reads, error learning, species/taxonomy, static
plots and resource integrity/transaction safety. Numerical/rendering
assertions are not Dockerfile gates, including on arm64.
Final native backend/wrapper acceptance is recorded by the maintainer; a
successful tiny fixture is not scientific validation of a production workflow.

Resource validation includes a complete `rdp-19-genus` archive, offline
classification, recovery and read-only reuse, not just a simulated download.
Explicit HTTPS setup was exercised on the local ARM64 backends. The amd64
test host received HTTP 403 from Zenodo and used the identical verified
official archive via `--archive-dir`; online availability on that host is
not claimed. The other six catalog members were checked against upstream
metadata, but were not all downloaded or evaluated biologically. Shared
permissions were exercised with ordinary users and a separate consumer UID;
installation into an actual production site directory was not performed.

The tested uncompressed image sizes are 5,345,902,685 bytes (arm64) and
5,436,960,167 bytes (amd64). Most space is inherited system and R libraries
from the official Bioconductor base, not bundled production references or
a new GUI. Build/package inventories and per-layer size receipts are retained
by the maintainer. Published registry download sizes may differ.

</details>

## License and Citation

TAFFISH packaging: `Apache-2.0`.

Upstream license information: LGPL (DESCRIPTION: LGPL-2; LICENSE: LGPL-3.0).

The packaging/helper code is Apache-2.0. Upstream's DESCRIPTION says LGPL-2,
while its included LICENSE and website identify GNU LGPL version 3. Both
original documents are preserved without alteration; this app does not
resolve that upstream inconsistency or relicense DADA2. Consult the preserved
LICENSE and upstream for redistribution terms. The exact corresponding
source archive is linked above. Installed third-party R/system packages
retain their own licenses.

Callahan BJ et al. (2016), DADA2: High-resolution sample inference from
Illumina amplicon data. Nature Methods 13:581–583.
[doi:10.1038/nmeth.3869](https://doi.org/10.1038/nmeth.3869).

[Bioconductor release](https://bioconductor.org/packages/3.24/bioc/html/dada2.html) ·
[Source and issues](https://github.com/benjjneb/dada2) ·
[Taxonomy reference guide](https://benjjneb.github.io/dada2/training.html)

### Citing TAFFISH

Han K et al. [TAFFISH: shell-native command-level reproducibility for bioinformatics](https://doi.org/10.1093/bioinformatics/btag825). *Bioinformatics*. 2026;42(12):btag825.
