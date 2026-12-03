from pathlib import Path
import sqlite3
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression

def generate():
    rng = np.random.default_rng(42)
    rows = []
    for site, cap, start, growth, pue, tariff in [
        ("North", 12, 6.5, .17, 1.42, .09),
        ("Central", 10, 5.8, .19, 1.58, .11),
        ("West", 16, 8.2, .23, 1.32, .14)]:
        for i, month in enumerate(pd.date_range("2024-01-01", periods=24, freq="MS")):
            demand = start + growth*i + rng.normal(0,.15)
            hours = month.days_in_month*24
            it_kwh = min(demand,cap)*1000*hours
            facility_kwh = it_kwh*(pue+rng.normal(0,.025))
            rows.append(dict(site=site, month=month, capacity_mw=cap,
                demand_mw=demand, it_kwh=it_kwh, facility_kwh=facility_kwh,
                tariff=tariff, downtime_minutes=int(rng.integers(0,25)),
                hours=hours, supplier_otd=float(rng.uniform(.90,1)),
                maintenance_cost=float(rng.integers(45000,85000))))
    return pd.DataFrame(rows)

def metrics(df):
    d = df.copy()
    d["pue"] = d.facility_kwh/d.it_kwh
    d["utilization"] = d.demand_mw/d.capacity_mw
    d["energy_cost"] = d.facility_kwh*d.tariff
    d["uptime"] = 1-d.downtime_minutes/(d.hours*60)
    d["risk_flags"] = (d.pue>1.5).astype(int)+(d.utilization>.9).astype(int)+(d.supplier_otd<.95).astype(int)
    return d

def forecast(df):
    rows=[]
    for site,g in df.groupby("site"):
        g=g.sort_values("month")
        x=np.arange(len(g)).reshape(-1,1)
        y=g.demand_mw.to_numpy()
        model=LinearRegression().fit(x[:-4],y[:-4])
        mae=float(np.abs(model.predict(x[-4:])-y[-4:]).mean())
        model.fit(x,y)
        for h,p in enumerate(model.predict(np.arange(len(g),len(g)+6).reshape(-1,1)),1):
            rows.append(dict(site=site,month=g.month.max()+pd.DateOffset(months=h),
                forecast_mw=max(0,float(p)),capacity_mw=g.capacity_mw.iloc[-1],holdout_mae_mw=mae))
    return pd.DataFrame(rows)

def cooling_savings(df,target_pue):
    return float(((df.facility_kwh-df.it_kwh*target_pue).clip(lower=0)*df.tariff).sum())

def investment(capex, annual_net, discount=.10, years=5):
    if capex<0 or discount<=-1 or years<1:
        raise ValueError("Invalid investment assumptions")
    return {"npv":sum(annual_net/(1+discount)**t for t in range(1,years+1))-capex,
            "payback_years":capex/annual_net if annual_net>0 else float("inf")}

if __name__=="__main__":
    path=Path("data")
    path.mkdir(exist_ok=True)
    d=metrics(generate())
    f=forecast(d)
    d.to_csv(path/"telemetry.csv",index=False)
    f.to_csv(path/"forecast.csv",index=False)
    with sqlite3.connect(path/"portfolio.db") as con:
        d.to_sql("telemetry",con,if_exists="replace",index=False)
        f.to_sql("forecast",con,if_exists="replace",index=False)
    print(f"Generated {len(d)} observations and {len(f)} forecasts.")
