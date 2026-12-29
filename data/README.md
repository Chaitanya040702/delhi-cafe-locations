# Where the data comes from

| File | What it is | Source |
|---|---|---|
| `places.csv` | Shops, restaurants, offices, hotels, metro stations and cafés | [OpenStreetMap](https://www.openstreetmap.org/copyright), 28 December 2026, © OpenStreetMap contributors |
| `area_names.csv`, `delhi_border.json` | Neighbourhood names, markets and Delhi's border | OpenStreetMap |
| `third_wave_stores.csv` | 29 Third Wave stores in Delhi, airport left out | [Third Wave's store pages](https://stores.thirdwavecoffeeroasters.com/), 29 December 2026 |
| `blue_tokai_areas.csv` | Areas where Blue Tokai has a store | [Blue Tokai's café pages](https://bluetokaicoffee.com/pages/our-cafes). Most positions are approximate: the site gave me the area, not the exact spot |
| `market_rents.csv` | Shop rents in nine markets, April to June 2026 | Cushman & Wakefield, reported by [Outlook Business](https://www.outlookbusiness.com/news/retail-space-rent-in-delhis-khan-market-rises-9-annually-in-apr-jun-cw) |
| `colony_bands.csv` | 1,924 colonies and their official A to H price band | [Delhi's property tax committee report, 2022](https://mcdonline.nic.in/portal/downloadFile/final_report_of_mvc_-v_committee_30.9.2022_230421104536436.pdf) |
| `neighbourhood_bands.csv` | Mapped neighbourhoods matched to those bands | Worked out in `prepare_data.py` |
| `areas.csv` | Points 500 m apart across Delhi, with people per sq km and price level | [WorldPop](https://www.worldpop.org/) 2026 (CC BY 4.0) and the bands above |
| `area_places.csv` | Which places are within 800 m of each point | Worked out in `prepare_data.py` |

Files made from OpenStreetMap are shared under the same [ODbL licence](https://opendatacommons.org/licenses/odbl/).

**Fixes and guesses**

- One Third Wave store had its latitude and longitude swapped. I swapped them back.
- The colony table in the PDF is jumbled, so I read each colony's band from its position in the list. Where a band letter could also be read from the row, the two agree 93% of the time.
- New Delhi's council area isn't in that report. I put Golf Links, Chanakyapuri and Jor Bagh in band A myself.
- I tried Meta's wealth map first and dropped it. It rated Narela and Seelampur as richer than Greater Kailash.

The raw downloads are too big to include. `find_sites.py` and `make_outputs.py` run without them.
