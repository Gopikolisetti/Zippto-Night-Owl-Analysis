# Zippto Night Owl | Analyst walkthrough
The first page of [the report](Night_Owl.pdf) is the CFO memo. [All 12 answers and SQL](answers.md) include full precision. Currency is INR. Source is the [v1.1 assessment ZIP](https://d2ufls9ug2ki79.cloudfront.net/uploaded/1797833337810-zippto_night_owl_v1.1.zip).

## Run locally
Use Python 3.12 from this folder. Extract the source files directly into raw/ for a rebuild. The dashboard can run immediately from the included Parquet file.
```
python -m pip install -r requirements.txt
python build.py raw
streamlit run app.py
```
The report is a written analysis of v1.1. Run python report.py after building to typeset it. For other datasets revise the written figures and conclusions manually.

## Explain each part in a walkthrough
1. Pandas in build.py converts clocks first. For example 20:00 UTC becomes 01:30 IST the next day. Store IDs provide consistent city names. After removing equivalent copies, an assertion stops the build if two different records still share an ID.
2. Refunds are negative events. Their positive magnitude reduces net sales once. Counting them as new deliveries would distort order volume. Revenue follows the supplied cost sheet.
3. DuckDB runs answers.sql on four tables registered by build.py. Delivered covers all weeks. Launch_orders contains the costed launch period. Assigned includes non-buyers. Audit stores raw counts. Use the build command to run the queries together.
4. In economics.csv every monetary field is per delivery. A night store with 40 orders costs 2300/40 = 57.50 per order. Use total contribution divided by total orders across stores. An unweighted average would overstate small stores.
5. experiment.csv reports the free-minus-control difference, 95% bounds and two-sided p-values. The assigned customer is the unit. A buyer with five orders contributes one observation of five. Week rows are exploratory. The early/late contrast uses repeated observations within users. The fee experiment cannot prove that opening at night caused extra spending.
6. app.py reads metrics.parquet. Filter a city, then a store, week, band and arm. Repeat is recalculated for the selected population. The chat uses keyword lookup on filtered metrics and handles one metric per question. Use sidebar filters for scope.
7. Forecast uses a flat trailing four-week mean to avoid extrapolating early promotion effects. Reforecast if fees change.

## AI judgment
AI helped write the cleaning, SQL, statistical comparisons and draft memo. Its first download script incorrectly assumed the requests package was installed. That attempt failed. curl obtained the archive and the extracted README and column headers were checked before analysis. A more consequential check was comparing exact duplicates (1,133) with repeated IDs (3,702). The normalized ledger had zero ID conflicts. The dashboard Night filter reproduced SQL volume, AOV, margin, repeat and on-time results. Review these checks personally before presenting them.

## Publish
Create a new public GitHub repository after unlock. Upload the extracted project files at the repository root, leaving raw data out. Confirm the assessment permits sharing derived data before publishing metrics.parquet, which includes coded customer IDs. In Streamlit Community Cloud select the repository, its main branch and app.py. Submit the repository URL, the public Night_Owl.pdf file URL and the deployed app URL. Test all three signed out.
