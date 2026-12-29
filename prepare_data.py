"""Turn the raw downloads into the tidy CSV files in data/. See data/README.md for the sources."""
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
import tifffile
from matplotlib.path import Path as Shape

RAW, OUT = Path("data/raw"), Path("data")
KM_PER_DEG = 111.2
COS = np.cos(np.radians(28.6))          # shrinks a degree of longitude at Delhi's latitude
CELL_KM, REACH_KM = 0.5, 0.8            # grid spacing, and a walk of about 10 minutes

PREMIUM = {"starbucks": "Starbucks", "blue tokai": "Blue Tokai", "third wave": "Third Wave",
           "costa": "Costa", "tim horton": "Tim Hortons", "coffee bean": "Coffee Bean & Tea Leaf"}

BANDS = "ABCDEFGH"
# value per sq m used for property tax since 2004 (report, table 15)
BAND_VALUE = dict(zip(BANDS, (630, 500, 400, 320, 270, 230, 200, 100)))


def load(name):
    return json.loads((RAW / name).read_text(encoding="utf8"))["elements"]


def boundary():
    """Join Delhi's border pieces into closed shapes."""
    rel = next(x for x in load("osm_names.json") if "members" in x)
    parts = [[(p["lon"], p["lat"]) for p in m["geometry"]]
             for m in rel["members"] if m["type"] == "way" and m["role"] == "outer"]
    rings = []
    while parts:
        ring = parts.pop(0)
        while ring[0] != ring[-1]:
            i = next(i for i, p in enumerate(parts) if ring[-1] in (p[0], p[-1]))
            p = parts.pop(i)
            ring += p[1:] if p[0] == ring[-1] else p[-2::-1]
        rings.append(ring)
    return rings


def kind(t):
    """Sort one mapped place into the groups the score uses."""
    label = f"{t.get('brand', '')} {t.get('name', '')}".lower()
    a, s = t.get("amenity"), t.get("shop")
    if a == "cafe" or s == "coffee":
        return "premium_cafe" if any(k in label for k in PREMIUM) else "other_cafe"
    if s == "mall":
        return "mall"
    if s in ("clothes", "department_store"):
        return "shop"
    if a in ("restaurant", "cinema"):
        return "eating_out"
    if a in ("college", "university"):
        return "college"
    if "office" in t:
        return "office"
    if t.get("tourism") == "hotel":
        return "hotel"
    if t.get("railway") == "station" and t.get("station") == "subway":
        return "metro"
    return None


def places():
    rows = []
    for x in load("osm_places.json"):
        t, c = x["tags"], x.get("center", x)
        k = kind(t)
        if k:
            label = f"{t.get('brand', '')} {t.get('name', '')}".lower()
            chain = next((v for q, v in PREMIUM.items() if q in label), "") if k == "premium_cafe" else ""
            rows.append((k, t.get("name:en") or t.get("name", ""), chain, c["lat"], c["lon"]))
    df = pd.DataFrame(rows, columns=["kind", "name", "chain", "lat", "lon"])
    # the same metro station is mapped once per line
    metro = df[df.kind == "metro"].copy()
    metro["name"] = metro.name.str.replace(r"\s*\(.*\)", "", regex=True)
    metro = metro.groupby("name", as_index=False).agg(kind=("kind", "first"), chain=("chain", "first"),
                                                       lat=("lat", "mean"), lon=("lon", "mean"))
    return pd.concat([df[df.kind != "metro"], metro], ignore_index=True)


def add_official_stores(p):
    """Add stores from the chains' own lists that the open map has missed."""
    for file, chain in (("third_wave_stores.csv", "Third Wave"), ("blue_tokai_areas.csv", "Blue Tokai")):
        new = pd.read_csv(OUT / file)
        have = p[p.chain == chain]
        missing = distance_km(new.lat, new.lon, have.lat, have.lon).min(1) > 0.6
        new = new[missing].assign(kind="premium_cafe", chain=chain, name=lambda d: chain + " " + d.area)
        p = pd.concat([p, new[["kind", "name", "chain", "lat", "lon"]]], ignore_index=True)
    return p


def distance_km(lat1, lon1, lat2, lon2):
    """Distances from every point in the first list to every point in the second."""
    dy = np.subtract.outer(np.asarray(lat1), np.asarray(lat2)) * KM_PER_DEG
    dx = np.subtract.outer(np.asarray(lon1), np.asarray(lon2)) * KM_PER_DEG * COS
    return np.hypot(dx, dy)


def grid(rings):
    dlat, dlon = CELL_KM / KM_PER_DEG, CELL_KM / KM_PER_DEG / COS
    pts = np.array([p for r in rings for p in r])
    lon, lat = np.meshgrid(np.arange(pts[:, 0].min(), pts[:, 0].max(), dlon),
                           np.arange(pts[:, 1].min(), pts[:, 1].max(), dlat))
    xy = np.column_stack([lon.ravel(), lat.ravel()])
    xy = xy[np.any([Shape(r).contains_points(xy) for r in rings], axis=0)]
    return pd.DataFrame({"area_id": range(1, len(xy) + 1), "lat": xy[:, 1], "lon": xy[:, 0]})


