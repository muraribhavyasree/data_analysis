"""Builds retail_dashboard.xlsx: Data + Analysis (SUMIFS formulas) + Dashboard (KPIs and charts)."""
import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L

df = pd.read_csv("cleaned_sales.csv"); n = len(df); last = n + 1
F = "Arial"; NAVY = "1F3864"
hdr_fill = PatternFill("solid", fgColor=NAVY); hdr_font = Font(name=F, bold=True, color="FFFFFF")
body = Font(name=F, size=10); thin = Side(style="thin", color="BFBFBF")
INR, PCT = '₹#,##0;(₹#,##0);-', '0.0%'

wb = Workbook(); dash = wb.active; dash.title = "Dashboard"
ana = wb.create_sheet("Analysis"); data = wb.create_sheet("Data")

# ---------- DATA ----------
cols = ["order_id","order_date","customer_id","city","category","product","quantity","unit_price","unit_cost","discount","payment_method","month","sales","profit"]
data.append([c.replace("_", " ").title() for c in cols])
for r in df.itertuples(index=False):
    i = data.max_row + 1
    data.append([r.order_id, r.order_date, r.customer_id, r.city, r.category, r.product, r.quantity, r.unit_price, r.unit_cost,
                 r.discount, r.payment_method, r.month, f"=ROUND(G{i}*H{i}*(1-J{i}),2)", f"=ROUND(M{i}-G{i}*I{i},2)"])
for c in data[1]: c.fill, c.font, c.alignment = hdr_fill, hdr_font, Alignment(horizontal="center")
for row in data.iter_rows(min_row=2):
    for c in row: c.font = body
    row[7].number_format = row[8].number_format = row[12].number_format = row[13].number_format = '#,##0.00'
    row[9].number_format = '0%'
for i, w in enumerate([11,12,12,12,16,18,9,11,11,9,14,10,13,13], 1): data.column_dimensions[L(i)].width = w
data.freeze_panes = "A2"; data.auto_filter.ref = f"A1:N{last}"
R = lambda col: f"Data!${col}$2:${col}${last}"          # bounded ranges

# ---------- ANALYSIS ----------
def table(top, title, key_col, keys, extra_growth=False):
    ana.cell(top, 1, title).font = Font(name=F, bold=True, size=12, color=NAVY)
    heads = [title.split(" by ")[-1].title(), "Revenue", "Profit", "Margin %", "Share %"] + (["MoM Growth %"] if extra_growth else [])
    for j, h in enumerate(heads, 1):
        c = ana.cell(top + 1, j, h); c.fill, c.font, c.alignment = hdr_fill, hdr_font, Alignment(horizontal="center")
    first = top + 2; lastr = top + 1 + len(keys)
    for k, key in enumerate(keys):
        r = first + k
        ana.cell(r, 1, key)
        ana.cell(r, 2, f"=SUMIFS({R('M')},{R(key_col)},$A{r})").number_format = INR
        ana.cell(r, 3, f"=SUMIFS({R('N')},{R(key_col)},$A{r})").number_format = INR
        ana.cell(r, 4, f"=IFERROR(C{r}/B{r},0)").number_format = PCT
        ana.cell(r, 5, f"=IFERROR(B{r}/SUM({R('M')}),0)").number_format = PCT
        if extra_growth and k > 0: ana.cell(r, 6, f"=IFERROR(B{r}/B{r-1}-1,0)").number_format = PCT
        for j in range(1, len(heads) + 1):
            ana.cell(r, j).font = body; ana.cell(r, j).border = Border(bottom=thin)
    return first, lastr

def ranked(col): return df.groupby(col)["sales"].sum().sort_values(ascending=False)
cat_keys, city_keys = list(ranked("category").index), list(ranked("city").index)
prod_keys = list(ranked("product").index[:10]); month_keys = sorted(df["month"].unique())
t_cat = table(1, "Revenue by Category", "E", cat_keys)
t_city = table(t_cat[1] + 3, "Revenue by City", "D", city_keys)
t_prod = table(t_city[1] + 3, "Revenue by Top 10 Products", "F", prod_keys)
t_mon = table(t_prod[1] + 3, "Revenue by Month", "L", month_keys, extra_growth=True)
for i, w in enumerate([20, 16, 16, 12, 12, 14], 1): ana.column_dimensions[L(i)].width = w
ana.cell(t_mon[1] + 2, 1, "Note: Product list is the top 10 by revenue as of the Python run (sorted in Python); all values are live SUMIFS on the Data sheet.").font = Font(name=F, italic=True, size=9)

