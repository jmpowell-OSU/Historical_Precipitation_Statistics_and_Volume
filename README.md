# Historical_Precipitation_Statistics_and_Volume
A process to download historical precipitation data from the PRISM group at OSU, then use Arcpy to output descriptive statistics and volume information for selected areas in csv format. This code specifically generates desc statistics for TX, then calculates stats and volume info for the Hill Country region.

Dislcaimer, this code was created using ChatGPT, and slightly modified by the author.

First run "DataDownload.py". This script automates the bulk download, unzipping and organizing of monthly precipitation data for the entire CONUS from the PRISM site 'https://data.prism.oregonstate.edu/time_series/us/an/800m/ppt/monthly/'. When a date range and output folder are specified, GeoTIFFs are downloaded in bulk and organized into folders for each month (and one folder for annual data).

Important: Each year is approximately 750mb of data (12 monthly folders + annual folder). All data is downloaded and unpacked before the .zip files are deleted. Budget 1.5gb of storage PER YEAR for the initial download process.

The next step is "ClipBoundary.py", which clips all of the CONUS data to a user-specified region.

The final step is "StatisticsAndVolume.py". This step collects mean, median, max, and min values for the each month (plus annual) for the greater region. It then re-clips the rasters to a smaller region and calculates the same data statistics plus volume for each month within the smaller region. The data are output in 26 master CSV files: one for the clipped area and one for the greater region for each month (/annual).