def population(cells):
    """People per sq km in the 1 km map square under each point."""
    with tifffile.TiffFile(RAW / "pop2026.tif") as f:
        page = f.pages[0]
        step, tie = page.tags[33550].value, page.tags[33922].value
        img = page.asarray()
    col = ((cells.lon - tie[3]) / step[0]).astype(int)
    row = ((tie[4] - cells.lat) / step[1]).astype(int)
    v = img[row, col].astype(float)
    square_km = step[0] * step[1] * KM_PER_DEG ** 2 * COS
    return np.where(v < 0, 0, v) / square_km


def colony_bands():
    """Read each colony and its official price band (A best, H lowest) from the city's report.

    The columns in the PDF are jumbled, but colonies are listed band by band and in A-to-Z order
    inside each band, so a colony's position in the list gives its band.
    """
    first_of_band = {"A": 1, "B": 25, "C": 83, "D": 143, "E": 392, "F": 620, "G": 1045, "H": 1920}
    lines = (RAW / "mvc5.txt").read_text(encoding="utf8", errors="replace").split("\n")
    start = next(i for i, x in enumerate(lines) if re.match(r"\s*1\s+Anand Niketan", x))
    rows, last = [], 0
    for line in lines[start:]:
        m = re.match(r"\s*(\d{1,4})\s+([A-Za-z].*)", line)
        if not m:
            continue
        n = int(m[1])
        if n == 1 and last > 100:
            break                                   # the next list has started
        if last < n <= last + 12:
            last = n
            band = [b for b, k in first_of_band.items() if n >= k][-1]
            stated = re.search(r"\b([A-H])\s*$", line)
            rows.append((n, re.split(r"\s{2,}", m[2].strip())[0], band, stated[1] if stated else ""))
    return pd.DataFrame(rows, columns=["no", "colony", "band", "band_printed_in_row"])


def simple(name):
    name = re.sub(r"\(.*?\)", " ", str(name).lower())
    name = re.sub(r"\bextn?\b\.?|\bextension\b", "extension", name)
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", name)).strip()


def place_bands(names, colonies):
    """Give mapped neighbourhoods a band: same name first, else the middle of colonies starting with it."""
    keys = colonies.colony.map(simple)
    rank = colonies.band.map(BANDS.index)
    out = []
    for n in names[names.type != "marketplace"].itertuples():
        k = simple(n.name)
        hit = rank[keys == k]
        if hit.empty and len(k) > 4:
            hit = rank[keys.str.startswith(k + " ")]
        if len(hit):
            out.append((n.name, n.lat, n.lon, BANDS[int(hit.median())]))
    # New Delhi's own council area is not in the MCD list; published circle-rate lists put these in A
    for want in ("Golf Links", "Chanakyapuri", "Jor Bagh"):
        for n in names[names.name.map(simple) == simple(want)].itertuples():
            out.append((n.name, n.lat, n.lon, "A"))
    return pd.DataFrame(out, columns=["name", "lat", "lon", "band"]).drop_duplicates(["name", "lat"])


def price_level(cells, bands):
    """Official value per sq m, averaged from the three closest neighbourhoods with a band."""
    d = distance_km(cells.lat, cells.lon, bands.lat, bands.lon)
    near = np.argsort(d, axis=1)[:, :3]
    dist = np.take_along_axis(d, near, 1)
    w = 1 / np.maximum(dist, 0.3) ** 2
    value = bands.band.map(BAND_VALUE).to_numpy()[near]
    return (w * value).sum(1) / w.sum(1), dist[:, 0]


def main():
    rings, p = boundary(), add_official_stores(places())
    cells = grid(rings)
    cells["people_per_sq_km"] = population(cells).round(0)
    names = pd.DataFrame([(x["tags"].get("name:en") or x["tags"].get("name"), x["tags"].get("place") or "marketplace",
                           x.get("center", x)["lat"], x.get("center", x)["lon"])
                          for x in load("osm_names.json") if "members" not in x and x["tags"].get("name")],
                         columns=["name", "type", "lat", "lon"])
    colonies = colony_bands()
    bands = place_bands(names, colonies)
    level, nearest = price_level(cells, bands)
    cells["price_level"], cells["km_to_priced_place"] = level.round(0), nearest.round(2)
    colonies.to_csv(OUT / "colony_bands.csv", index=False)
    bands.round(5).to_csv(OUT / "neighbourhood_bands.csv", index=False)
    d = distance_km(cells.lat, cells.lon, p.lat, p.lon)
    i, j = np.where(d <= REACH_KM)
    links = pd.DataFrame({"area_id": cells.area_id.values[i], "place_id": j + 1, "km": d[i, j].round(3)})
    p.insert(0, "place_id", range(1, len(p) + 1))
    cells.round(5).to_csv(OUT / "areas.csv", index=False)
    p.round(5).to_csv(OUT / "places.csv", index=False)
    links.to_csv(OUT / "area_places.csv", index=False)
    names.round(5).to_csv(OUT / "area_names.csv", index=False)
    json.dump([[[round(a, 5), round(b, 5)] for a, b in r] for r in rings], open(OUT / "delhi_border.json", "w"))
    print(len(cells), "grid points;", len(links), "nearby pairs"); print(p.kind.value_counts().to_string())


if __name__ == "__main__":
    main()
