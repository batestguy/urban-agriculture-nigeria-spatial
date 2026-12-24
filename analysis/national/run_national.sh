#!/usr/bin/env bash
# Runs the national analysis from data/processed/national/lga_analysis.csv. Models first, three at a time.
set -e; mkdir -p results/national
r(){ printf '%s\n' "${@:2}" | xargs -P 3 -I{} sh -c "timeout 600 Rscript analysis/national/$1 {} 2>&1 | grep -v 'built under'"; }
r 03_models.R "M0 0" "M1 0" "M2 0" "M0 p" "M1 p" "M2 p" "M1 b" "M2 b" "M0 1" "M1 1" "M2 1"
Rscript -e 'f<-Sys.glob("results/national/model_*.csv"); stopifnot(length(f)==11); write.csv(do.call(rbind,lapply(f,read.csv)),"results/national/models.csv",row.names=FALSE)'
r 06_checks.R points robust concentration reference
r 04_compare.R agreement moran hotspots targeting area frame
Rscript analysis/national/05_figures.R 2>&1 | grep -v 'built under' || true