# ---------- DASHBOARD ----------
dash.sheet_view.showGridLines = False
dash.merge_cells("A1:N1"); t = dash["A1"]; t.value = "Retail Sales Dashboard – FY 2025"
t.font = Font(name=F, bold=True, size=18, color="FFFFFF"); t.fill = hdr_fill; t.alignment = Alignment(vertical="center", indent=1)
dash.row_dimensions[1].height = 34
kpis = [("Total Revenue", f"=SUM({R('M')})", INR), ("Total Profit", f"=SUM({R('N')})", INR),
        ("Profit Margin", "=IFERROR(D5/B5,0)", PCT), ("Orders", f"=COUNTA({R('A')})", '#,##0'),
        ("Avg Order Value", "=IFERROR(B5/G5,0)", INR),
        ("Top City", f"=INDEX(Analysis!A{t_city[0]}:A{t_city[1]},MATCH(MAX(Analysis!B{t_city[0]}:B{t_city[1]}),Analysis!B{t_city[0]}:B{t_city[1]},0))", "@")]
# KPI cards sit in B..: label row 4, value row 5 (2 columns each, merged)
for k, (lab, f, nf) in enumerate(kpis):
    c0 = 1 + k * 2 + (0 if k < 6 else 0)
    dash.merge_cells(start_row=4, start_column=c0 + 1, end_row=4, end_column=c0 + 2)
    dash.merge_cells(start_row=5, start_column=c0 + 1, end_row=5, end_column=c0 + 2)
    a, b = dash.cell(4, c0 + 1, lab), dash.cell(5, c0 + 1, f)
    a.font = Font(name=F, size=9, color="595959"); b.font = Font(name=F, bold=True, size=15, color=NAVY); b.number_format = nf
    for r in (4, 5):
        for cc in (c0 + 1, c0 + 2): dash.cell(r, cc).fill = PatternFill("solid", fgColor="EAF0FA")
        dash.cell(r, c0 + 1).alignment = Alignment(horizontal="center")
dash.row_dimensions[5].height = 28
# Re-point derived KPIs to the right merged cells
dash["F5"].value = None
cells = {lab: dash.cell(5, 2 + k * 2).coordinate for k, (lab, _, _) in enumerate(kpis)}
dash[cells["Profit Margin"]] = f"=IFERROR({cells['Total Profit']}/{cells['Total Revenue']},0)"
dash[cells["Avg Order Value"]] = f"=IFERROR({cells['Total Revenue']}/{cells['Orders']},0)"

def style(ch, title, w=15.5, h=7.5):
    ch.title = title; ch.width, ch.height = w, h; ch.roundedCorners = False
    ch.title.overlay = False; ch.x_axis.delete = False; ch.y_axis.delete = False
def bar(title, tbl, anchor, horizontal=False):
    ch = BarChart(); ch.type = "bar" if horizontal else "col"; style(ch, title)
    ch.add_data(Reference(ana, min_col=2, min_row=tbl[0] - 1, max_row=tbl[1]), titles_from_data=True)
    ch.set_categories(Reference(ana, min_col=1, min_row=tbl[0], max_row=tbl[1]))
    ch.legend = None; ch.y_axis.numFmt = '₹#,##0,,"M"'; ch.y_axis.majorGridlines = None
    if horizontal: ch.x_axis.scaling.orientation = "maxMin"
    ch.series[0].graphicalProperties.solidFill = "2F5597"; dash.add_chart(ch, anchor)
bar("Revenue by Category", t_cat, "A7"); bar("Revenue by City", t_city, "H7")
bar("Top 10 Products by Revenue", t_prod, "A23", horizontal=True)
lc = LineChart(); style(lc, "Monthly Revenue Trend")
lc.add_data(Reference(ana, min_col=2, min_row=t_mon[0] - 1, max_row=t_mon[1]), titles_from_data=True)
lc.set_categories(Reference(ana, min_col=1, min_row=t_mon[0], max_row=t_mon[1]))
lc.legend = None; lc.y_axis.numFmt = '₹#,##0.0,,"M"'; lc.series[0].graphicalProperties.line.solidFill = "C55A11"; lc.series[0].smooth = False
dash.add_chart(lc, "H23")
dash["A39"] = "Key insights (from the Python/SQL analysis; re-check if data changes)"; dash["A39"].font = Font(name=F, bold=True, size=11, color=NAVY)
ins = ["1. Electronics generates ~60% of revenue but only ~23% of profit; Home & Kitchen and Clothing are the margin leaders.",
       "2. Tablets are the #1 product by revenue but earn a ~1% margin, so volume here adds little profit.",
       "3. Margin falls from 22% at no discount to ~1% at 20% discount, with no lift in units per order.",
       "4. Mumbai, Delhi and Bengaluru together contribute over half of revenue; December is the peak month."]
for i, s in enumerate(ins): dash.cell(40 + i, 1, s).font = body
for i in range(1, 15): dash.column_dimensions[L(i)].width = 9.5
wb.save("retail_dashboard.xlsx")
