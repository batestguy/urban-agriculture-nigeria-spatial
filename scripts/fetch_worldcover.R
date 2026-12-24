# fetch_worldcover.R - one ESA WorldCover 2021 v200 tile, read at the 1:8 overview (~80 m,
# i.e. a systematic 1-in-64 pixel sample) and written to data/external/national/.
# Usage: Rscript scripts/fetch_worldcover.R N09E006
t <- commandArgs(TRUE)[1]; Sys.setenv(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR', GDAL_HTTP_MAX_RETRY='5')
u <- sprintf('/vsicurl/https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_%s_Map.tif', t)
o <- sprintf('data/external/national/wc_%s.tif', t)
r <- try(sf::gdal_utils('translate', u, o, options=c('-outsize','4500','4500','-r','nearest','-co','COMPRESS=DEFLATE'), quiet=TRUE))
cat(t, file.exists(o), if (file.exists(o)) file.size(o), '\n')
