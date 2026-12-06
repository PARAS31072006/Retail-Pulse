# RetailPulse — Retail Demand Forecasting & Analytics Web App

RetailPulse is an end-to-end retail demand forecasting and interactive analytics solution built with **PostgreSQL**, **Python**, **Scikit-Learn**, **Streamlit**, and **Plotly**, alongside **Tableau** for visual benchmarking.

## Key Highlights
- **Dataset & Scope:** `retail_pulse_forecast_output.csv` covering **1,99,873 records** across **8 product categories**.
- **Core KPIs:**
  - Historical Sales: **6,28,370**
  - Predicted Demand: **6,28,274**
  - Total Revenue: **$64.82M**
  - Net Profit/Loss: **-$24.95M**
  - Average Unit Price: **344.8**
- **Interactive Features:** Cached data loading (`@st.cache_data`), session-state management, what-if price/margin simulation (`-10%` to `+45%`), interactive Plotly charts, voice/text assistant with spoken feedback, and filtered CSV export.

## Pipeline & Architecture
1. **PostgreSQL (`contoso_100k`):** Extracts and summarizes retail records from `retail_analytics_summary`.
2. **Forecasting Pipeline (`retail_pulse_model.py`):** Cleans data, trains a `RandomForestRegressor` model, evaluates performance, and exports demand forecasts.
3. **Analytics & Dashboarding:** Interactive exploration in Streamlit (`app.py`) and visual benchmarking in Tableau.

## Setup & Usage
1. Set your PostgreSQL password via environment variable or placeholder in `retail_pulse_model.py`.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the forecasting pipeline and Streamlit app:
   ```bash
   python retail_pulse_model.py
   streamlit run app.py
   ```
