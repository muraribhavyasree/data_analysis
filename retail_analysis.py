"""Retail Sales Analysis: cleaning -> EDA -> SQL. Run: python retail_analysis.py"""
import re, sqlite3, pandas as pd
pd.set_option("display.width", 140)

# ---------- 1. LOAD & AUDIT ----------
raw = pd.read_csv("raw_sales.csv")
print("Raw shape:", raw.shape)
print("\nMissing values:\n", raw.isna().sum()[raw.isna().sum() > 0])
print("Duplicate rows:", raw.duplicated().sum())

# ---------- 2. CLEAN ----------
df = raw.drop_duplicates().copy()                                   # duplicate records

# inconsistent text: whitespace / casing / alternate spellings
for col in ["city", "category", "product", "payment_method"]:
    df[col] = df[col].str.strip().str.title()
df["city"] = df["city"].replace({"Bangalore": "Bengaluru"})

# mixed date formats -> one datetime
def parse_date(s):
    for f in ("%Y-%m-%d", "%d/%m/%Y", "%d-%b-%Y"):
        try: return pd.to_datetime(s, format=f)
        except ValueError: pass
    return pd.NaT
df["order_date"] = df["order_date"].map(parse_date)
df = df.dropna(subset=["order_date"])

# invalid values: quantity must be positive
df.loc[df["quantity"] <= 0, "quantity"] = pd.NA

# missing values (strategy documented per column)
df["city"] = df["city"].fillna("Unknown")                           # categorical -> explicit label
df["payment_method"] = df["payment_method"].fillna("Unknown")
df["quantity"] = df["quantity"].fillna(df.groupby("product")["quantity"].transform("median")).round()  # median per product
df["unit_price"] = df["unit_price"].fillna(df.groupby("product")["unit_price"].transform("median"))   # median per product

# derived columns
df["month"] = df["order_date"].dt.strftime("%Y-%m")
df["sales"] = (df["quantity"] * df["unit_price"] * (1 - df["discount"])).round(2)
df["profit"] = (df["sales"] - df["quantity"] * df["unit_cost"]).round(2)
df["order_date"] = df["order_date"].dt.strftime("%Y-%m-%d")
df = df.sort_values("order_date").reset_index(drop=True)
df.to_csv("cleaned_sales.csv", index=False)
print(f"\nCleaned shape: {df.shape} | remaining nulls: {int(df.isna().sum().sum())}")

# ---------- 3. EDA ----------
tot = df["sales"].sum()
print(f"\nRevenue: {tot:,.0f} | Profit: {df['profit'].sum():,.0f} | Margin: {100*df['profit'].sum()/tot:.1f}%")
for name, col in [("Category", "category"), ("City", "city"), ("Product", "product")]:
    g = df.groupby(col)[["sales", "profit"]].sum().sort_values("sales", ascending=False)
    g["share_%"] = (100 * g["sales"] / tot).round(1)
    print(f"\nTop {name}:\n", g.head(5).round(0))
monthly = df.groupby("month")["sales"].sum()
print("\nMonthly revenue:\n", monthly.round(0).to_string())
print(f"\nBest month: {monthly.idxmax()} | Q4 share of revenue: {100*monthly[monthly.index >= '2025-10'].sum()/tot:.1f}%")

# ---------- 4. SQL ----------
con = sqlite3.connect("retail.db")
df.to_sql("sales", con, if_exists="replace", index=False)
for q in re.split(r";\s*\n", open("queries.sql").read()):
    sql = "\n".join(l for l in q.splitlines() if not l.strip().startswith("--")).strip()
    if not sql: continue
    title = next((l for l in q.splitlines() if l.startswith("-- Q")), "")
    print(f"\n{title}\n", pd.read_sql(sql, con).to_string(index=False))
con.close()
