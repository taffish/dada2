FROM bioconductor/bioconductor_docker:RELEASE_3_23

ARG BIOCONDUCTOR_VERSION=3.23
ARG R_VERSION=4.6.0
ARG DADA2_VERSION=1.40.0
ARG DADA2_SHA256=1d23d4f22b52ded3e33f273be6246045ffed1d8ed3f1d706c488eb884a0a30ae

LABEL maintainer="taffish@163.com"

USER root
ENV DEBIAN_FRONTEND=noninteractive
ENV BIOCONDUCTOR_VERSION=${BIOCONDUCTOR_VERSION}
ENV R_VERSION=${R_VERSION}
ENV DADA2_VERSION=${DADA2_VERSION}

RUN set -eux; \
    for attempt in 1 2 3 4 5; do \
      if apt-get -o Acquire::Retries=3 update \
       && apt-get -o Acquire::Retries=3 install -y --no-install-recommends \
            bash \
            ca-certificates \
            coreutils \
            curl \
            file \
            g++ \
            gcc \
            grep \
            gzip \
            libc-bin \
            make \
            sed \
            tar; then \
        break; \
      fi; \
      if [ "${attempt}" = "5" ]; then exit 1; fi; \
      apt-get clean; \
      rm -rf /var/lib/apt/lists/*; \
      sleep 5; \
    done; \
    rm -rf /var/lib/apt/lists/*

SHELL ["/bin/bash", "-o", "pipefail", "-c"]

RUN Rscript -e 'options(repos = c(CRAN = "https://cloud.r-project.org")); if (!requireNamespace("BiocManager", quietly = TRUE)) install.packages("BiocManager"); stopifnot(as.character(BiocManager::version()) == Sys.getenv("BIOCONDUCTOR_VERSION")); repos <- BiocManager::repositories(); ap <- available.packages(repos = repos); deps <- tools::package_dependencies("dada2", db = ap, which = c("Depends", "Imports", "LinkingTo"), recursive = TRUE)[["dada2"]]; deps <- setdiff(deps, c("R", "methods", "parallel")); missing <- deps[!vapply(deps, requireNamespace, logical(1), quietly = TRUE)]; if (length(missing)) BiocManager::install(missing, ask = FALSE, update = FALSE, Ncpus = 2); missing <- deps[!vapply(deps, requireNamespace, logical(1), quietly = TRUE)]; if (length(missing)) stop("missing R package dependencies after install: ", paste(missing, collapse = ", "))'

RUN set -eux; \
    curl --retry 5 --retry-delay 2 --retry-all-errors -fsSL \
      "https://bioconductor.org/packages/release/bioc/src/contrib/dada2_${DADA2_VERSION}.tar.gz" \
      -o /tmp/dada2.tar.gz; \
    echo "${DADA2_SHA256}  /tmp/dada2.tar.gz" | sha256sum -c -; \
    R CMD INSTALL /tmp/dada2.tar.gz; \
    mkdir -p /opt/dada2/share/doc/dada2 /opt/dada2/share/licenses/dada2 /opt/dada2/share/testdata; \
    tar -xzf /tmp/dada2.tar.gz -C /tmp; \
    install -m 0644 /tmp/dada2/README.md /opt/dada2/share/doc/dada2/README.md; \
    install -m 0644 /tmp/dada2/DESCRIPTION /opt/dada2/share/doc/dada2/DESCRIPTION; \
    install -m 0644 /tmp/dada2/NEWS /opt/dada2/share/doc/dada2/NEWS; \
    install -m 0644 /tmp/dada2/inst/CITATION /opt/dada2/share/doc/dada2/CITATION; \
    install -m 0644 /tmp/dada2/LICENSE /opt/dada2/share/licenses/dada2/LICENSE; \
    { \
      printf "upstream_github=https://github.com/benjjneb/dada2\n"; \
      printf "upstream_bioconductor=https://bioconductor.org/packages/dada2/\n"; \
      printf "bioconductor_version=%s\n" "${BIOCONDUCTOR_VERSION}"; \
      printf "package_version=%s\n" "${DADA2_VERSION}"; \
      printf "source_tarball=https://bioconductor.org/packages/release/bioc/src/contrib/dada2_%s.tar.gz\n" "${DADA2_VERSION}"; \
      printf "source_tarball_sha256=%s\n" "${DADA2_SHA256}"; \
    } > /opt/dada2/share/doc/dada2/source.txt; \
    rm -rf /tmp/dada2 /tmp/dada2.tar.gz

COPY docker/bin/ /opt/dada2/bin/
COPY docker/R/dada2-smoke.R /opt/dada2/share/testdata/dada2-smoke.R

ENV PATH=/opt/dada2/bin:${PATH}

RUN set -eux; \
    chmod 0755 /opt/dada2/bin/dada2-runtime-info; \
    chmod 0644 /opt/dada2/share/testdata/dada2-smoke.R

RUN set -eux; \
    Rscript --version 2>&1 | grep -F "Rscript (R) version ${R_VERSION}" >/dev/null; \
    Rscript -e "stopifnot(as.character(BiocManager::version()) == '${BIOCONDUCTOR_VERSION}'); stopifnot(as.character(packageVersion('dada2')) == '${DADA2_VERSION}')"; \
    dada2-runtime-info > /opt/dada2/runtime-versions.tsv; \
    grep -F "Bioconductor	${BIOCONDUCTOR_VERSION}" /opt/dada2/runtime-versions.tsv >/dev/null; \
    grep -F "dada2	${DADA2_VERSION}" /opt/dada2/runtime-versions.tsv >/dev/null; \
    Rscript -e "pkgs <- c('dada2','Biostrings','ShortRead','Rcpp','RcppParallel','IRanges','XVector','BiocGenerics','ggplot2','reshape2'); missing <- pkgs[!vapply(pkgs, requireNamespace, logical(1), quietly = TRUE)]; if (length(missing)) stop('missing R packages: ', paste(missing, collapse = ','))"; \
    Rscript /opt/dada2/share/testdata/dada2-smoke.R /tmp/taf-dada2-build-smoke; \
    test -s /tmp/taf-dada2-build-smoke/sequence_table_nochim.tsv; \
    test -s /tmp/taf-dada2-build-smoke/taxonomy.tsv; \
    test -s /tmp/taf-dada2-build-smoke/filter_track.tsv; \
    grep -F "dada2_version	${DADA2_VERSION}" /tmp/taf-dada2-build-smoke/smoke_summary.tsv >/dev/null; \
    rm -rf /tmp/taf-dada2-build-smoke

WORKDIR /root

ENV TAFFISH_ENV=TAFFISH
ENV TAFFISH_NAME=dada2
