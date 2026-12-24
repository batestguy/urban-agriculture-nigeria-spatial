#!/usr/bin/env Rscript
# 06_checks.R <points|robust|concentration|reference> - (points) satellite class at mapped features against random land points;
# (robust) M2 rate ratios and rank agreement under other definitions; (concentration) where the features are.
source('analysis/national/00_setup.R'); part <- commandArgs(TRUE)[1]
out <- function(x, f) {write_csv(x, sprintf('results/national/%s.csv', f)); print(as.data.frame(x), digits=3)}
sp <- function(a, b) suppressWarnings(cor(a, b, method='spearman'))
if (part=='points') {
  suppressMessages(library(terra)); suppressMessages(sf_use_s2(FALSE))
  T <- lapply(Sys.glob('data/external/national/wc_*.tif'), rast)
  cl <- function(p) {r <- rep(NA_real_, nrow(p)); for (t in T) {e <- as.vector(ext(t)); i <- which(is.na(r) & p$lon>=e[1]&p$lon<e[2]&p$lat>=e[3]&p$lat<e[4]); if (length(i)) r[i] <- terra::extract(t, as.matrix(p[i,c('lon','lat')]))[,1]}; r}
  a <- read_csv('data/processed/national/osm_ag.csv', show_col_types=FALSE) |> filter(kind %in% c('farmland','farmyard','allotments','garden'))
  w <- suppressMessages(st_intersects(st_as_sf(a, coords=c('lon','lat'), crs=4326), v)); a$j <- vapply(w, function(z) if (length(z)) z[1] else NA_integer_, 1L); a <- a[!is.na(a$j),]
  a$wc <- cl(a); a$cls <- d$cls[a$j]
  # reference: as many random points in the same LGA as it has mapped features (what chance placement would give)
  g <- as.data.frame(st_coordinates(suppressMessages(st_sample(v, as.numeric(table(factor(a$j, seq_len(nrow(d)))))*5, exact=FALSE)))); names(g) <- c('lon','lat'); g$wc <- cl(g)
  G <- suppressMessages(st_intersects(st_as_sf(g, coords=c('lon','lat'), crs=4326), v)); g$j <- vapply(G, function(z) if (length(z)) z[1] else NA_integer_, 1L); g$cls <- d$cls[g$j]
  S <- function(x, n) data.frame(set=n, points=nrow(x), cropland=mean(x$wc==40,na.rm=TRUE), built=mean(x$wc==50,na.rm=TRUE), tree=mean(x$wc==10,na.rm=TRUE), shrub_grass=mean(x$wc %in% c(20,30),na.rm=TRUE), missing=mean(is.na(x$wc)))
  f <- a[a$kind=='farmland',]
  out(bind_rows(S(f,'Mapped farmland'), S(f[f$area_m2>=1e4,],'Mapped farmland, 1 ha or more'), S(a[a$kind=='farmyard',],'Mapped farmyard'), S(a[a$kind=='garden',],'Mapped garden'), S(g,'Random points, same LGAs'),
    S(f[f$cls=='Urban',],'Mapped farmland, urban LGAs'), S(g[g$cls %in% 'Urban',],'Random points, urban LGAs')), 'points')}
if (part=='robust') {
  fit <- function(n, y, s=d) {q <- glm.nb(y ~ l_crop+l_bld+l_hwy+l_pop+offset(la), s, control=glm.control(maxit=100)); k <- summary(q)$coefficients
    data.frame(check=n, lgas=nrow(s), features=sum(y), t(setNames(exp(k[2:5,1]), rownames(k)[2:5])), t(setNames(exp(k[2:5,1]-1.96*k[2:5,2]), paste0(rownames(k)[2:5],'_lo'))), t(setNames(exp(k[2:5,1]+1.96*k[2:5,2]), paste0(rownames(k)[2:5],'_hi'))),
      rho_crop=sp(y/s$area_km2, s$crop_share), rho_hwy=sp(y/s$area_km2, s$highways/s$area_km2))}
  m <- d$n>0; top <- d$state[which.max(ave(d$n, d$state, FUN=sum))]; k <- d$state!=top; nk <- d$cls!='Rural'; c10 <- d$n<quantile(d$n,.99)
  out(bind_rows(fit('Main definition', d$n), fit('Farmland tag only', d$n_farmland), fit('LGAs with a mapped feature', d$n[m], d[m,]), fit(paste('Without', top), d$n[k], d[k,]),
    fit('Urban and intermediate LGAs', d$n[nk], d[nk,]), fit('Without top 1% of LGAs', d$n[c10], d[c10,])), 'robust')
  o <- d$n; r <- replicate(NS, {i <- sample(nrow(d), replace=TRUE); c(sp(d$dens[i], d$highways[i]/d$area_km2[i]) - sp(d$dens[i], d$crop_share[i]))})
  out(data.frame(diff=sp(d$dens,d$highways/d$area_km2)-sp(d$dens,d$crop_share), lo=quantile(r,.025), hi=quantile(r,.975)), 'rho_difference')}
