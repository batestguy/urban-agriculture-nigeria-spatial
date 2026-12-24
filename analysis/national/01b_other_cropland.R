#!/usr/bin/env Rscript
# 01b_other_cropland.R - two further cropland maps, share of each LGA: Digital Earth Africa 2019 (10 m, read at 80 m; pixel
# counts on an equal-area grid, regional tiles overlaid by maximum) and GLAD 2019 (3 km cells holding per cent cropland).
suppressMessages({library(terra); library(readr); library(dplyr)})
v <- makeValid(vect('data/external/gadm41_NGA_2.shp')); v$i <- seq_len(nrow(v)); N <- nrow(v)
f <- Sys.glob('data/external/national/dea/*.tif'); cell <- sub('.*(x\\d+y\\d+).*','\\1',f); u <- unique(cell)
part <- commandArgs(TRUE)
if (length(part)) {                                             # one of four tile groups: 01b_other_cropland.R 1..4
  w <- project(v, 'EPSG:6933'); S <- matrix(0, N, 3)            # crop, valid, all pixels
  for (k in u[seq_along(u)%%4==as.integer(part)-1]) {r <- lapply(f[cell==k], rast); r <- if (length(r)>1) app(rast(r),'max',na.rm=TRUE) else r[[1]]
    c1 <- crop(w, ext(r)); if (!nrow(c1)) next
    id <- values(rasterize(c1, r, 'i'))[,1]; x <- values(r)[,1]; x[x==255] <- NA; q <- !is.na(id); ok <- q & !is.na(x)
    S <- S+cbind(tabulate(id[ok & x==1], N), tabulate(id[ok], N), tabulate(id[q], N))}
  saveRDS(S, sprintf('data/external/national/dea/part%s.rds', part)); quit()}
S <- Reduce(`+`, lapply(1:4, function(p) readRDS(sprintf('data/external/national/dea/part%s.rds', p))))
g <- crop(rast('data/external/national/glad_cropland_3km_2019.tif'), ext(v)+.1)
h <- disagg(g, 10); z <- values(rasterize(v, h, 'i'))[,1]; y <- values(h)[,1]; G <- as.numeric(tapply(y, factor(z, seq_len(N)), mean, na.rm=TRUE))/100   # 280 m sub-cells
o <- data.frame(GID_2=v$GID_2, dea_share=S[,1]/S[,2], dea_valid=S[,2]/S[,3], dea_px=S[,2], glad_share=G)
write_csv(o, 'data/processed/national/lga_other_cropland.csv'); print(summary(o))
d <- inner_join(o, read_csv('data/processed/national/lga_analysis.csv', show_col_types=FALSE), by='GID_2')
A <- d$area_km2; cat('national cropland share: WorldCover', sum(d$crop_km2)/sum(A), 'DEA', sum(d$dea_share*A)/sum(A), 'GLAD', sum(d$glad_share*A)/sum(A), '\n')
print(cor(d[,c('crop_share','dea_share','glad_share','dens','osm_share')], method='spearman'), digits=2)
print(as.data.frame(d |> group_by(state) |> summarise(wc=weighted.mean(crop_share,area_km2), dea=weighted.mean(dea_share,area_km2), glad=weighted.mean(glad_share,area_km2)) |> arrange(wc)), digits=2)
