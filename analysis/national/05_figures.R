#!/usr/bin/env Rscript
# 05_figures.R - figures for the national paper. Springer rules: no in-figure titles, lettered parts, 174 mm wide.
suppressMessages({library(sf); library(dplyr); library(readr); library(ggplot2); library(patchwork)})
d <- read_csv('data/processed/national/lga_analysis.csv', show_col_types=FALSE)
h <- read_csv('results/national/hotspots_lga.csv', show_col_types=FALSE)
suppressMessages(sf_use_s2(FALSE))
v <- st_read('data/external/gadm41_NGA_2.shp', quiet=TRUE) |> st_make_valid()
st <- v |> group_by(NAME_1) |> summarise() |> suppressMessages()
v <- v |> inner_join(d, by='GID_2') |> left_join(h[,c('GID_2','hh_osm','hh_sat')], by='GID_2') |> st_simplify(dTolerance=.005, preserveTopology=TRUE) |> suppressWarnings()
v$hot <- factor(case_when(v$hh_osm&v$hh_sat~'Both maps', v$hh_osm~'OpenStreetMap only', v$hh_sat~'Satellite only', TRUE~'Neither'), levels=c('Both maps','OpenStreetMap only','Satellite only','Neither')); stopifnot(!any(v$hh_osm&v$hh_sat)); v$hot <- droplevels(v$hot)
th <- theme_void(base_size=9, base_family='sans') + theme(legend.position='bottom', legend.key.height=unit(3,'mm'), legend.title=element_text(size=8), plot.tag=element_text(face='bold'))
bd <- geom_sf(data=st, fill=NA, colour='grey35', linewidth=.15)
q <- function(x, n) {b <- unique(quantile(x[x>0], seq(0,1,length.out=n+1))); b}
m <- function(x, lab) {v$q <- x; ggplot(v) + geom_sf(aes(fill=q), colour=NA) + bd + th + scale_fill_viridis_c(option='D', direction=-1, name=lab, na.value='grey92', guide=guide_colourbar(barwidth=unit(32,'mm'), title.position='top'))}
a <- m(100*v$crop_share, 'Satellite cropland (% of area)')
b <- m(log10(ifelse(v$n>0, 100*v$dens, NA)), 'Mapped features per 100 km² (log10; grey = none)')
c1 <- m(log10(ifelse(v$highways>0, 100*v$highways/v$area_km2, NA)), 'Mapped highways per 100 km² (log10)')
e <- ggplot(v) + geom_sf(aes(fill=hot), colour=NA) + bd + th + scale_fill_manual(values=c('OpenStreetMap only'='#D55E00','Satellite only'='#56B4E9','Neither'='grey92'), name='Significant high clusters') + guides(fill=guide_legend(nrow=2, title.position='top'))
ggsave('results/national/fig1_maps.png', (a+b)/(c1+e) + plot_annotation(tag_levels='a'), width=174, height=175, units='mm', dpi=600, bg='white')
T <- read_csv('results/national/models.csv', show_col_types=FALSE) |> filter(term!='(Intercept)', model %in% c('M1','M2','M2_pois')) |>
  mutate(term=factor(c(l_crop='Satellite cropland share',l_bld='Mapped buildings per person',l_hwy='Mapped highway density',l_pop='Population density')[term], levels=rev(c('Satellite cropland share','Mapped buildings per person','Mapped highway density','Population density'))),
  model=factor(c(M1='Cropland only',M2='+ mapping effort',M2_pois='+ spatial effect')[model], levels=c('Cropland only','+ mapping effort','+ spatial effect')))
p <- ggplot(T, aes(rr, term, shape=model, colour=model)) + geom_vline(xintercept=1, linetype=2, colour='grey50') + geom_pointrange(aes(xmin=lo,xmax=hi), position=position_dodge(width=-.55), size=.35) +
  scale_x_log10() + scale_colour_manual(values=c('grey45','#0072B2','#D55E00'), name=NULL) + scale_shape_manual(values=c(15,16,17), name=NULL) + labs(x='Rate ratio per standard deviation (log scale)', y=NULL) + theme_bw(base_size=9) + theme(legend.position='bottom', panel.grid.minor=element_blank())
ggsave('results/national/fig2_models.png', p, width=174, height=85, units='mm', dpi=600, bg='white')
g <- read_csv('results/national/targeting.csv', show_col_types=FALSE)
g2 <- bind_rows(transmute(g,class,budget,y=satellite,rule='Satellite cropland share'), transmute(g,class,budget,y=osm_density,rule='Mapped feature density'), transmute(g,class,budget,y=osm_share,rule='Mapped farmland share')) |> mutate(class=factor(class,levels=c('All','Urban+Intermediate','Urban'),labels=c('All areas','Urban and intermediate','Urban')))
g$class <- factor(g$class,levels=c('All','Urban+Intermediate','Urban'),labels=levels(g2$class))
p <- ggplot(g2, aes(100*budget,100*y)) + geom_ribbon(data=g, aes(x=100*budget,ymin=100*rlo,ymax=100*rhi), inherit.aes=FALSE, fill='grey85') + geom_line(data=g, aes(y=100*random), linetype=3) +
  geom_line(aes(colour=rule,linetype=rule)) + geom_point(aes(colour=rule,shape=rule), size=2) + facet_wrap(~class) + scale_colour_manual(values=c('Satellite cropland share'='#009E73','Mapped feature density'='#D55E00','Mapped farmland share'='#0072B2'), name=NULL) + scale_shape_discrete(name=NULL) + scale_linetype_discrete(name=NULL) +
  scale_x_continuous(breaks=c(10,20,30)) + labs(x='Land area protected (%)', y='Satellite cropland captured (%)') + theme_bw(base_size=9) + theme(legend.position='bottom', panel.grid.minor=element_blank())
ggsave('results/national/fig3_targeting.png', p, width=174, height=85, units='mm', dpi=600, bg='white')
