# Junu Rupakheti – Data Analytics Portfolio

Hi, I'm Junu. I recently graduated with a BSc (Hons) Computer Science from the University of the West of England and I'm looking to start my career in data analytics.

This portfolio includes projects I built during my studies using Excel, Power BI, Python and SQL. Each one was a chance to work with real or realistic data and figure out how to clean it, analyse it and present it in a way that's actually useful.

---

## Projects

| Project | Tools | What it covers |
|---|---|---|
| Hospital Laboratory Test Results  Dashboard | Excel,PivotTables, formulas  | Data cleaning, anomaly detection, healthcare reporting |
| Sales & Profit Performance Dashboard | Power BI, DAX | Sales analysis, profitability, BI dashboard |
| Accessibility Evaluation Dashboard | Python, Streamlit, SQL, MySQL | Data pipeline, validation, interactive dashboard |

---

## 1. Hospital Laboratory Test Results Dashboard (Excel) 

This project involved cleaning and analysing laboratory test data from three hospitals, covering Cholesterol, Glucose and HbA1c results. The original dataset contained 1,500 records, with inconsistent test names, mixed measurement units and mixed text and date values in the collection date column.

I used Excel formulas and Excel formulas and PivotTables to clean and standardise the data before carrying out the analysis.

**What I did:**

- Cleaned and validated test names, measurement values and date formats.
- Standardised Glucose and Cholesterol measurements from mg/dL to mmol/L.
- Applied project-defined thresholds to classify results as In range or Out of range.
- Used PivotTables to calculate and compare out-of-range percentages across hospitals and test categories.
- Built an interactive Excel dashboard with KPI summaries, grouped bar charts, a heatmap, monthly trend charts and date filters.

**Key findings:**

- Retained 1,392 valid test records from the original 1,500 records, representing 729 distinct patient IDs.
- Hospital A recorded the highest overall out-of-range rate at 77.36%.
- HbA1c had the highest out-of-range rate by test category at 78.66%, followed by Glucose at 77.78%.
- Cholesterol recorded the lowest out-of-range rate at 61.73%.

**Methodology note:** Results were classified using project-defined upper thresholds: Glucose above 5.5 mmol/L, Cholesterol above 5.2 mmol/L and HbA1c above 5.7%. These thresholds were used for analytical classification and should not be interpreted as clinically validated reference ranges or medical diagnoses.


### Hospital Laboratory Quality Excel Dashboard Screenshot

![Excel Dashboard](./Excel%20project/Hospital_Laboratory_Quality_Dashboard.png)
 
 

[Excel Workbook](./Excel%20project/multi_hospital_lab_result_Dashboard.xlsx) | [Sample Data](./Excel%20project/multi_hospital_lab_results.csv)

---

## 2. Sales & Profit Performance Dashboard (Power BI)

For this one I used the Superstore dataset to build a two-page Power BI dashboard that looks at sales performance, profitability and where the business is losing money.

I created DAX measures for things like Profit Ratio and Median Sales, then used quadrant analysis to split products into categories — high sales/high profit, high sales/low profit and so on. That made it much easier to see which products were actually causing problems.

**What I built:**
- KPI cards for total sales, profit and profit ratio
- A scatter plot with quadrant lines to analyse product performance
- A geographic map showing sales and profit by US state
- Monthly trend lines and interactive slicers across both pages

**What I found:**
- Three sub-categories (Tables, Bookcases, Supplies) were making a loss
- High discounts were strongly linked to negative profit
- The West region performed best; Central had the highest discounts but not the highest sales

### Sales & Profit Power BI Dashboard Screenshots


<p>
  <img src="./Power%20Bi%20project/Supermarket_Sales_Analysis_Main_Dashboard.png" width="48%"/>
  <img src="./Power%20Bi%20project/Supermarket_Sales_Analysis_Dashboard.png" width="48%"/>
</p>



[Power BI File](./Power%20Bi%20project/Superstore.pbix) | [Sample Data](./Power%20Bi%20project/Sample%20-%20Superstore.csv)

---

## 3. Accessibility Evaluation Dashboard (Python + SQL + Streamlit)

This was my final year project. The idea was to build a tool that could automatically check how accessible university websites are and track that over time.

I used the Lighthouse API to pull accessibility scores, loaded the data into a MySQL database I designed from scratch, and built a Streamlit dashboard so anyone could explore the results without touching the data directly.

**What I built:**
- A normalised MySQL database (3NF) to store and query audit results
- A data pipeline from the Lighthouse API into the database
- Data validation to make sure the scores coming in were clean and consistent
- An interactive Streamlit dashboard to compare websites and spot compliance gaps

This one taught me a lot about building something end-to-end — from raw API data all the way through to a working dashboard someone else can use.

### Accessibility Dashboard Screenshot 

![Accessibility Dashboard](./Accessibility%20Dashboard%20Project/Accessibility_Dashboard.png)

[university data](./Accessibility%20Dashboard%20project/universities.csv) | [Sample Data](./Accessibility%20Dashboard%20project/universities_full_scores.csv)




---

## What I'm working on next

I'm currently building a SQL + Power BI project that pulls data using SQL queries, cleans and transforms it, and connects it to a Power BI dashboard. The goal is to practise a full end-to-end analytics workflow.

---

## Get in touch

- **Email:** rupakhetijunu@gmail.com
- **LinkedIn:** [linkedin.com/in/junu-rupakheti-861a36372](https://linkedin.com/in/junu-rupakheti-861a36372)