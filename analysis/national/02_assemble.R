#!/usr/bin/env Rscript
# 02_assemble.R - one row per local government area: OSM cultivated land, mapping effort, satellite cropland.
suppressMessages({library(sf); library(dplyr); library(readr)})
v <- st_read('data/external/gadm41_NGA_2.shp', quiet=TRUE) |> st_make_valid()
k <- read_csv('data/processed/national/lga_covariates.csv', show_col_types=FALSE)
pt <- function(d) st_as_sf(d, coords=c('lon','lat'), crs=4326)
suppressMessages(sf_use_s2(FALSE))
at <- function(p) {h <- suppressMessages(st_intersects(p, v)); vapply(h, function(z) if (length(z)) z[1] else NA_integer_, 1L)}
a <- read_csv('data/processed/national/osm_ag.csv', show_col_types=FALSE)
a$GID_2 <- v$GID_2[at(pt(a))]
MAIN <- c('farmland','farmyard','allotments','garden')   # same tags as the earlier five-city layer
A <- a |> filter(!is.na(GID_2), kind %in% MAIN) |> group_by(GID_2) |>
  summarise(n=n(), n_farmland=sum(kind=='farmland'), osm_km2=sum(area_m2[kind %in% c('farmland','allotments')])/1e6)
g <- read_csv('data/processed/national/osm_mapping_grid.csv.gz', show_col_types=FALSE)
g$GID_2 <- v$GID_2[at(pt(g))]
G <- g |> filter(!is.na(GID_2)) |> group_by(GID_2) |> summarise(buildings=sum(buildings), highways=sum(highways))
d <- k |> filter(type=='Local Authority') |> left_join(A, by='GID_2') |> left_join(G, by='GID_2') |>
  mutate(across(c(n,n_farmland,osm_km2,buildings,highways), ~coalesce(.x, 0)), crop_km2=crop_share*area_km2,
    pop_dens=pop2020/area_km2, dens=n/area_km2, osm_share=osm_km2/area_km2,
    class=factor(ifelse(pop_dens>=1500,'Urban',ifelse(pop_dens>=300,'Intermediate','Rural')), levels=c('Urban','Intermediate','Rural')))
write_csv(d, 'data/processed/national/lga_analysis.csv')
write_csv(a |> count(kind, inside=!is.na(GID_2), wt=NULL), 'data/processed/national/osm_kinds.csv')
cat('LGAs', nrow(d), '| features in LGAs', sum(d$n), 'of', nrow(a), '| zero LGAs', sum(d$n==0), '| buildings', sum(d$buildings), 'highways', sum(d$highways), 'LGAs with no buildings', sum(d$buildings==0),'\n')
cat('OSM farmland km2', sum(d$osm_km2), 'satellite cropland km2', sum(d$crop_km2), 'ratio', sum(d$osm_km2)/sum(d$crop_km2), '\n'); print(table(d$class)); print(count(a,kind,out=is.na(GID_2)))
