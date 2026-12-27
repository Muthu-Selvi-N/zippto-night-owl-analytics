# Zippto Night Owl Analytics
### Night Delivery Profitability and Customer Behavior Analytics

## Project Overview
This project analyzes Zippto's midnight-to-4 AM delivery service across four cities to evaluate profitability, customer behavior, and the impact of a free-delivery experiment.

The objective is to determine whether night delivery should be continued, optimized, or expanded.

## Business Objectives
- Evaluate day vs night delivery profitability.
- Analyze customer ordering patterns and repeat behavior.
- Measure the impact of free delivery on night orders.
- Identify loss-making cities and operational risks.
- Provide data-driven recommendations for business decisions.

## Tools and Technologies
- Python
- Pandas and NumPy
- Matplotlib and Seaborn
- SciPy and Statsmodels
- Streamlit
- Google Colab
- GitHub

## Key Findings
- Night orders contribute approximately 16.89% of delivered orders since launch.
- Night contribution margin is -₹21.52 per order after store costs.
- Day contribution margin is +₹97.17 per order.
- Night customer repeat rate is 85.72%.
- Free delivery increased night orders per assigned user by 14.85%.
- The conversion-rate improvement was not statistically significant.
- Hyderabad recorded the weakest night contribution margin.

## Dashboard
[View the Live Streamlit Dashboard](https://zippto-night-owl-analytics-bxk9fwgdf67r5x8xznnjzk.streamlit.app/)

## Project Files
- `zippto_analysis.ipynb` – Data cleaning, analysis, experiment evaluation and statistical testing.
- `app.py` – Interactive Streamlit dashboard.
- `requirements.txt` – Python dependencies.
- `zippto_dashboard_data.csv.gz` – Compressed dashboard dataset.

## How to Run the Dashboard
1. Clone or download this repository.
2. Install the dependencies:

   `pip install -r requirements.txt`

3. Run the application:

   `streamlit run app.py`

## Business Recommendation
Avoid blanket free delivery for night orders. Continue the night service with targeted promotions, city-level optimization and operational improvements. Expand only after achieving positive contribution margins.

## Author
Muthu Selvi N
