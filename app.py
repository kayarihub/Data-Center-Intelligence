import streamlit as st
import plotly.express as px
from model import generate, metrics, forecast, cooling_savings, investment

st.set_page_config(page_title="Data Center Intelligence",layout="wide")
st.title("Data Center Intelligence")
st.caption("Synthetic portfolio | Decision-support prototype")
d=metrics(generate())
sites=st.sidebar.multiselect("Facilities",sorted(d.site.unique()),default=sorted(d.site.unique()))
if not sites:
    st.stop()
d=d[d.site.isin(sites)]
recent=d[d.month>d.month.max()-__import__("pandas").DateOffset(months=12)]
f=forecast(d)
target=st.sidebar.slider("Target PUE",1.1,1.7,1.3,.05)
a,b,c,e=st.columns(4)
a.metric("Annual energy cost",f"${recent.energy_cost.sum():,.0f}")
b.metric("Weighted PUE",f"{recent.facility_kwh.sum()/recent.it_kwh.sum():.2f}")
c.metric("Potential annual savings",f"${cooling_savings(recent,target):,.0f}")
e.metric("Risk flags (site-months)",int(recent.risk_flags.sum()))
st.subheader("Capacity outlook")
f["forecast_utilization"]=100*f.forecast_mw/f.capacity_mw
fig=px.line(f,x="month",y="forecast_utilization",color="site",markers=True)
fig.add_hline(y=90,line_dash="dash")
st.plotly_chart(fig,use_container_width=True)
st.dataframe(f,hide_index=True)
st.subheader("Energy and supplier performance")
st.plotly_chart(px.line(d,x="month",y="energy_cost",color="site"),use_container_width=True)
st.dataframe(recent.groupby("site")[["supplier_otd","uptime","risk_flags"]].mean(),use_container_width=True)
st.subheader("Expansion investment scenario")
capex=st.number_input("Capital investment ($)",min_value=0,value=3000000,step=100000)
net=st.number_input("Incremental annual net cash flow ($)",value=850000,step=50000)
rate=st.slider("Discount rate (%)",0,30,10)/100
r=investment(capex,net,rate)
st.metric("Five-year NPV",f"${r['npv']:,.0f}")
st.metric("Simple payback (years)",f"{r['payback_years']:.2f}")
st.caption("Scenario assumptions only; excludes terminal value and taxes. Cooling savings exclude implementation costs.")
