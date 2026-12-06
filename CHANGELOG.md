# Unreleased (v0.8.2)

## Change-log
* Gridded forecasts no longer change the magnitudes of the region they are given by @pabloitu in https://github.com/cseptesting/pycsep/pull/297 (see #296)
* Catalog forecast state and seeded tests by @pabloitu in https://github.com/cseptesting/pycsep/pull/298
* `CatalogForecast.get_expected_rates()` returns the rates on every call, and `get_event_counts()` returns one count per catalog after several passes. `EvaluationResult.to_dict()` accepts a `None` or string test distribution.
* Seeded tests draw from their own random state instead of reseeding numpy's global one, so they give the same results when run in threads. Sequential seeded results are unchanged. `seed=0` is no longer ignored by the catalog M-tests. Fixed the binary T-tests (missing numpy import).
* Catalog region check, not-valid plots, catalog input, speed-ups and UTC offsets by @pabloitu in https://github.com/cseptesting/pycsep/pull/299
* Gridded, binary and Brier tests raise when the catalog region differs from the forecast region, instead of binning the observations on other cells. A catalog without region gets the forecast one.
* Consistency and distribution plots skip not-valid results (catalog tests in windows without events) instead of failing.
* Catalog readers skip blank lines and load a header-only file as an empty catalog. NaN coordinates or magnitudes are binned as outside the region. `apply_mct` works on empty catalogs. `QuadtreeGrid2D.get_index_of` raises on points outside the grid instead of dropping them. Fixed the zmap reader.
* `get_expected_rates()` is about 5 times faster, with the same rates.
* Times with a UTC offset are converted to UTC instead of the offset being dropped.
* `csep.core.binomial_evaluations` and `csep.core.brier_evaluations` are imported with `csep`.

## Credits

Pablo Iturrieta (@pabloitu)


# v0.8.1 (03/12/2026)

## Change-log
* Fixed GCMT and BSI catalog queries, removed obspy dependency by @pabloitu in https://github.com/cseptesting/pycsep/pull/294 (fixes #293)
* `query_gcmt` reads the NDK files of the Global CMT project, as the IRIS event service it used was retired. Events keep the centroid time and location and the moment magnitude rounded to 0.1, with GCMT event names as ids and times in milliseconds. `csep.utils.iris` was removed.
* `query_bsi` requests `offset=1`, as INGV rejects `offset=0`, which gave empty catalogs.
* Catalog queries raise on HTTP errors instead of returning an empty catalog, and warn when a search reaches the service limit.
* Removed the `obspy` dependency: GeoNet times and ComCat QuakeML magnitudes are parsed directly.
* Python 3.9 is no longer supported. CI tests Python 3.10 to 3.13.

## Credits

Pablo Iturrieta (@pabloitu)


# v0.8.0 (30/01/2026)

## Change-log
* Plot Refactoring by @pabloitu in https://github.com/cseptesting/pycsep/pull/263
* Upgrade to PEP660 by @pabloitu in https://github.com/cseptesting/pycsep/pull/280
* Removed scipy.repeats due to function deprecation by @pabloitu in https://github.com/cseptesting/pycsep/pull/285
* Updated build-test.yml by @pabloitu in https://github.com/cseptesting/pycsep/pull/288
* Fixed error with matplotlib and tkinter for windows by @pabloitu in https://github.com/cseptesting/pycsep/pull/290
* Added all regions and catalog queries to the documentation by @pabloitu in https://github.com/cseptesting/pycsep/pull/292

## Credits

Pablo Iturrieta (@pabloitu)
Toño Bayona (@bayonato89)
Marcus Herrmann (@mherrmann3)
Francesco Serafini (@Serra314)
Bill Savran (@wsavran)


# v0.7.0 (4/10/2025)

## Change-log

