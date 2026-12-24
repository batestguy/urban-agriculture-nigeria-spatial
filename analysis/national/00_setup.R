#!/usr/bin/env Rscript
# 00_setup.R - shared: data, weights, standardised covariates, key-value store.
suppressMessages({library(sf); library(dplyr); library(readr); library(spdep); library(MASS)})
dir.create('results/national', showWarnings=FALSE, recursive=TRUE); set.seed(2026); NS <- 999
d <- read_csv('data/processed/national/lga_analysis.csv', show_col_types=FALSE)
v <- st_read('data/external/gadm41_NGA_2.shp', quiet=TRUE); v <- st_make_valid(v[match(d$GID_2, v$GID_2),])
nb <- suppressWarnings(poly2nb(v, queen=TRUE)); lw <- nb2listw(nb, style='W', zero.policy=TRUE)
K <- list(); put <- function(k, x) K[[k]] <<- unname(as.numeric(x))
z <- function(x) as.numeric(scale(x))
d <- d |> mutate(l_crop=z(log(crop_share+0.001)), l_bld=z(log((buildings+1)/pop2020)), l_hwy=z(log((highways+1)/area_km2)), l_pop=z(log(pop_dens)), cls=as.character(class))
d$id <- seq_len(nrow(d)); d$la <- log(d$area_km2)
