# fetch_deafrica.R <key ...> - Digital Earth Africa cropland extent 2019 ("filtered" 10 m layer), read at the 1:8 overview (80 m)
# into data/external/national/dea/. Tiles on the 96 km EPSG:6933 grid; keys are listed in data/external/national/dea_tiles.txt.
k <- commandArgs(TRUE); dir.create('data/external/national/dea', showWarnings=FALSE)
for (a in k) {o <- file.path('data/external/national/dea', paste0(strsplit(a,'/')[[1]][2],'_',sub('.*crop_mask_','',basename(a)))); if (file.exists(o)) next
  r <- try(sf::gdal_utils('translate', paste0('/vsicurl/https://deafrica-services.s3.af-south-1.amazonaws.com/',a), o, options=c('-outsize','1200','1200','-r','nearest','-co','COMPRESS=DEFLATE'), quiet=TRUE), silent=TRUE)
  if (inherits(r,'try-error') || !file.exists(o)) cat('FAILED', a, '\n')}
