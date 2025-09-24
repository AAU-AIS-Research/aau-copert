# Data Description

## Terms
- **PHEV:** Plugin Hybrid Electrical Vehicle
- **EEV:** Is an euro norm, could have been called [Euro 5 Plus](https://www.automotiveworld.com/articles/82896-the-eev-emission-standard-a-stepping-stone-to-euro-6/)
- **Mop:** mo(tor och) ped(aler) aka. moped i.e. motorized cycle with pedels?
- **Mot:** Motorcycle?

## Issues: 20220310_guidebook2019_data.csv
- Text ment to include the < char are incorrect due to improper char escaping (I presume this is an issue with the downloader removing instead of escaping the < char to protect against XSS).
- Data points from table 3-17 and 3-18 are lacking
  - PHEV Petrol Small
  - PHEV Petrol Medium
  - PHEV Petrol Large
  - PHEV Diesel Large
- Data points from table 3-23, 3-24 and 3-27 are lacking
  - Urban Hybrid Buses

## Sources
- 20220310_guidebook2019_data.csv [EMEP/EEA Guidebook2019](http://efdb.apps.eea.europa.eu/?source=%7B%22query%22%3A%7B%22match_all%22%3A%7B%7D%7D%2C%22display_type%22%3A%22tabular%22%7D)
- 20220317_guidebook2019_table_3-13.csv [COPERT EMEP/EEA Guidebook2019: Table 3-13](https://www.eea.europa.eu/publications/emep-eea-guidebook-2019/part-b-sectoral-guidance-chapters/1-energy/1-a-combustion/1-a-3-b-i/at_download/file)
- Area polygons [Dataforsyningen](https://dawadocs.dataforsyningen.dk/dok/stednavne)
  - [Download DK cities](https://api.dataforsyningen.dk/steder?hovedtype=Bebyggelse&undertype=by&format=geojson)
  - [Download DK vacation areas](https://api.dataforsyningen.dk/steder?hovedtype=Bebyggelse&undertype=sommerhusomr%C3%A5de&format=geojson)

# Tier 3

## Road network equation adoption
$$
e_{hot;t,i} = aadt_{t,i} \times len(seg_i) \times ef_{hot;t,i}
$$

Where,

$aadt_{t,i}$ = The annual average daily traffic for technology $t$ on road segment $i$. <br>
$len()$ = A function that returns the length of a segment in kilometers. <br>
$seg_i$ = A segment $i$. <br>
$ef_{hot}$ = Hot emission factor

