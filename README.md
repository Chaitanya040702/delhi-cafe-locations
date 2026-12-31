# Case study: where should a premium café chain open its next five Delhi outlets?

**Market entry and site selection · Retail and food · Delhi**

> Practice project on public data. The café chain is made up. Not client work.

## The answer

**Skip the famous markets. Open in Lajpat Nagar first, then in four busy areas where rent may still make sense.**

- **Famous markets cost too much.** For the rent to make sense, a ground-floor shop in Khan Market would have to sell nearly four times as much as an average Starbucks in India.
- **Good areas are still open.** Three of the five picks have no premium chain within 800 m that I could find.
- **Rent decides it.** Above about ₹450 per sq ft a month, walk away.

## The Power BI report

Three pages: the answer, a comparison of 13 places, and a rent check with sliders.

![Report page 1: the five places I would open, with a map](powerbi/page-1-the-answer.jpg)

Move the sliders for rent, shop size and sales, and page 3 says if the shop can pay the rent. It checks rent only, not profit.

![Report page 3: sliders for rent, shop size and sales](powerbi/page-3-what-if.jpg)

[See page 2](powerbi/page-2-compare-areas.jpg) or [download the report](https://github.com/Chaitanya040702/delhi-cafe-locations/raw/main/powerbi/delhi_cafe.pbix). It opens in Power BI Desktop, which is free.

## The business question

A chain like Starbucks wants five new outlets in Delhi. It needs places with enough customers, room beside its rivals and rent the shop can pay. I broke that into three questions:

1. Where is demand strongest?
2. Where are rivals already crowded?
3. Where can a shop afford the rent?

## What I found

### 1. Demand is strongest in South and Central Delhi

I scored 1,293 built-up spots on area price level, restaurants, shops, offices and metro stations.

![Map of Delhi with the five picks](results/map.png)

The score can be trusted, within limits. On a scale where 0.5 is a coin toss and 1 is perfect, it got **0.85** at telling apart spots with and without a real Third Wave store. Counting restaurants alone got 0.82, so the gain is small. Population got 0.50, which means it tells you nothing.

### 2. Famous markets fail on rent

| Market | Rent per sq ft a month | Bills a day needed* | Against an average Starbucks | Verdict |
|---|---|---|---|---|
| Khan Market | ₹1,750 | 729 | 3.8x | Avoid |
| Connaught Place | ₹1,275 | 531 | 2.8x | Avoid |
| South Extension | ₹875 | 365 | 1.9x | Avoid |
| Kamla Nagar, Greater Kailash I | ₹500 | 208 | 1.1x | Only with a smaller shop |
| Karol Bagh | ₹420 | 175 | 0.9x | Affordable |
| Lajpat Nagar | ₹310 | 129 | 0.7x | Affordable |

\* To keep rent at 20% of sales, with a 1,000 sq ft shop and a ₹400 average bill. An average Starbucks would make about 190.

Chains do open in the costly markets, but often upstairs, where rent is usually lower. Third Wave's own addresses put its Khan Market and Greater Kailash I stores on the first floor and both its Connaught Place stores on the mezzanine.

### 3. Five areas pass

| | Place | Score | Premium cafés within 800 m | Still picked when I change the rules |
|---|---|---|---|---|
| 1 | Lajpat Nagar (Central Market) | 91 | 2 | 68% |
| 2 | Bhikaji Cama Place / Sarojini Nagar | 88 | 2 | 69% |
| 3 | Rajendra Nagar / Rajendra Place | 87 | 0 | 100% |
| 4 | GTB Nagar (Hudson Lane) | 84 | 0 | 97% |
| 5 | Nirman Vihar / Preet Vihar | 78 | 0 | 31% |

The last column comes from changing the weights and rules at random 1,000 times.

## The options

| Option | For | Against |
|---|---|---|
| Open in famous markets | Well-known addresses | Needs two to four times the sales of an average Starbucks |
| Open only where there is no rival | Less competition | Leaves out Lajpat Nagar, the highest-scoring area |
| **Mix of both, with a rent limit (my pick)** | Strong demand at a rent the shop can pay | Rent still has to be checked in four of the five areas |

## What I recommend

| Step | Where | Go ahead if |
|---|---|---|
| Open first | Lajpat Nagar | A shop is available near the published ₹310 per sq ft |
| Open next | Rajendra Nagar, GTB Nagar | Rent is under ₹450, and people there will pay premium prices |
| Then | Bhikaji Cama Place / Sarojini Nagar | Rent is under ₹450 |
| Decide last | Nirman Vihar / Preet Vihar | The first shops do well, as this is the weakest pick |

**Before signing anything:** count people at each place on a weekday and a weekend, get real rent quotes, and check rivals on foot.

## Risks

| Risk | What it could change | How to check |
|---|---|---|
| No footfall data. I couldn't find free passenger numbers for each metro station | A busy-looking area could be quiet | Count people on the street |
| West Delhi is thinly mapped, so it scores too low | Rajouri Garden and Punjabi Bagh have affordable rent and may deserve a place | Study West Delhi separately |
| Some rivals may be missing. Starbucks and Costa stores come from the open map only | An "empty" area may not be empty | Search Google Maps and visit |
| Shop size and average bill are my guesses | The ₹450 limit moves with shop size: ₹570 for 800 sq ft, ₹380 for 1,200 | Change them in the Excel file |
| Students near GTB Nagar and Rajendra Nagar may not pay premium prices | Two picks could fail | Ask customers there |
| Rents are asking prices, and the 15-20% rent share is from a 2019 article | The limit could be off | Get current quotes |

The test also shows where chains open, not whether those stores make money. And I had seen how each measure lined up with cafés on the map before setting the weights, so the test is not fully blind.

## How I did it

1. **Score.** I counted what is within 800 m of each spot, about a 10-minute walk. The score is 30% area price level, 25% restaurants, 20% shops, 15% offices and hotels, 10% metro. I chose the weights myself. Existing cafés are not in the score, so they can test it.
2. **Rent.** Starbucks India sold about ₹1,367 crore across roughly 500 stores, or ₹23 lakh a month per store. If 20% goes on rent, a 1,000 sq ft shop can pay about ₹450 per sq ft.
3. **Pick.** Top 20% of scores, no more than two premium cafés nearby, rent affordable where known, and at least 3 km apart.

## Files

- [`powerbi/delhi_cafe.pbix`](powerbi/delhi_cafe.pbix): the Power BI report
- [`results/cafe_sites.xlsx`](results/cafe_sites.xlsx): the picks, the rent calculator and every scored spot
- [`sql/score_areas.sql`](sql/score_areas.sql): the scoring
- [`find_sites.py`](find_sites.py): testing, rent maths and picking
- [`data/README.md`](data/README.md): where every number comes from

## Run it

```
pip install -r requirements.txt
python find_sites.py
python make_outputs.py
python powerbi/make_powerbi_data.py
pytest
```

Sources for the money figures: [Starbucks India sales](https://www.indianretailer.com/news/starbucks-india-revenue-crosses-rs-1367-cr-loss-narrows-fy26), [shop rents](https://www.outlookbusiness.com/news/retail-space-rent-in-delhis-khan-market-rises-9-annually-in-apr-jun-cw), [rent as a share of café sales](https://realtynmore.com/high-operating-costs-brew-trouble-for-indias-cafe-chains/).