if (part=='concentration') {
  o <- sort(d$n, decreasing=TRUE); s <- d |> group_by(state) |> summarise(lgas=n(), features=sum(n), zero=sum(n==0), highways=sum(highways), osm_km2=sum(osm_km2), crop_km2=sum(crop_km2)) |> arrange(desc(features))
  # summarise() above overwrites nothing: n() is evaluated before the column n is reused
  s$lgas <- as.numeric(table(d$state)[s$state]); s$features <- as.numeric(tapply(d$n,d$state,sum)[s$state]); s$zero <- as.numeric(tapply(d$n==0,d$state,sum)[s$state])
  out(s, 'states'); out(d |> arrange(desc(n)) |> dplyr::select(lga,state,class,n,dens,osm_share,crop_share,highways) |> head(15), 'top_lgas')
  g <- d[d$n==0 & d$cls!='Rural',]; 
  X <- lm(n ~ l_crop+l_bld+l_hwy+l_pop, d); V <- vapply(c('l_crop','l_bld','l_hwy','l_pop'), function(k) 1/(1-summary(lm(reformulate(setdiff(c('l_crop','l_bld','l_hwy','l_pop'),k),k), d))$r.squared), 1)
  out(data.frame(term=names(V), vif=V), 'vif'); print(cor(d$l_hwy, d$l_pop))
  out(data.frame(nonrural_zero=nrow(g), nonrural_zero_crop_km2=sum(g$crop_km2), nonrural_zero_pop=sum(g$pop2020), top10=sum(o[1:10])/sum(o), top1pct=sum(o[1:8])/sum(o), zero=sum(o==0), zero_share_crop=sum(d$crop_km2[d$n==0])/sum(d$crop_km2), median=median(d$n), max=max(d$n)), 'concentration')}
if (part=='reference') {
  # every key comparison against three cropland maps, nationally and within states (no between-state contrast left)
  o <- read_csv('data/processed/national/lga_other_cropland.csv', show_col_types=FALSE); d <- left_join(d, o, by='GID_2'); d$hw <- d$highways/d$area_km2
  R <- c(WorldCover='crop_share', DEAfrica='dea_share', GLAD='glad_share'); wr <- function(x, g) ave(x, g, FUN=function(u) rank(u)-mean(rank(u)))
  tg <- function(s, r, y, b=.2) {i <- order(-r, runif(length(r))); k <- cumsum(s$area_km2[i])<=b*sum(s$area_km2); sum((y*s$area_km2)[i][k])/sum(y*s$area_km2)}
  one <- function(k) {s <- d[!is.na(d[[R[k]]]),]; y <- s[[R[k]]]; s$x <- z(log(y+.001)); u <- s$cls=='Urban'
    bt <- replicate(NS, {i <- sample(nrow(s), replace=TRUE); c(sp(s$dens[i], y[i]), cor(wr(s$dens,s$state)[i], wr(y,s$state)[i]))}); q <- glm.nb(n~x+l_bld+l_hwy+l_pop+offset(la), s, control=glm.control(maxit=200)); K <- summary(q)$coefficients
    qs <- glm.nb(n~x+l_bld+l_hwy+l_pop+state+offset(la), s, control=glm.control(maxit=200)); L <- summary(qs)$coefficients; e <- function(M,t) exp(M[t,1]+c(0,-1.96,1.96)*M[t,2])
    rnd <- replicate(NS, tg(s, runif(nrow(s)), y)); ci <- apply(bt,1,quantile,c(.025,.975))
    data.frame(map=k, lgas=nrow(s), national=sum(y*s$area_km2)/sum(s$area_km2), rho=sp(s$dens,y), lo=ci[1,1], hi=ci[2,1], rho_share=sp(s$osm_share,y), rho_urban=sp(s$dens[u],y[u]), within=cor(wr(s$dens,s$state),wr(y,s$state)), wlo=ci[1,2], whi=ci[2,2], within_hwy=cor(wr(s$dens,s$state),wr(s$hw,s$state)),
      rr=t(e(K,'x')), rr_hwy=t(e(K,'l_hwy')), fe=t(e(L,'x')), fe_hwy=t(e(L,'l_hwy')), t_sat=tg(s,y,y), t_osm=mean(replicate(200,tg(s,s$dens,y))), t_rnd=mean(rnd), t_lo=quantile(rnd,.025), t_hi=quantile(rnd,.975), zero_crop=sum((y*s$area_km2)[s$n==0])/sum(y*s$area_km2))}
  out(bind_rows(lapply(names(R), one)), 'reference'); C <- cor(d[,R], method='spearman', use='pairwise'); out(data.frame(map=names(R), C), 'reference_rho')
  p <- d[d$n==0 & d$cls!='Rural' & d$crop_share>.5 & coalesce(d$dea_share,1)>.5 & d$glad_share>.5,]
  write_csv(p |> arrange(desc(pop2020)) |> dplyr::select(lga,state,class,area_km2,pop2020,crop_share,dea_share,glad_share,highways), 'results/national/unmapped_priority.csv')
  out(data.frame(lgas=nrow(p), pop=sum(p$pop2020), states=length(unique(p$state)), crop_km2=sum(p$crop_km2)), 'unmapped_summary')}
