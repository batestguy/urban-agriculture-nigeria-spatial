#!/usr/bin/env Rscript
# 01_covariates.R - satellite cropland, built-up land and population for every GADM level-2 unit.
# WorldCover 2021 v200 is read at ~80 m (nearest = systematic 1-in-64 pixel sample).
suppressMessages({library(terra); library(readr)})
v <- vect('data/external/gadm41_NGA_2.shp'); v$i <- seq_len(nrow(v)); v$area_km2 <- expanse(v, unit='km')
one <- function(f) {r <- rast(f); if (is.null(intersect(ext(r), ext(v)))) return(NULL)
  c1 <- try(crop(v, ext(r)), silent=TRUE); if (inherits(c1,'try-error') || !nrow(c1)) return(NULL)
  z <- rasterize(c1, r, 'i'); crosstab(c(z, r), long=TRUE) |> setNames(c('i','cls','n'))}
fs <- Sys.glob('data/external/national/wc_*.tif')
cl <- parallel::makeCluster(4); invisible(parallel::clusterEvalQ(cl, library(terra)))
parallel::clusterExport(cl, 'one'); parallel::clusterEvalQ(cl, {v <- vect('data/external/gadm41_NGA_2.shp'); v$i <- seq_len(nrow(v)); NULL})
x <- do.call(rbind, parallel::parLapplyLB(cl, fs, one)); parallel::stopCluster(cl)
x$i <- as.integer(as.character(x$i)); x$cls <- as.integer(as.character(x$cls)); x <- x[x$cls > 0,]
s <- function(k) {t <- tapply(x$n[x$cls %in% k], factor(x$i[x$cls %in% k], levels=v$i), sum); t[is.na(t)] <- 0; as.numeric(t)}
tot <- s(sort(unique(x$cls)))
p <- rast('data/external/national/worldpop.tif')
d <- data.frame(GID_2=v$GID_2, state=v$NAME_1, lga=v$NAME_2, type=v$TYPE_2, area_km2=v$area_km2, wc_px=tot,
  crop_share=s(40)/tot, built_share=s(50)/tot, water_share=s(80)/tot,
  pop2020=extract(p, v, sum, na.rm=TRUE, exact=TRUE)[,2])
write_csv(d, 'data/processed/national/lga_covariates.csv')
print(summary(d[,-(1:4)])); cat('units', nrow(d), 'national cropland share', weighted.mean(d$crop_share, d$area_km2), 'pop', sum(d$pop2020), 'min px', min(tot), '\n'); print(table(d$type))
