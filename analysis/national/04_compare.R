#!/usr/bin/env Rscript
# 04_compare.R <part> - map agreement, clustering, hot spots, targeting, area effect. Parts run in parallel.
source('analysis/national/00_setup.R'); part <- commandArgs(TRUE)[1]
out <- function(x, f) {write_csv(x, sprintf('results/national/%s.csv', f)); print(as.data.frame(x), digits=3)}
sp <- function(a, b) suppressWarnings(cor(a, b, method='spearman'))
if (part=='agreement') {
  ag <- lapply(c('All','Urban','Intermediate','Rural'), function(c) {s <- if (c=='All') d else d[d$cls==c,]
    ci <- function(x, y) {b <- replicate(NS, {i <- sample(nrow(s), replace=TRUE); sp(x[i], y[i])}); unname(quantile(b, c(.025,.975), na.rm=TRUE))}
    h <- s$highways/s$area_km2; a <- ci(s$osm_share, s$crop_share); e <- ci(s$dens, h)
    data.frame(class=c, lgas=nrow(s), with_feature=sum(s$n>0), features=sum(s$n), osm_km2=sum(s$osm_km2), crop_km2=sum(s$crop_km2), ratio=sum(s$osm_km2)/sum(s$crop_km2),
      rho_crop=sp(s$osm_share, s$crop_share), crop_lo=a[1], crop_hi=a[2], rho_dens_crop=sp(s$dens, s$crop_share), rho_hwy=sp(s$dens, h), hwy_lo=e[1], hwy_hi=e[2], rho_bld=sp(s$dens, s$buildings/s$pop2020))})
  out(bind_rows(ag), 'agreement')}
if (part=='moran') {
  mm <- function(x, n) {m <- moran.mc(x, lw, NS, zero.policy=TRUE); data.frame(variable=n, I=unname(m$statistic), p=m$p.value)}
  P <- function(m) read_csv(sprintf('results/national/fit_%s.csv', m), show_col_types=FALSE)$pearson
  out(bind_rows(mm(d$dens,'OSM feature density'), mm(d$osm_share,'OSM farmland share'), mm(d$crop_share,'Satellite cropland share'), mm(d$l_hwy,'Mapped highway density (log)'),
    mm(P('M0'),'Residual, area only'), mm(P('M1'),'Residual, + satellite cropland'), mm(P('M2'),'Residual, + mapping effort'), mm(P('M2_icar'),'Residual, + spatial effect')), 'moran')}
if (part=='hotspots') {
  # folded permutation rank p-value (one-sided, in the observed direction), Benjamini-Hochberg across 774 LGAs
  hh <- function(x) {l <- localmoran_perm(x, lw, nsim=9999, zero.policy=TRUE); p <- p.adjust(l[,'Pr(folded) Sim'], 'BH')
    x>mean(x) & lag.listw(lw,x,zero.policy=TRUE)>mean(x) & p<.05}
  h <- data.frame(GID_2=d$GID_2, state=d$state, lga=d$lga, class=d$cls, hh_osm=hh(d$dens), hh_share=hh(d$osm_share), hh_sat=hh(d$crop_share))
  write_csv(h, 'results/national/hotspots_lga.csv'); S <- h$hh_sat
  out(bind_rows(lapply(c('hh_osm','hh_share'), function(o) data.frame(map=o, n=sum(h[[o]]), sat=sum(S), both=sum(h[[o]]&S), jaccard=sum(h[[o]]&S)/sum(h[[o]]|S), expected_both=sum(h[[o]])*mean(S)))), 'hotspots')}
if (part=='targeting') {
  # share of satellite cropland inside the LGAs protected when 10/20/30% of LGA land is covered, by ranking rule
  tg <- function(s, r, b) {o <- order(-r, runif(length(r))); k <- cumsum(s$area_km2[o])<=b*sum(s$area_km2); sum(s$crop_km2[o][k])/sum(s$crop_km2)}
  TG <- expand.grid(class=c('All','Urban','Urban+Intermediate'), budget=c(.1,.2,.3), stringsAsFactors=FALSE)
  out(bind_cols(TG, bind_rows(lapply(seq_len(nrow(TG)), function(i) {s <- switch(TG$class[i], All=d, Urban=d[d$cls=='Urban',], d[d$cls!='Rural',])
    b <- TG$budget[i]; r <- replicate(NS, tg(s, runif(nrow(s)), b))
    data.frame(n=nrow(s), satellite=tg(s,s$crop_share,b), osm_density=mean(replicate(200,tg(s,s$dens,b))), osm_share=mean(replicate(200,tg(s,s$osm_share,b))), random=mean(r), rlo=quantile(r,.025), rhi=quantile(r,.975))}))), 'targeting')}
