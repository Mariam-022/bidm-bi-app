# Online Retail Executive Dashboard

Interactive BI dashboard built with Streamlit, Pandas and Plotly (BIDM Assignment 3).

## Live Demo

[Open Interactive Dashboard](YOUR_STREAMLIT_URL)

## Features
- Filters for date range, country and customer type, with empty-state messages
- 5 KPI cards with previous-period deltas
- Monthly trend, top products, price vs. units (OLS), country drill-down table
- Automated insight and filtered CSV download

## Data
[UCI Online Retail](https://archive.ics.uci.edu/dataset/352/online+retail) (Daqing Chen, CC BY 4.0): transactions from a UK online retailer, Dec 2010 to Dec 2011, in GBP.
Cleaning (`prepare_data.py`): removed duplicates, non-product codes, non-positive prices and invalid negative quantities. Cancellations are kept and netted off revenue.

## Run locally (Python 3.12+)
    python -m venv .venv
    .venv\Scripts\Activate.ps1
    pip install -r requirements.txt
    streamlit run app.py

## Screenshots
<img width="954" height="478" alt="image" src="https://github.com/user-attachments/assets/866dafd2-333d-4313-8a0f-880102f614e9" />
<img width="950" height="389" alt="image" src="https://github.com/user-attachments/assets/ea16832e-77ff-4bc9-92d7-7fd8662164aa" />



## Business recommendations
1. **Reduce UK dependence.** The UK brings about 85% of net revenue. Test targeted campaigns in the Netherlands, EIRE and Germany, the next three markets.
2. **Prepare early for the autumn peak.** September to November 2011 produced about 38% of January to November revenue. Secure stock and fulfilment capacity by August.
3. **Protect key accounts.** The top 10% of registered customers generate about 60% of registered net revenue. Give them account management and watch for inactivity.
