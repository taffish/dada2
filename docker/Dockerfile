# Pin the official multi-platform R/Bioconductor base, not only its moving tag.
# If unavailable, audit a replacement and rebuild both native platforms.
FROM bioconductor/bioconductor_docker:RELEASE_3_24@sha256:4d674c1916aecfe940d95a8135fa67f2529aa431364fb3b7ff2d23a52a8ed363 AS dependencies

ARG BIOCONDUCTOR_VERSION=3.24
ARG R_VERSION=4.6.2
ARG DADA2_VERSION=1.42.0
ARG DADA2_SHA256=a686934eda0b7552401817c986d32ac04281125e9c687b0ce638989f2e0c8049
LABEL maintainer="taffish@163.com"
USER root
ENV BIOCONDUCTOR_VERSION=${BIOCONDUCTOR_VERSION} R_VERSION=${R_VERSION} DADA2_VERSION=${DADA2_VERSION}

# Bioconductor/CRAN dependency repositories may change or retire archives.
# The package inventory is a receipt, not a complete input lock. On drift,
# diagnose the actual package and validate a successor; do not disable checks.
RUN Rscript -e 'options(repos=c(CRAN="https://cloud.r-project.org"), timeout=600); stopifnot(as.character(getRversion())==Sys.getenv("R_VERSION"), as.character(BiocManager::version())==Sys.getenv("BIOCONDUCTOR_VERSION")); pkgs <- c("Biostrings","ShortRead","Rcpp","RcppParallel","IRanges","XVector","BiocGenerics","ggplot2","reshape2"); missing <- pkgs[!vapply(pkgs, requireNamespace, logical(1), quietly=TRUE)]; if(length(missing)) BiocManager::install(missing, version=Sys.getenv("BIOCONDUCTOR_VERSION"), ask=FALSE, update=FALSE, Ncpus=2); stopifnot(all(vapply(pkgs, requireNamespace, logical(1), quietly=TRUE)))'

# The release-specific archive is checksum-bound but upstream availability is not.
# Restore the exact verified archive or audit a new app release; never substitute devel.
RUN set -eu; \
    curl --retry 5 --retry-delay 2 --retry-all-errors -fsSL \
      "https://bioconductor.org/packages/3.24/bioc/src/contrib/dada2_${DADA2_VERSION}.tar.gz" -o /tmp/dada2.tar.gz; \
    echo "${DADA2_SHA256}  /tmp/dada2.tar.gz" | sha256sum -c -; \
    R CMD INSTALL /tmp/dada2.tar.gz; \
    mkdir -p /opt/dada2/share/doc/dada2 /opt/dada2/share/licenses/dada2 /opt/dada2/share/testdata; \
    tar -xzf /tmp/dada2.tar.gz -C /tmp; \
    for name in README.md DESCRIPTION NEWS; do install -m 0644 "/tmp/dada2/$name" "/opt/dada2/share/doc/dada2/$name"; done; \
    install -m 0644 /tmp/dada2/inst/CITATION /opt/dada2/share/doc/dada2/CITATION; \
    install -m 0644 /tmp/dada2/LICENSE /opt/dada2/share/licenses/dada2/LICENSE; \
    printf 'source=https://bioconductor.org/packages/3.24/bioc/src/contrib/dada2_%s.tar.gz\nsha256=%s\nbioconductor=%s\n' "${DADA2_VERSION}" "${DADA2_SHA256}" "${BIOCONDUCTOR_VERSION}" > /opt/dada2/share/doc/dada2/source.txt; \
    rm -rf /tmp/dada2 /tmp/dada2.tar.gz

FROM dependencies AS runtime
COPY docker/bin/ /opt/dada2/bin/
COPY docker/R/ /opt/dada2/share/testdata/
COPY src/resource_validation.py src/resource_catalog.json docker/dada2-resources.py /opt/dada2/share/
COPY docker/resource_fixture.py docker/test-resource-safety.py docker/test-resources.py /opt/dada2/share/
ENV PATH=/opt/dada2/bin:${PATH}

# Keep complete directory traversal permissions. Analysis and plots are runtime
# tests, never strict build-time numeric, GUI or rendering requirements.
RUN set -eu; \
    chmod 0755 /opt/dada2 /opt/dada2/bin /opt/dada2/share /opt/dada2/share/testdata /opt/dada2/share/doc /opt/dada2/share/doc/dada2 /opt/dada2/share/licenses /opt/dada2/share/licenses/dada2; \
    chmod 0755 /opt/dada2/bin/dada2-*; \
    chmod 0644 /opt/dada2/share/*.py /opt/dada2/share/*.json /opt/dada2/share/testdata/*.R; \
    Rscript -e 'stopifnot(as.character(getRversion())==Sys.getenv("R_VERSION"), as.character(BiocManager::version())==Sys.getenv("BIOCONDUCTOR_VERSION"), as.character(packageVersion("dada2"))==Sys.getenv("DADA2_VERSION")); suppressPackageStartupMessages(library(dada2)); p <- installed.packages(fields=c("License","Repository")); write.table(p[,c("Package","Version","License","Repository","Built")], "/opt/dada2/installed-packages.tsv", sep="\t", row.names=FALSE, quote=TRUE)'; \
    dada2-runtime-info > /opt/dada2/runtime-versions.tsv; \
    dada2-resources --help; \
    dada2-resources --list > /dev/null; \
    dpkg-query -W > /opt/dada2/system-packages.tsv; \
    chmod 0644 /opt/dada2/*.tsv

WORKDIR /tmp
ENV TAFFISH_ENV=TAFFISH TAFFISH_NAME=dada2
# Do not start the inherited base-image RStudio service.
CMD ["Rscript", "--help"]
