"""Draw the map and write the Excel file from the results of find_sites.py."""
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

import find_sites as f

PLACES = {1675: "Lajpat Nagar (Central Market)", 1754: "Bhikaji Cama Place / Sarojini Nagar",
          3117: "Rajendra Nagar / Rajendra Place", 3938: "GTB Nagar (Hudson Lane)",
          2985: "Nirman Vihar / Preet Vihar"}
INK, GREY = "#191919", "#666666"


def draw_map(s, picks):
    fig, ax = plt.subplots(figsize=(10, 9.6), dpi=150)
    for ring in json.load(open(f.DATA / "delhi_border.json")):
        ax.fill(*zip(*ring), facecolor="#f4f4f2", edgecolor="#b5b5b0", linewidth=1)
    blues = LinearSegmentedColormap.from_list("b", ["#d6e6fa", "#257de0", "#0d3f7a"])
    dots = ax.scatter(s.lon, s.lat, c=s.score, cmap=blues, s=34, marker="s", linewidths=0)
    stores = pd.read_csv(f.DATA / "places.csv").query("kind == 'premium_cafe'")
    ax.scatter(stores.lon, stores.lat, s=34, facecolor="white", edgecolor=INK, linewidth=1, label="Premium chain café today")
    offsets = {1675: (0.010, -0.066), 1754: (-0.200, -0.062), 3117: (-0.190, 0.040), 3938: (-0.010, 0.050), 2985: (-0.030, 0.052)}
    for i, p in enumerate(picks.itertuples(), 1):
        dx, dy = offsets[p.area_id]
        ax.annotate(PLACES[p.area_id], (p.lon, p.lat), (p.lon + dx, p.lat + dy), fontsize=11, fontweight="bold",
                    color=INK, va="center", zorder=5, arrowprops=dict(arrowstyle="-", color=INK, lw=1),
                    bbox=dict(facecolor="white", edgecolor="none", pad=2, alpha=0.9))
        ax.scatter(p.lon, p.lat, s=260, color="#f47230", edgecolor="white", linewidth=2, zorder=6)
        ax.text(p.lon, p.lat, str(i), color=INK, ha="center", va="center_baseline", fontweight="bold", zorder=7)
    ax.set_xlim(76.97, 77.36); ax.set_ylim(28.48, 28.76)
    ax.set_aspect(1 / 0.878)
    ax.set_axis_off()
    fig.text(0.06, 0.965, "Five places to open a premium café in Delhi", fontsize=19, fontweight="bold", color=INK)
    fig.text(0.06, 0.94, "Each square is a built-up spot, scored on area price level, restaurants, shops, offices and metro",
             fontsize=11, color=GREY)
    bar = fig.colorbar(dots, ax=ax, orientation="horizontal", fraction=0.025, pad=0.02, shrink=0.4)
    bar.set_label("Score (0 to 100)", color=GREY)
    bar.outline.set_visible(False)
    ax.legend(loc="upper left", frameon=False, fontsize=10)
    fig.text(0.06, 0.018, "Map data: OpenStreetMap contributors (ODbL). Store lists: OpenStreetMap, Third Wave, Blue Tokai. "
             "\nWest Delhi is thinly mapped, so it scores too low. Outer Delhi is not shown.", fontsize=8.5, color=GREY)
    fig.subplots_adjust(left=0.04, right=0.98, top=0.925, bottom=0.10)
    fig.savefig(f.OUT / "map.png")
    plt.close(fig)


def sheet(wb, title, rows, widths, note=None):
    ws = wb.create_sheet(title)
    if note:
        ws.append([note]); ws.append([])
    start = ws.max_row + 1 if note else 1
    for r in rows:
        ws.append(r)
    for c in ws[start]:
        c.font, c.fill = Font(bold=True, color="FFFFFF"), PatternFill("solid", fgColor="1F4E79")
        c.alignment = Alignment(wrap_text=True, vertical="center")
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = ws.cell(start + 1, 1)
    return ws


