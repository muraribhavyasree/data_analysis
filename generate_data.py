"""Generate a messy synthetic retail dataset (raw_sales.csv) so the project is reproducible."""
import numpy as np, pandas as pd
rng = np.random.default_rng(42)
N = 5000
catalog = {
 "Electronics": [("Smartphone", 18000, .12), ("Headphones", 2500, .30), ("Smart Watch", 6000, .22), ("Tablet", 22000, .10)],
 "Clothing":    [("Jeans", 1800, .40), ("T-Shirt", 700, .45), ("Jacket", 3500, .38), ("Sneakers", 3000, .35)],
 "Home & Kitchen": [("Mixer Grinder", 3200, .28), ("Cookware Set", 2800, .32), ("Air Fryer", 5500, .25)],
 "Grocery":     [("Olive Oil", 650, .15), ("Basmati Rice 5kg", 750, .12), ("Coffee Beans", 480, .20)],
 "Beauty":      [("Face Serum", 1200, .50), ("Perfume", 2200, .48), ("Shampoo", 350, .35)],
}
cities = ["Mumbai", "Delhi", "Bengaluru", "Hyderabad", "Chennai", "Pune", "Kolkata", "Kadapa"]
city_w = [.20, .18, .17, .13, .11, .08, .09, .04]
rows = []
for i in range(N):
    cat = rng.choice(list(catalog)); prod, price, margin = catalog[cat][rng.integers(len(catalog[cat]))]
    d = pd.Timestamp("2025-01-01") + pd.Timedelta(days=int(rng.integers(0, 365)))
    seasonal = d.month in (10, 11, 12)               # festive-season bump
    qty = int(rng.integers(1, 5)) + (1 if seasonal and rng.random() < .4 else 0)
    rows.append(dict(order_id=f"ORD{10000+i}", order_date=d, customer_id=f"C{rng.integers(1, 1500):04d}",
        city=rng.choice(cities, p=city_w), category=cat, product=prod, quantity=qty,
        unit_price=round(price * rng.uniform(.95, 1.05), 2), unit_cost=round(price * (1 - margin), 2),
        discount=rng.choice([0, 0, .05, .10, .15, .20]), payment_method=rng.choice(["UPI", "Card", "COD", "Net Banking"])))
df = pd.DataFrame(rows)
# ---- inject mess ----
fmt = rng.choice(["%Y-%m-%d", "%d/%m/%Y", "%d-%b-%Y"], N)
df["order_date"] = [d.strftime(f) for d, f in zip(df["order_date"], fmt)]
messy = {"Bengaluru": ["Bangalore", "bengaluru ", "BENGALURU"], "Mumbai": ["mumbai", "Mumbai ", "MUMBAI"], "Delhi": ["delhi", " Delhi"]}
for c, variants in messy.items():
    idx = df.index[df.city == c]; pick = rng.choice(idx, int(len(idx) * .15), replace=False)
    df.loc[pick, "city"] = rng.choice(variants, len(pick))
df.loc[rng.choice(N, 60, replace=False), "category"] = "electronics"
df.loc[rng.choice(N, 80, replace=False), "city"] = np.nan
df.loc[rng.choice(N, 90, replace=False), "quantity"] = np.nan
df.loc[rng.choice(N, 70, replace=False), "unit_price"] = np.nan
df.loc[rng.choice(N, 40, replace=False), "payment_method"] = np.nan
df.loc[rng.choice(N, 15, replace=False), "quantity"] = -1          # invalid values
df = pd.concat([df, df.sample(150, random_state=1)], ignore_index=True)  # duplicate records
df.sample(frac=1, random_state=3).to_csv("raw_sales.csv", index=False)
print("raw_sales.csv:", df.shape)
