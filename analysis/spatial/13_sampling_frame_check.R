#!/usr/bin/env Rscript
# 13_sampling_frame_check.R - do the headline results survive the sampling frame?
# OSM features were requested only inside five city boxes (scripts/fetch_osm_urban_ag.py),
# but the published models treat every other LGA as an observed zero. This tests that.
# Usage: Rscript analysis/spatial/13_sampling_frame_check.R [observed|null_moran|null_slope|coverage]
suppressMessages({library(sf);library(dplyr);library(spdep);library(MASS);library(readr)})
part <- commandArgs(TRUE); if (!length(part)) part <- c('observed','null_moran','null_slope','coverage')
l <- st_transform(st_make_valid(st_read('results/lga_lisa.gpkg', quiet=TRUE)), 4326)
b <- list(Abuja=c(8.90,7.15,9.25,7.65), Lagos=c(6.35,2.90,6.75,4.10), Kano=c(11.85,8.35,12.20,8.70),
          PortHarcourt=c(4.70,6.90,4.95,7.15), Gombe=c(10.20,11.05,10.40,11.30))  # S,W,N,E
bx <- do.call(rbind, lapply(names(b), function(k) {v <- b[[k]]
  st_sf(box=k, geometry=st_as_sfc(st_bbox(c(xmin=v[2],ymin=v[1],xmax=v[4],ymax=v[3]), crs=st_crs(4326))))}))
suppressMessages(sf_use_s2(FALSE))
i <- suppressMessages(suppressWarnings(st_intersection(l[,'GID_2'], bx)))
suppressMessages(sf_use_s2(TRUE)); i$a <- as.numeric(st_area(i))/1e6
l <- left_join(l, i |> st_drop_geometry() |> group_by(GID_2) |> summarise(box=first(box), inside=sum(a)), by='GID_2')
l$inside[is.na(l$inside)] <- 0
s <- l[l$inside > 0.01,]; s$d <- s$n/s$inside
W <- function(d) nb2listw(suppressWarnings(poly2nb(d)), style='W', zero.policy=TRUE)
I <- function(x, w) unname(moran.test(x, w, zero.policy=TRUE)$estimate[1])
draw <- function(d) {n <- numeric(nrow(d)); for (k in names(b)) {ix <- which(d$box==k & d$inside>0.01)
  n[ix] <- rmultinom(1, sum(d$n[ix]), d$inside[ix])}; n}
set.seed(2026)
if ('observed' %in% part) {
  cat(sprintf('LGAs: %d | searched at all: %d | never searched: %d\n', nrow(l), nrow(s), nrow(l)-nrow(s)))
  for (z in list(list(l,l$density,'published frame'), list(s,s$d,'searched LGAs only'))) {
    p <- moran.mc(z[[2]], W(z[[1]]), 9999, zero.policy=TRUE)
    cat(sprintf('Moran, %s: I=%.3f perm p=%.4f\n', z[[3]], p$statistic, p$p.value))}
  for (z in list(list(l,l$area_km2,'published frame'), list(s,s$inside,'searched only, searched-area offset'))) {
    D <- data.frame(n=z[[1]]$n, la=log(z[[1]]$area_km2), o=log(z[[2]])); m <- glm.nb(n~la+offset(o), D)
    k <- summary(m)$coefficients[2,]; cat(sprintf('Slope, %s: b=%.3f se=%.3f p=%.2g change per doubling=%.0f%%\n', z[[3]], k[1],k[2],k[4],100*(2^k[1]-1)))}
}
if ('null_moran' %in% part) for (z in list(list(l,l$area_km2,l$density,'published frame'), list(s,s$inside,s$d,'searched only'))) {
  w <- W(z[[1]]); o <- I(z[[3]], w); r <- replicate(999, I(draw(z[[1]])/z[[2]], w))
  cat(sprintf('Random scatter inside boxes, %s: observed I=%.3f, random mean=%.3f (95%% %.3f to %.3f), one-sided p=%.3f\n',
      z[[4]], o, mean(r), quantile(r,.025), quantile(r,.975), (1+sum(r>=o))/1000))}
if ('null_slope' %in% part) {
  r <- replicate(200, tryCatch(suppressWarnings(coef(glm.nb(n~la+offset(la), data.frame(n=draw(l), la=log(l$area_km2))))[2]), error=function(e) NA))
  cat(sprintf('Random scatter, published frame: area slope mean=%.3f (95%% %.3f to %.3f), fitted %d/200\n', mean(r,na.rm=TRUE), quantile(r,.025,na.rm=TRUE), quantile(r,.975,na.rm=TRUE), sum(!is.na(r))))}
if ('coverage' %in% part) {
  e <- read_csv('data/raw/osm_exposure_by_lga.csv', show_col_types=FALSE)
  j <- left_join(st_drop_geometry(s)[,c('GID_2','n','inside','area_km2')], e[,c('gid2','n_buildings')], by=c('GID_2'='gid2')) |> filter(n_buildings>0) |> mutate(la=log(area_km2))
  cat(sprintf('Coverage controls: %d, of which searched: %d\n', sum(e$n==0), sum(j$n==0)))
  for (f in list(n~la+offset(log(inside)), n~la+offset(log(inside))+offset(log(n_buildings)), n~la+log(n_buildings)+offset(log(inside)))) {
    m <- glm.nb(f, j); k <- summary(m)$coefficients['la',]; cat(sprintf('%s | n=%d b=%.3f p=%.2g AIC=%.1f\n', paste(deparse(f),collapse=''), nrow(j), k[1], k[4], AIC(m)))}
}