Added ROC and Molchan diagrams for gridded forecasts (#254)
Added function to map the GEAR1 global forecast into arbitrary sub-regions and lower magnitude ranges (#249)
Added two new pyCSEP tutorials in english and spanish (#251)
Implementation of the Brier Score and its consistency test (#232)
Implementation and correction of M-test with resampling and addition of a new magnitude test based on the multinomial distribution  (#268)
Fix and optimize catalog binning strategy by `bin1d_vec` (#270)
Github Actions and CI set for python >= 3.9 (#250)

## Credits

Toño Bayona (@bayonato89)
Marcus Herrmann (@mherrmann3)
Francesco Serafini (@Serra314)
Emanuele Biondini (@Biondini)
Pablo Iturrieta (@pabloitu)
Fabio Silva (@fabiolsilva)
Philip Maechling (@pjmaechling)
Bill Savran (@wsavran)

# v0.6.3 (2/1/2024)

## Change-log

Added test for Winodws 10 on GitHub actions ([#244](https://github.com/SCECcode/pycsep/pull/244))  
Removed shading in plotting fewer than 3 forecasts ([#247](https://github.com/SCECcode/pycsep/pull/247))  
Fixed tutorial for plot_customizations ([#242](https://github.com/SCECcode/pycsep/pull/242))  
Fixed negative binomial consistency plots now have the correct boundaries ([#245](https://github.com/SCECcode/pycsep/pull/245))  
Changed environment build of pypi-publish from miniconda to micromamba ([#238](https://github.com/SCECcode/pycsep/pull/238))  
Fixed negative timestamps parsing for Windows ([#230](https://github.com/SCECcode/pycsep/pull/230))  
Fixed writing catalog csv files on Windows ([#235](https://github.com/SCECcode/pycsep/pull/235))

## Credits
Pablo Iturrieta (@pabloitu)  
William Savran (@wsavran)  
Philip Maechling (@pjmaechling)  
Fabio Silva (@fabiolsilva)

# v0.6.2 (6/16/2023)

## Change-log
Fixed an error-bar bug for normalized consistency plots ([#222](https://github.com/SCECcode/pycsep/pull/222))  
Fixed handles URL exception or SSL verifications errors for both python 3.8 and 3.11 inclusive ([#231](https://github.com/SCECcode/pycsep/pull/231))  
Included CMT Catalog accessor ([#217](https://github.com/SCECcode/pycsep/pull/217))  
Added NZ catalog reader ([#213](https://github.com/SCECcode/pycsep/pull/213))

## Credits
Pablo Iturrieta (@pabloitu)  
Kenny Graham (@KennyGraham1)  
Fabio Silva (@fabiolsilva)

# v0.6.1 (12/12/2022)

## Change-log
Added quadtree csv reader ([#186](https://github.com/SCECcode/pycsep/pull/186))  
Non-Poissonian tests
([#189](https://github.com/SCECcode/pycsep/pull/189),
[#205](https://github.com/SCECcode/pycsep/pull/205),
[#208](https://github.com/SCECcode/pycsep/pull/208),
[#209](https://github.com/SCECcode/pycsep/pull/209))  
Added plots for p-values, and confidence ranges for consistency tests ([#190](https://github.com/SCECcode/pycsep/pull/190))    
Added NZ testing and collection regions ([#198](https://github.com/SCECcode/pycsep/pull/198))  
Fixed region border plotting issue ([#199](https://github.com/SCECcode/pycsep/pull/199))  
Added documentation for non-Poissonian tests ([#202](https://github.com/SCECcode/pycsep/pull/202))  
Support for BSI catalog ([#201](https://github.com/SCECcode/pycsep/pull/201))  
Fixed compatibility with new version of matplotlib ([#206](https://github.com/SCECcode/pycsep/pull/206))

## Credits
Pablo Iturrieta (@pabloitu)  
Jose Bayona (@bayonato89)  
Khawaja Asim (@khawajasim)  
William Savran (@wsavran)

# v0.6.0 (02/04/2022)

## Change-log
Adds support for quadtree regions ([#184](https://github.com/SCECcode/pycsep/pull/184))

## Credits
Khawaja Asim (@khawajasim)  
William Savran (@wsavran)

# v0.5.2 (01/25/2022)
## Change-log
Fixed failing build from matplotlib 3.5.0 release (#162)  
Updates to documentation and tutorials (#165)  
Added theory of tests to documentation (#171)  
Added notebooks folder for community recipes (#173)  
Pin numpy version to 1.25.1 to fix (#168) 

## Credits
William Savran (@wsavran)
Kirsty Bayliss (@kirstybayliss)

# v0.5.1 (11/15/2021)

## Change-log
Modified plot_spatial_dataset and plot_catalog to correctly handle Global plots (#150)  
Updated plot_customizations example in the docs (#150)  
Added DOI badge and conda downloads badge (#156)  
Added plotting args to catalog evaluation plots (#154)  
Add option to ignore colorbar in spatial dataset plots (#154)

## Credits
William Savran (@wsavran)  
Pablo Iturrieta (@pabloitu)

# v0.5.0 (11/03/2021)

## Change-log
- Removed normalization of rates on CL-Test (#117)
- Added function to compute bin-wise log-likelihood scores (#118)
- Properly use region to compute spatial counts and spatial magnitude counts in region class (#122)
- Fix for simplified 'fast' lat-lon ratio calculation (#125)
- Add feature to read forecasts with swapped lat/lon values in file (#130)
- Add 'percentile' argument for plotting Poisson evaluations (#131)
- Modify comparison plot to simultaneously plot T and W tests (#132)
- Add feature to trace region outline when plotting spatial data sets (#133)
- Better handling for magnitude ticks in plotting catalogs (#134)
- Refactor polygon to models module (#135)
- Added arguments to modify the fontsize for grid labels and basemap plots (#136)
- Added function to return the midpoints of the valid testing region (#137)
- Include regions when serializing catalogs to JSON (#138)
- Add support for spatial forecasts (#142)
- Upated CI workflows to reduce time required and fix intermittent OOM issues (#145)
- Adds function `get_event_counts` to catalog forecasts (#146)
- Updated README.md (#147)

## Credits
Jose Bayona (@bayonato89)
Marcus Hermann (@mherrmann3)
Pablo Iturrieta (@pabloitu)
Philip Maechling (@pjmaechling)


# v0.4.1 04/14/2021
    - Added 'fast' projection option for plotting spatial datasets (#110)
    - Fixed region border missing when plotted in various projections (#110)
    - Fixed bug where ascii catalog-based forecasts could be incorrectly loaded (#111)

# v0.4.0 03/24/2021 
    - Fixed issue in plot_poisson_consistency_test where one_sided_lower argument not coloring markers correctly
    - Added several plot configurations based on Cartopy 
      - Plotting spatial datasets with ESRI basemap
      - Plotting catalog
      - Plotting regions using outline of polygon
      - Added defaults to forecasts and catalogs
    - Added reader for gzipped UCERF3-ETAS forecasts
    - Updates for INGV readers
    - Fixed bug causing certain events to be placed into incorrrect bins
      
# v0.2 11/11/2020
  Added new catalog formats, support for masked forecast bins, and bug fixes, where applicable PR id are shown in parenthesis.

    - Fixed bug where filtering by catalog by lists did not remove all desired events (#37)
    - Included fast reader for Horus catalog (#39)
    - Modified INGV emrcmt reader (#40)
    - Fixed ndk reader and added unit tests (#44)
    - Fixed issue where magnitues were not correctly bound to gridded-forecast class (#46)
    - Fixed issue where forecasts did not work if lat/lon were not sorted (#47)
    - Fixed minor bug where catalog class did not implement inherited method (#52)
    - Gridded forecasts now parse flag from the ASCII file (#50)
    - Fixed issue where catalog did not filter properly using datetimes (#55)
    


# v0.1 10/08/2020
    Initial release to PyPI and conda-forge

    - Poisson evaluations for gridded forecasts
    - Likelihood-free evaluations for catalog-based forecasts
    - Catalog gridding and filtering
    - Plotting utilities
    - Forecast input and output
    - Documentation at docs.cseptesting.org

# v0.1-dev, 08/16/2018 -- Initial release.
