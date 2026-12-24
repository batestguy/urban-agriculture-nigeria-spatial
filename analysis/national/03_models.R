#!/usr/bin/env Rscript
# 03_models.R <model> <spatial 0|1|p|b> - one count model of OSM features, area offset. Run through run_national.sh.
# M0 area only; M1 + satellite cropland; M2 + mapping effort and population density. 0 = negative binomial, no spatial term.
# 1 = negative binomial + BYM2: the design fixed before results were seen. Its negative binomial size is not identified,
#     because the unstructured part of BYM2 already gives every LGA its own effect (five identical M2 runs gave
#     posterior mean size of about 1.5 or above 1,600: results/national/planned_model_repeats.csv, so this file is not bit-reproducible).
# p = Poisson + BYM2 (the standard form; reported) and b = negative binomial + ICAR only (check) were added for that reason.
# WAIC and CPO are not comparable for models with one effect per observation and are reported for the non-spatial models only.
source('analysis/national/00_setup.R'); suppressMessages(library(INLA))
a <- commandArgs(TRUE); m <- a[1]; S <- a[2]; s <- S!='0'
rhs <- c(M0='1', M1='l_crop', M2='l_crop+l_bld+l_hwy+l_pop')[[m]]
g <- tempfile(); nb2INLA(g, nb)
f <- paste('n ~', rhs, if (S=='b') "+ f(id, model='besag', graph=g, scale.model=TRUE, hyper=list(prec=list(prior='pc.prec',param=c(1,.01))))" else if (s) "+ f(id, model='bym2', graph=g, scale.model=TRUE, hyper=list(phi=list(prior='pc',param=c(.5,2/3)), prec=list(prior='pc.prec',param=c(1,.01))))")
t0 <- Sys.time()
q <- inla(as.formula(f), family=if (S=='p') 'poisson' else 'nbinomial', data=as.data.frame(d), offset=la, control.compute=list(waic=TRUE, cpo=TRUE), control.predictor=list(link=1), num.threads='1:1')
b <- q$summary.fixed; nm <- paste0(m, c('0'='','1'='_bym',p='_pois',b='_icar')[[S]]); H <- q$summary.hyperpar; mu <- q$summary.fitted.values$mean
print(H); cat(nm, 'mode ok', q$mode$mode.status, 'secs', as.numeric(Sys.time()-t0, units='secs'), '\n')
write_csv(data.frame(model=nm, term=rownames(b), rr=exp(b[,1]), lo=exp(b[,3]), hi=exp(b[,5]), waic=q$waic$waic, lcpo=-mean(log(q$cpo$cpo),na.rm=TRUE), size=if (S=='p') NA else H[1,1], size_lo=if (S=='p') NA else H[1,3], size_hi=if (S=='p') NA else H[1,5], phi=if ('Phi for id' %in% rownames(H)) H['Phi for id','mean'] else NA, sd_spatial=if (s) 1/sqrt(H['Precision for id','0.5quant']) else NA), sprintf('results/national/model_%s.csv', nm))
write_csv(data.frame(GID_2=d$GID_2, mu=mu, pearson=(d$n-mu)/sqrt(mu+if (S=='p') 0 else mu^2/H[1,1]), spatial=if (s) q$summary.random$id$mean[seq_len(nrow(d))] else NA), sprintf('results/national/fit_%s.csv', nm))
