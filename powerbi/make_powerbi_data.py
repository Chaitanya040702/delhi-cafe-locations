"""Make the one Excel file the Power BI report reads, from the project's own results."""
import sys
from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))
import find_sites as f
from make_outputs import PLACES
from prepare_data import distance_km

ADVICE = {1675: "Open first", 3117: "Open next", 3938: "Open next", 1754: "Then", 2985: "Decide last"}
COUNTS = {"score": "Score", "premium_cafes": "Premium cafes nearby", "other_cafes": "Other cafes nearby",
          "eating_out": "Restaurants nearby", "shops": "Shops nearby", "offices_hotels": "Offices and hotels nearby",
          "metro": "Metro stations nearby"}


def build():
    s = pd.read_csv(f.OUT / "all_areas.csv")
    picks = pd.read_csv(f.OUT / "five_picks.csv")
    rents = pd.read_csv(f.DATA / "market_rents.csv")

    rows = []
    for i, p in enumerate(picks.itertuples(), 1):
        rows.append({"Order": i, "Place": PLACES[p.area_id], "Type": "My pick", "Advice": ADVICE[p.area_id],
                     "area_id": p.area_id, "Rent": p.rent, "Still picked": p.picked_again_pct / 100})
    d = distance_km(rents.lat, rents.lon, s.lat, s.lon)
    for k, m in enumerate(rents.itertuples()):
        if m.market == "Lajpat Nagar":          # already in the list as a pick
            continue
        assert d[k].min() <= f.WALK_KM, m.market
        rows.append({"Order": len(rows) + 1, "Place": m.market, "Type": "Known market", "Advice": "Not picked",
                     "area_id": int(s.area_id[d[k].argmin()]), "Rent": (m.rent_low + m.rent_high) / 2})
    places = pd.DataFrame(rows).merge(s[["area_id", *COUNTS]], on="area_id", how="left").rename(columns=COUNTS)
    places["Rent found"] = places.Rent.notna().map({True: "Yes", False: "Not found yet"})
    places = places.drop(columns="area_id")

    top = s.score >= s.score.quantile(1 - f.TOP_SHARE)
    areas = pd.DataFrame({"Spot": "Spot " + s.area_id.astype(str), "Latitude": s.lat, "Longitude": s.lon, "Score": s.score,
                          "Group": top.map({True: "High score (top 20%)", False: "Other areas"}), "Dot size": 1})
    chosen = s.area_id.isin(picks.area_id)
    areas.loc[chosen, ["Group", "Dot size"]] = ["My five picks", 8]
    areas["Place"] = s.area_id.map(PLACES)

    assumptions = pd.DataFrame([
        ("Starbucks India sales in a year (Rs)", f.STARBUCKS_SALES, "Real", "Indian Retailer, year to March 2026"),
        ("Starbucks India stores", f.STARBUCKS_STORES, "Approximate", "Over 500 stores"),
        ("Share of sales that can go on rent", f.RENT_SHARE, "Rule of thumb", "15-20% of sales, from a 2019 article"),
        ("Shop size (sq ft)", f.STORE_SQ_FT, "My assumption", ""),
        ("Average bill (Rs)", f.ORDER_VALUE, "My assumption", "")], columns=["Item", "Value", "Kind", "Source"])
    return {"Places": places, "Areas": areas, "Assumptions": assumptions}


def save(tables, path):
    wb = Workbook()
    wb.remove(wb.active)
    for name, t in tables.items():
        ws = wb.create_sheet(name + " sheet")
        ws.append(list(t.columns))
        for r in t.astype(object).where(t.notna(), None).values.tolist():
            ws.append(r)
        tab = Table(displayName=name, ref=ws.dimensions)
        tab.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2", showRowStripes=True)
        ws.add_table(tab)
        for i, c in enumerate(t.columns, 1):
            ws.column_dimensions[get_column_letter(i)].width = max(12, min(40, t[c].astype(str).str.len().max() + 2, ), len(c) + 4)
        ws.freeze_panes = "A2"
    wb.save(path)


if __name__ == "__main__":
    tables = build()
    save(tables, HERE / "cafe_powerbi_data.xlsx")
    print(tables["Places"].to_string()); print(tables["Areas"].Group.value_counts()); print(tables["Assumptions"].to_string())