def write_excel(s, picks, rents):
    wb = Workbook()
    wb.remove(wb.active)
    rows = [["No.", "Place", "Score", "Premium chain cafés within 800 m", "Other cafés", "Restaurants", "Shops and malls",
             "Offices and hotels", "Metro stations", "Published rent (Rs per sq ft a month)", "Still picked when I change the rules"]]
    for i, p in enumerate(picks.itertuples(), 1):
        rows.append([i, PLACES[p.area_id], p.score, p.premium_cafes, p.other_cafes, p.eating_out, p.shops, p.offices_hotels,
                     p.metro, p.rent if p.rent == p.rent else "none found", p.picked_again_pct / 100])
    ws = sheet(wb, "Five picks", rows, [6, 38, 9, 17, 10, 13, 12, 13, 11, 20, 20],
               "Made-up café chain, real public data. Practice project, not client work.")
    for r in range(4, 9):
        ws.cell(r, 11).number_format = "0%"

    ws = wb.create_sheet("Rent maths")
    ws.append(["Change the yellow cells. Everything below them updates."]); ws.append([])
    for label, value, src in [
            ("Starbucks India sales in a year (Rs)", f.STARBUCKS_SALES, "Indian Retailer, year to March 2026"),
            ("Starbucks India stores", f.STARBUCKS_STORES, "Over 500 stores, so sales per store is approximate"),
            ("Share of sales that can go on rent", f.RENT_SHARE, "Usual range is 15-20% of sales; this is the top of it"),
            ("Store size (sq ft)", f.STORE_SQ_FT, "My assumption"),
            ("Average bill before tax (Rs)", f.ORDER_VALUE, "My assumption"),
            ("Sales per store per month (Rs)", "=B3/B4/12", "Worked out"),
            ("Highest rent worth paying (Rs per sq ft a month)", "=B8*B5/B6", "Worked out"),
            ("Bills a day at an average Starbucks", "=B8/30/B7", "Worked out")]:
        ws.append([label, value, src])
    for r in range(3, 8):
        ws.cell(r, 2).fill = PatternFill("solid", fgColor="FFF2CC")
    for r in range(3, 11):
        ws.cell(r, 2).number_format = "0%" if r == 5 else "#,##0"
    ws.append([])
    ws.append(["Market", "Asking rent (Rs per sq ft a month)", "Rent for the store a month (Rs)", "Bills a day needed",
               "Compared with an average Starbucks", "Worth a ground-floor shop?"])
    for c in ws[12]:
        c.font, c.fill = Font(bold=True, color="FFFFFF"), PatternFill("solid", fgColor="1F4E79")
        c.alignment = Alignment(wrap_text=True)
    for r, x in enumerate(rents.itertuples(), 13):
        ws.append([x.market, x.rent, f"=B{r}*$B$6", f"=C{r}/$B$5/30/$B$7", f"=D{r}/$B$10", f'=IF(B{r}<=$B$9,"Yes","No")'])
        for col, fmt in ((3, "#,##0"), (4, "0"), (5, '0.0"x"')):
            ws.cell(r, col).number_format = fmt
    ws.append([]); ws.append(["Rents: Cushman & Wakefield, April-June 2026, via Outlook Business. Middle of the published range, "
                              "ground-floor asking rents. A real deal may be lower."])
    for col, w in zip("ABCDEF", (48, 24, 48, 20, 24, 24)):
        ws.column_dimensions[col].width = w
    ws["A1"].font = Font(bold=True)

    cols = ["area_id", "lat", "lon", "score", "price_level", "people_per_sq_km", "eating_out", "shops", "offices_hotels",
            "metro", "other_cafes", "premium_cafes", "rent_market", "rent"]
    t = s.sort_values("score", ascending=False)[cols].astype(object)
    ws = sheet(wb, "All areas", [cols] + t.where(t.notna(), None).values.tolist(), [11] * len(cols))
    ws.auto_filter.ref = ws.dimensions
    wb.save(f.OUT / "cafe_sites.xlsx")


if __name__ == "__main__":
    areas, five, rent = (pd.read_csv(f.OUT / n) for n in ("all_areas.csv", "five_picks.csv", "rent_check.csv"))
    draw_map(areas, five)
    write_excel(areas, five, rent)
