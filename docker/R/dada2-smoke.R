args <- commandArgs(trailingOnly = TRUE)
outdir <- if (length(args) >= 1) args[[1]] else file.path(tempdir(), paste0("taf-dada2-smoke-", Sys.getpid()))

link <- Sys.readlink(outdir)
if (file.exists(outdir) || (!is.na(link) && nzchar(link))) stop("output already exists; choose a fresh directory")
stopifnot(dir.create(outdir, recursive = TRUE, showWarnings = FALSE))

suppressPackageStartupMessages({
  library(dada2)
})

fq <- system.file("extdata", "sam1F.fastq.gz", package = "dada2")
tax_ref <- system.file("extdata", "example_train_set.fa.gz", package = "dada2")
stopifnot(file.exists(fq), file.exists(tax_ref))

filt <- file.path(outdir, "sam1F.filtered.fastq.gz")
track <- filterAndTrim(
  fq,
  filt,
  maxN = 0,
  maxEE = 2,
  truncQ = 2,
  minLen = 50,
  compress = TRUE,
  multithread = FALSE,
  verbose = FALSE
)
stopifnot(file.exists(filt), is.matrix(track), track[1, "reads.out"] > 0)

derep <- derepFastq(filt, verbose = FALSE)
data("tperr1", package = "dada2")
err <- inflateErr(tperr1, 2)

dada_res <- dada(
  derep,
  err = err,
  multithread = FALSE,
  selfConsist = FALSE,
  pool = FALSE
)
stopifnot(length(getUniques(dada_res)) > 0)

seqtab <- makeSequenceTable(list(sample1 = dada_res))
stopifnot(nrow(seqtab) == 1, ncol(seqtab) > 0, sum(seqtab) > 0)

seqtab_nochim <- removeBimeraDenovo(
  seqtab,
  method = "consensus",
  multithread = FALSE,
  verbose = FALSE
)
stopifnot(nrow(seqtab_nochim) == 1, ncol(seqtab_nochim) > 0)

tax <- assignTaxonomy(
  getSequences(seqtab_nochim),
  tax_ref,
  multithread = FALSE,
  verbose = FALSE
)
stopifnot(nrow(tax) == ncol(seqtab_nochim))

utils::write.table(
  seqtab_nochim,
  file.path(outdir, "sequence_table_nochim.tsv"),
  sep = "\t",
  quote = FALSE,
  col.names = NA
)
utils::write.table(
  tax,
  file.path(outdir, "taxonomy.tsv"),
  sep = "\t",
  quote = FALSE,
  col.names = NA
)
utils::write.table(
  track,
  file.path(outdir, "filter_track.tsv"),
  sep = "\t",
  quote = FALSE,
  col.names = NA
)

manifest <- data.frame(
  field = c("dada2_version", "reads_in", "reads_out", "asv_count", "taxonomy_rows"),
  value = c(
    as.character(utils::packageVersion("dada2")),
    as.character(track[1, "reads.in"]),
    as.character(track[1, "reads.out"]),
    as.character(ncol(seqtab_nochim)),
    as.character(nrow(tax))
  )
)
utils::write.table(
  manifest,
  file.path(outdir, "smoke_summary.tsv"),
  sep = "\t",
  quote = FALSE,
  row.names = FALSE
)

cat("dada2_smoke_ok\t", outdir, "\n", sep = "")
