dada2 1.40.0-r1

Purpose:
  DADA2 is an R/Bioconductor package for exact amplicon sequence variant
  inference from high-throughput amplicon FASTQ data. This TAFFISH app provides
  a pinned R 4.6.0 / Bioconductor 3.23 runtime with DADA2 1.40.0 installed.

Usage:
  taf-dada2 Rscript your_dada2_pipeline.R
  taf-dada2 dada2-runtime-info
  taf-dada2 R

Common R entry points:
  filterAndTrim       Filter and trim demultiplexed FASTQ files.
  learnErrors         Learn sample-specific or dataset-level error rates.
  dada                Infer exact sequence variants from dereplicated reads.
  mergePairs          Merge paired-end inferred sequences.
  makeSequenceTable   Build sample-by-ASV abundance tables.
  removeBimeraDenovo  Remove chimeric sequence variants.
  assignTaxonomy      Assign taxonomy with a user-provided training set.
  assignSpecies       Assign species by exact matching against a reference.

Packaged commands:
  R                   Interactive R session inside the DADA2 runtime.
  Rscript             Run R scripts inside the DADA2 runtime.
  dada2-runtime-info  Print R, Bioconductor, DADA2, and dependency versions.

Command-mode note:
  DADA2 is an R package, not an upstream command-line program. Use explicit
  command-mode calls such as:
    taf-dada2 Rscript pipeline.R
  For quick package and dependency version checks, use:
    taf-dada2 dada2-runtime-info
  Put project R code in a script file rather than relying on complex shell
  quoting for inline R expressions.

Inputs:
  FASTQ files          Usually demultiplexed amplicon reads, optionally gzipped.
  taxonomy references  User-provided RDP/SILVA/GTDB-style training FASTA files.
  R scripts            Project-specific DADA2 workflow scripts.

Key outputs:
  filtered FASTQ       Outputs from filterAndTrim or fastqFilter.
  ASV table            Sample-by-sequence table from makeSequenceTable.
  nonchimera table     Output after removeBimeraDenovo.
  taxonomy table       Output from assignTaxonomy or assignSpecies.
  plots and summaries  R-generated QC plots and tables from user scripts.

Platform and resources:
  Built on bioconductor/bioconductor_docker:RELEASE_3_23 for linux/amd64 and
  linux/arm64. DADA2 can be CPU and memory intensive on large datasets; tune
  multithread and pooling options in your R script.

Boundaries:
  This app does not provide a new DADA2 CLI. It exposes the upstream R package.
  It does not bundle production taxonomy databases, QIIME2 wrappers, phyloseq
  workflows, report templates, or project-specific pipeline defaults.

Detailed documentation:
  https://benjjneb.github.io/dada2/
  https://benjjneb.github.io/dada2/tutorial.html
  https://bioconductor.org/packages/dada2/

Wrapper options:
  taf-dada2 --help       Show this TAFFISH help.
  taf-dada2 --version    Show TAFFISH wrapper version.
  taf-dada2 --compile    Compile the TAFFISH wrapper.
  taf-dada2 Rscript      Run Rscript in the DADA2 runtime.

Notes:
  Smoke tests use only package-bundled tiny example data. Production taxonomy
  references and project datasets must be supplied by the user.
