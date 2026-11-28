dada2 1.42.0-r1

Purpose:
  Run DADA2 R scripts for amplicon denoising, paired-end merging and
  classification. You supply the reads, script and classification references.

Usage:
  taf-dada2 Rscript pipeline.R
  taf-dada2 Rscript '"analysis with spaces.R"' '"output with spaces"'
  taf-dada2 dada2-runtime-info
  taf-dada2 -- --help

Common tasks:
  Filter and infer ASVs: use filterAndTrim, learnErrors, dada and makeSequenceTable.
  Merge pairs / remove chimeras: mergePairs and removeBimeraDenovo.
  Classify: assignTaxonomy or assignSpecies with the appropriate FASTA.
  Save QC plots: write plotQualityProfile / plotErrors objects to PNG or PDF.

Required inputs:
  Demultiplexed FASTQ, optional paired reads, and a project R script.
  Classification also needs a compatible taxonomy or species reference.

Resources:
  No production database or default network download is bundled.
  List fixed references: taf-dada2 dada2-resources --list
  Plan one member (no writes/network):
    taf-dada2 dada2-resources --db-root /resource-setup/1.42 \
      --resource rdp-19-genus --dry-run
  Missing files fail. Enable setup HTTPS only with --allow-network, or use
  --archive-dir archives for original files under your project directory.
  Repeat --resource for explicitly selected members; no full-family download.

Backend-specific setup:
  mkdir -p "$HOME/.local/share/taffish/databases/dada2"
  Docker:
    TAFFISH_CONTAINER_BACKEND=docker TAFFISH_DADA2_DB_AUTO_MOUNT=0 \
      TAFFISH_DOCKER_RUN_ARGS="--user $(id -u):$(id -g) --volume=\"$HOME/.local/share/taffish/databases/dada2:/resource-setup\"" \
      taf-dada2 dada2-resources --db-root /resource-setup/1.42 \
        --resource rdp-19-genus --allow-network
  Podman:
    TAFFISH_CONTAINER_BACKEND=podman TAFFISH_DADA2_DB_AUTO_MOUNT=0 \
      TAFFISH_PODMAN_RUN_ARGS="--userns keep-id --user $(id -u):$(id -g) --volume=\"$HOME/.local/share/taffish/databases/dada2:/resource-setup\"" \
      taf-dada2 dada2-resources --db-root /resource-setup/1.42 \
        --resource rdp-19-genus --allow-network
  Apptainer:
    TAFFISH_CONTAINER_BACKEND=apptainer TAFFISH_DADA2_DB_AUTO_MOUNT=0 \
      TAFFISH_APPTAINER_RUN_ARGS="--bind=\"$HOME/.local/share/taffish/databases/dada2:/resource-setup\"" \
      taf-dada2 dada2-resources --db-root /resource-setup/1.42 \
        --resource rdp-19-genus --allow-network

Resource use and recovery:
  Discovery uses the personal root above, then /usr/local/share/taffish/databases/
  dada2/1.42 and /opt/taffish/databases/dada2/1.42. All members must validate.
  TAFFISH_DADA2_DB_PATH selects a different root.
  TAFFISH_DADA2_DB_AUTO_MOUNT=0 disables discovery (only 0 or 1 is accepted).
  The verified root is read-only at /dada2-resources on every backend.
  Your script still selects the FASTA, e.g. /dada2-resources/rdp-19-genus/
  rdp_19_toGenus_trainset.fa.gz. Automatic discovery requires host Python 3.
  Verify: taf-dada2 dada2-resources --db-root /dada2-resources --verify
  Retry interrupted setup with the same command; --force resets only bad cache,
  never old installed members. A stale install.active claim after a host crash
  needs inspection; do not blindly delete it. See README for shared installation,
  custom recipes, manual mounts, licenses and crash recovery.

Key outputs:
  Filtered reads, ASV/classification tables, R objects and plots written by your script.

Immediate notes:
  Use explicit Rscript, not "taf-dada2 pipeline.R".
  Command mode is shell-based; keep literal quotes for paths with spaces.
  For values containing shell syntax (e.g. semicolons or dollar signs), use an
  input file read by your R script; --compile shows the generated shell.
  Choose thread settings in your R script. No GUI/service port is needed.

More help:
  taf-dada2 dada2-resources --help
  https://github.com/taffish/dada2

Wrapper options:
  taf-dada2 --help       Show this usage help.
  taf-dada2 --version    Show wrapper version.
  taf-dada2 --compile    Print the generated wrapper shell.
  taf-dada2 -- --help    Show Rscript help.
  taf-dada2 -- --version Show Rscript version.