if (part=='area') out(bind_rows(lapply(list(c('unadjusted','la'), c('adjusted','la+l_crop+l_bld+l_hwy+l_pop')), function(m) {q <- glm.nb(as.formula(paste('n ~', m[2], '+ offset(la)')), d, control=glm.control(maxit=200), init.theta=.24)
  k <- summary(q)$coefficients['la',]; data.frame(model=m[1], b=k[1], se=k[2], p=k[4], converged=q$converged && is.null(q$th.warn), per_doubling=100*(2^k[1]-1), lo=100*(2^(k[1]-1.96*k[2])-1), hi=100*(2^(k[1]+1.96*k[2])-1))})), 'area_effect')
if (part=='frame') {
  # What a partial harvest does: keep only features inside five city boxes, then (a) code unsearched LGAs as zero,
  # (b) analyse searched LGAs only, (c) zero-fill after scattering the same features at random within the boxes.
  suppressMessages(sf_use_s2(FALSE))
  B <- list(Abuja=c(8.90,7.15,9.25,7.65), Lagos=c(6.35,2.90,6.75,4.10), Kano=c(11.85,8.35,12.20,8.70), PH=c(4.70,6.90,4.95,7.15), Gombe=c(10.20,11.05,10.40,11.30))
  a <- read_csv('data/processed/national/osm_ag.csv', show_col_types=FALSE) |> filter(kind %in% c('farmland','farmyard','allotments','garden'))
  bx <- do.call(rbind, lapply(names(B), function(k) {q <- B[[k]]; st_sf(box=k, geometry=st_as_sfc(st_bbox(c(xmin=q[2],ymin=q[1],xmax=q[4],ymax=q[3]), crs=st_crs(4326))))}))
  i <- suppressMessages(suppressWarnings(st_intersection(v[,'GID_2'], bx))); suppressMessages(sf_use_s2(TRUE)); i$a <- as.numeric(st_area(i))/1e6
  s <- st_drop_geometry(i) |> group_by(GID_2) |> summarise(box=first(box), inside=sum(a)); s <- s[s$inside>.01,]
  a$k <- Reduce(function(x,k) {q <- B[[k]]; ifelse(a$lat>=q[1]&a$lat<=q[3]&a$lon>=q[2]&a$lon<=q[4], k, x)}, names(B), rep(NA,nrow(a))); a <- a[!is.na(a$k),]
  suppressMessages(sf_use_s2(FALSE)); p <- st_as_sf(a, coords=c('lon','lat'), crs=4326); w <- suppressMessages(st_intersects(p, v)); id <- d$GID_2[vapply(w, function(z) if (length(z)) z[1] else NA_integer_, 1L)]
  d$box <- s$box[match(d$GID_2, s$GID_2)]; d$inside <- coalesce(s$inside[match(d$GID_2, s$GID_2)], 0); d$nb <- as.numeric(table(factor(id, levels=d$GID_2))); in5 <- d$inside>0
  I <- function(x) unname(moran.test(x, lw, zero.policy=TRUE)$estimate[1]); sl <- function(n, off=d$area_km2, k=TRUE) {D <- data.frame(n=n,la=d$la,o=log(off))[k,]; q <- suppressWarnings(glm.nb(n~la+offset(o), D)); coef(q)[2]}
  R <- replicate(200, {n <- numeric(nrow(d)); for (k in names(B)) {j <- which(d$box==k & in5); n[j] <- rmultinom(1, sum(d$nb[j]), d$inside[j])}; c(I(n/d$area_km2), tryCatch(sl(n), error=function(e) NA))})
  lw5 <- nb2listw(suppressWarnings(poly2nb(v[in5,])), style='W', zero.policy=TRUE)
  out(data.frame(analysis=c('National harvest, 774 LGAs','Five boxes, unsearched LGAs coded zero','Five boxes, searched LGAs only','Five boxes, random scatter, coded zero'), lgas=c(774,774,sum(in5),774), features=c(sum(d$n),sum(d$nb),sum(d$nb),sum(d$nb)),
    I=c(I(d$dens), I(d$nb/d$area_km2), unname(moran.test((d$nb/d$inside)[in5], lw5, zero.policy=TRUE)$estimate[1]), mean(R[1,])), I_lo=c(NA,NA,NA,quantile(R[1,],.025)), I_hi=c(NA,NA,NA,quantile(R[1,],.975)),
    doubling=100*(2^c(sl(d$n), sl(d$nb), sl(d$nb, pmax(d$inside,1e-9), in5), mean(R[2,],na.rm=TRUE))-1), d_lo=c(NA,NA,NA,100*(2^quantile(R[2,],.025,na.rm=TRUE)-1)), d_hi=c(NA,NA,NA,100*(2^quantile(R[2,],.975,na.rm=TRUE)-1))), 'frame')}
