# Where should a premium café open in Delhi?

A café chain like Starbucks wants five new outlets in Delhi. I scored 1,293 built-up spots, checked the rent and picked five.

**Main finding: skip the famous markets. For the rent to make sense, a ground-floor shop in Khan Market would have to sell nearly four times as much as an average Starbucks in India.**

> Practice project on public data. The café chain is made up. Not client work.

![Map of Delhi with the five picks](results/map.png)

## The five picks

| | Place | Score | Premium cafés within 800 m | Why | What to check first |
|---|---|---|---|---|---|
| 1 | Lajpat Nagar (Central Market) | 91 | 2 | Best score in Delhi, and rent of about ₹310 per sq ft is affordable | Two rivals are already there |
| 2 | Bhikaji Cama Place / Sarojini Nagar | 88 | 2 | Offices, a big market and two metro stations | Rent |
| 3 | Rajendra Nagar / Rajendra Place | 87 | 0 | Lots of offices, no premium chain found | Rent, and whether students will pay premium prices |
| 4 | GTB Nagar (Hudson Lane) | 84 | 0 | Next to Delhi University | 41 other cafés nearby, and a Starbucks about 900 m away |
| 5 | Nirman Vihar / Preet Vihar | 78 | 0 | No premium chain found in this part of East Delhi | The weakest pick, see below |

I found published rent only for Lajpat Nagar. For the other four, **don't pay more than about ₹450 per sq ft a month**.

## Where not to open

| Market | Rent per sq ft a month | Bills a day needed* | Against an average Starbucks |
|---|---|---|---|
| Khan Market | ₹1,750 | 729 | 3.8x |
| Connaught Place | ₹1,275 | 531 | 2.8x |
| South Extension | ₹875 | 365 | 1.9x |

\* To keep rent at 20% of sales, with a 1,000 sq ft shop and a ₹400 average bill. An average Starbucks would make about 190.

Kamla Nagar and Greater Kailash I, at about ₹500, are just over the line. A smaller shop could work there.

Chains do open in these markets, but often upstairs, where rent is usually lower. Third Wave's own addresses put its Khan Market and Greater Kailash I stores on the first floor and both its Connaught Place stores on the mezzanine.

## How I did it

1. **Score.** For each spot I counted what is within 800 m, about a 10-minute walk. The score is 30% area price level, 25% restaurants, 20% shops, 15% offices and hotels, 10% metro. I chose these weights myself.
2. **Rent.** Starbucks India sold about ₹1,367 crore across roughly 500 stores, or ₹23 lakh a month per store. If 20% of that goes on rent, a 1,000 sq ft shop can pay about ₹450 per sq ft.
3. **Pick.** Top 20% of scores, no more than two premium cafés nearby, rent affordable where known, and at least 3 km apart.

## Does the score work?

I compared it with Third Wave's 29 real stores. Existing cafés are not part of the score, so this is a fair question to ask it.

| Method | Result (0.5 is a coin toss, 1 is perfect) |
|---|---|
| **My score** | **0.85** |
| Restaurants only | 0.82 |
| Counting everything on the map | 0.77 |
| Area price level only | 0.73 |
| People living there | 0.50 |

So it works, but it is only a little better than counting restaurants. Population tells you nothing.

19 of the 29 stores sit in the top 20% of spots. Five sit in the bottom third, four of them in West Delhi, where few shops and restaurants are on the open map.

I also changed the weights and rules at random 1,000 times:

| Pick | Chosen again |
|---|---|
| Rajendra Nagar | 100% |
| GTB Nagar | 97% |
| Bhikaji Cama Place | 69% |
| Lajpat Nagar | 68% |
| Nirman Vihar | 31% |

## What this can't tell you

- **No footfall.** I couldn't find free passenger numbers for each metro station, and I had no street counts.
- **West Delhi is scored too low** because it is thinly mapped. Rajouri Garden and Punjabi Bagh have affordable rent and deserve their own look.
- **Some cafés may be missing.** Starbucks and Costa stores come from the open map only.
- **Two numbers are my guesses:** a 1,000 sq ft shop and a ₹400 average bill. You can change both in the Excel file.
- **Rents are asking prices** for ground-floor shops. The 15-20% rent share is from a 2019 article.
- The test shows where chains open, not whether those stores make money.
- I had looked at how each measure lined up with cafés on the map before setting the weights. Some of those are also on Third Wave's list, so the test is not fully blind.

**Next step:** visit the five places, count people on a weekday and a weekend, and get real rent quotes.

## Files

- [`results/cafe_sites.xlsx`](results/cafe_sites.xlsx): the picks, the rent calculator and every scored spot
- [`sql/score_areas.sql`](sql/score_areas.sql): the scoring
- [`find_sites.py`](find_sites.py): testing, rent maths and picking
- [`data/README.md`](data/README.md): where every number comes from

## Run it

```
pip install -r requirements.txt
python find_sites.py
python make_outputs.py
pytest
```

Sources for the money figures: [Starbucks India sales](https://www.indianretailer.com/news/starbucks-india-revenue-crosses-rs-1367-cr-loss-narrows-fy26), [shop rents](https://www.outlookbusiness.com/news/retail-space-rent-in-delhis-khan-market-rises-9-annually-in-apr-jun-cw), [rent as a share of café sales](https://realtynmore.com/high-operating-costs-brew-trouble-for-indias-cafe-chains/).
