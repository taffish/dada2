# dada2

TAFFISH tool app for [DADA2](https://benjjneb.github.io/dada2/), the
Bioconductor package for high-resolution amplicon sequence variant inference.

## Package Identity

- App name: `dada2`
- Command: `taf-dada2`
- TAFFISH version: `1.40.0-r1`
- App kind: `tool`
- Container image: `ghcr.io/taffish/dada2:1.40.0-r1`
- Runtime source: `bioconductor/bioconductor_docker:RELEASE_3_23`
- Upstream package source: Bioconductor `dada2_1.40.0.tar.gz`
- R version: `4.6.0`
- Bioconductor version: `3.23`
- Upstream DADA2 version: `1.40.0`
- Upstream license: `LGPL-2`
- TAFFISH wrapper license: `Apache-2.0`

## What This App Packages

This app packages a reproducible R/Bioconductor runtime with the DADA2 R
package installed from the official Bioconductor release source tarball:

- `R` and `Rscript`
- `dada2` `1.40.0`
- core DADA2 dependencies, including `Biostrings`, `ShortRead`, `Rcpp`,
  `RcppParallel`, `IRanges`, `XVector`, `BiocGenerics`, `ggplot2`, and
  `reshape2`
- `dada2-runtime-info`, a small helper that prints installed runtime versions
- package documentation, DESCRIPTION, NEWS, CITATION, and license material under
  `/opt/dada2/share`
- a small offline smoke script at `/opt/dada2/share/testdata/dada2-smoke.R`

The DADA2 source tarball is downloaded from Bioconductor and verified during
image build with SHA256:

```text
1d23d4f22b52ded3e33f273be6246045ffed1d8ed3f1d706c488eb884a0a30ae
```

## Scope

DADA2 is an R package rather than a native command-line program. This app
therefore exposes the R package faithfully through `Rscript` and `R`, instead of
inventing a partial command-line replacement.

Supported through user R scripts:

- FASTQ filtering and trimming with `filterAndTrim`, `fastqFilter`, and related
  functions
- dereplication with `derepFastq` and `derepFasta`
- error modeling with `learnErrors`
- ASV inference with `dada`
- paired-end merging with `mergePairs`
- sequence table construction with `makeSequenceTable`
- chimera removal with `removeBimeraDenovo`
- taxonomy and species assignment with `assignTaxonomy`, `addSpecies`, and
  `assignSpecies`
- DADA2 plotting and QC functions available in the package

Out of scope for this app:

- a new TAFFISH-specific DADA2 pipeline CLI
- bundled production taxonomy databases such as SILVA, RDP, GTDB, UNITE, or
  custom project references
- QIIME2, phyloseq, MultiQC, or report-generation wrappers
- project-specific denoising thresholds, pooling defaults, or taxonomy policies

## Usage

Run an existing DADA2 R script:

```bash
taf-dada2 Rscript your_dada2_pipeline.R
```

Check installed versions:

```bash
taf-dada2 dada2-runtime-info
```

Start an interactive R session when your backend supports it:

```bash
taf-dada2 R
```

Minimal single-end sketch:

```r
library(dada2)

fn <- "sample.fastq.gz"
filt <- "sample.filtered.fastq.gz"

filterAndTrim(fn, filt, maxN = 0, maxEE = 2, truncQ = 2)
err <- learnErrors(filt, multithread = FALSE)
derep <- derepFastq(filt)
dada_res <- dada(derep, err = err, multithread = FALSE)
seqtab <- makeSequenceTable(list(sample1 = dada_res))
seqtab_nochim <- removeBimeraDenovo(seqtab, method = "consensus")
write.table(seqtab_nochim, "asv_table.tsv", sep = "\t", quote = FALSE)
```

Taxonomy assignment requires a user-provided training set:

```r
tax <- assignTaxonomy(
  colnames(seqtab_nochim),
  "silva_nr99_v138_train_set.fa.gz",
  multithread = FALSE
)
write.table(tax, "taxonomy.tsv", sep = "\t", quote = FALSE)
```

## Command Mode

The app uses the standard thin TAFFISH wrapper:

```taf
<taf-app:container:ghcr.io/taffish/dada2:1.40.0-r1>
Rscript ::*ARGV*::
```

Because `<taf-app:...>` supports automatic command mode, a non-option-leading
argument is treated as a command inside the container. For clarity, use:

```bash
taf-dada2 Rscript your_dada2_pipeline.R
taf-dada2 dada2-runtime-info
```

Put project R code in a script file instead of relying on complex shell quoting
for inline `Rscript -e` expressions. Use `taf-dada2 dada2-runtime-info` for a
quick machine-readable runtime version check.

Do not rely on `taf-dada2 pipeline.R`; `pipeline.R` is not an executable command
inside the container. Use `taf-dada2 Rscript pipeline.R`.

## Inputs And Outputs

Common inputs:

- demultiplexed FASTQ files, usually `.fastq` or `.fastq.gz`
- paired-end FASTQ files for `filterAndTrim` and `mergePairs`
- taxonomy training FASTA files for `assignTaxonomy`
- species reference FASTA files for `assignSpecies`
- R scripts containing project-specific DADA2 workflow decisions

Common outputs:

- filtered FASTQ files
- dereplication and DADA inference objects if saved by the user script
- sample-by-ASV sequence tables
- non-chimeric ASV tables
- taxonomy and species assignment tables
- QC plots and summaries produced by user R scripts

## Databases And References

DADA2 itself includes small example data and small example taxonomy references
for documentation and tests. This app does not bundle production taxonomy
databases. Production workflows should mount or otherwise provide the relevant
reference files, such as SILVA, RDP, GTDB, UNITE, or a project-specific training
set, and pass those paths to `assignTaxonomy` or `assignSpecies` in the R script.

No network access is required at runtime for ordinary DADA2 workflows once the
user has supplied the input FASTQ files and reference databases.

## Platform And Resources

The app is built for native `linux/amd64` and `linux/arm64` using the
Bioconductor 3.23 Docker runtime. DADA2 can be CPU- and memory-intensive on
large amplicon datasets. Resource usage depends on read count, pooling mode,
error-learning settings, paired-end merging, and taxonomy reference size.

Set `multithread = FALSE` in small or highly constrained runs. Use explicit
thread settings in production scripts to keep resource use predictable.

## Testing

The smoke coverage checks:

- R and Bioconductor runtime versions
- DADA2 package version `1.40.0`
- required R package dependencies
- availability of key DADA2 functions
- a tiny offline package-data workflow covering `filterAndTrim`, `derepFastq`,
  `dada`, `makeSequenceTable`, `removeBimeraDenovo`, and `assignTaxonomy`

The smoke test uses only data bundled inside the DADA2 package. It does not
replace scientific validation of a full amplicon workflow, read trimming
policy, chimera strategy, taxonomy database choice, or downstream microbiome
analysis.

## License And Citation

The TAFFISH packaging code and documentation are distributed under
`Apache-2.0`.

Upstream DADA2 is distributed under `LGPL-2` according to the Bioconductor
package metadata. Its license and citation files are preserved under
`/opt/dada2/share`.

Please cite:

Callahan BJ, McMurdie PJ, Rosen MJ, Han AW, Johnson AJA, Holmes SP. DADA2:
High-resolution sample inference from Illumina amplicon data. Nature Methods.
2016;13:581-583. DOI: `10.1038/nmeth.3869`.

## Upstream Resources

- DADA2 website: <https://benjjneb.github.io/dada2/>
- DADA2 tutorial: <https://benjjneb.github.io/dada2/tutorial.html>
- Bioconductor package page: <https://bioconductor.org/packages/dada2/>
- Bioconductor release page: <https://bioconductor.org/packages/release/bioc/html/dada2.html>
- GitHub repository and issue tracker: <https://github.com/benjjneb/dada2>
