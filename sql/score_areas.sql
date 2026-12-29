-- Score every built-up spot in Delhi for a premium cafe, from 0 to 100.
-- Existing cafes are counted but never used in the score, so they can test it.

DROP TABLE IF EXISTS area_counts;
CREATE TABLE area_counts AS
SELECT a.area_id, a.lat, a.lon, a.people_per_sq_km, a.price_level,
       SUM(p.kind = 'eating_out')            AS eating_out,
       SUM(p.kind IN ('shop', 'mall'))       AS shops,
       SUM(p.kind = 'mall')                  AS malls,
       SUM(p.kind IN ('office', 'hotel'))    AS offices_hotels,
       SUM(p.kind = 'metro')                 AS metro,
       SUM(p.kind = 'other_cafe')            AS other_cafes,
       SUM(p.kind = 'premium_cafe')          AS premium_cafes,
       COUNT(DISTINCT NULLIF(p.chain, ''))   AS premium_chains
FROM areas a
JOIN area_places ap ON ap.area_id = a.area_id
JOIN places p       ON p.place_id = ap.place_id
GROUP BY a.area_id;

-- Leave out villages, farmland and parks: fewer than 5 shops, restaurants, offices or hotels nearby.
DROP TABLE IF EXISTS area_scores;
CREATE TABLE area_scores AS
WITH ranked AS (
    SELECT *,
           PERCENT_RANK() OVER (ORDER BY price_level)        AS r_price,
           PERCENT_RANK() OVER (ORDER BY eating_out)         AS r_eating,
           PERCENT_RANK() OVER (ORDER BY shops)              AS r_shops,
           PERCENT_RANK() OVER (ORDER BY offices_hotels)     AS r_offices,
           PERCENT_RANK() OVER (ORDER BY metro)              AS r_metro
    FROM area_counts
    WHERE eating_out + shops + offices_hotels >= 5
)
SELECT area_id, lat, lon, people_per_sq_km, price_level, eating_out, shops, malls,
       offices_hotels, metro, other_cafes, premium_cafes, premium_chains,
       ROUND(100 * (0.30 * r_price + 0.25 * r_eating + 0.20 * r_shops
                  + 0.15 * r_offices + 0.10 * r_metro), 1) AS score
FROM ranked;
