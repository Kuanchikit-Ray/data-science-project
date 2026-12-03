# Visitor Arrivals, Hotel Occupancy, and Bus Ridership in Macao

This repository showcases the monthly relationship analysis from CISC7204 Class E, Team 01. The semester project also examined seasonality and bus service by location and hour. This portfolio edition documents the findings that can be reproduced from the 36-month dataset included here.

**Status:** Completed semester project.  
**My contribution:** I led the hotel occupancy module and the relationship analysis. I also served as team reporter and quality reviewer. The underlying analysis and original report figures are credited to Team 01.

## Research question

How did monthly visitor arrivals, hotel occupancy and public bus passenger trips move together in Macao from January 2023 to December 2025? Did the relationship between hotel occupancy and bus trips persist after accounting for visitor arrivals?

## Data sources and usage permissions

The CSV in [data/macao_monthly_2023_2025.csv](data/macao_monthly_2023_2025.csv) contains the 36 matched months from the team's dated snapshot. It contains only aggregate statistics. The source snapshot was retrieved by Team 01 on 4 November 2026.

| CSV field | Meaning and source |
| --- | --- |
| `month` | Calendar month, `YYYY-MM`. |
| `visitor_arrivals`, `same_day_arrivals` | Monthly counts from the [Macao Statistics and Census Service (DSEC) key indicators](https://www.dsec.gov.mo/WebServices/ListOfKeyIndicatorID.aspx?lang=en-US). The team used indicators 27 and 127. Overnight arrivals equal total arrivals minus same-day arrivals. |
| `hotel_guests`, `hotel_occupancy_pct` | Monthly hotel guest count and guest-room occupancy rate in percent from DSEC's monthly hotel statistics. Find the monthly tourism publications in the [DSEC publication catalogue](https://www.dsec.gov.mo/Subscription.aspx?lang=en-US). |
| `bus_daily_avg_10k` | Public bus passenger trips averaged per day, in units of 10,000. Sources: Macao Transport Bureau (DSAT) [daily ridership series](https://www.dsat.gov.mo/dsat/subpage.aspx?a_id=1686905234) and annual Q4 statistics for [2023](https://www.dsat.gov.mo/pdf/statistics/2023/4/tc/1.pdf), [2024](https://www.dsat.gov.mo/pdf/statistics/2024/4/tc/1.pdf) and [2025](https://www.dsat.gov.mo/pdf/statistics/2025/4/tc/1.pdf). Multiply by 10,000 and by the number of days in that month to estimate the monthly trip count. |

DSEC's [Tourism Statistics publication](https://www.dsec.gov.mo/getAttachment/200b10eb-04c3-46b6-86a2-897dc62f997c/E_TUR_FR_2024_Q4.aspx#page=1) permits reproduction with source attribution. [DSAT's terms](https://www.dsat.gov.mo/dsat/subpage.aspx?a_id=1614844508) permit accurate non-commercial reproduction with the source and acquisition date identified. This teaching copy includes team-processed statistics and figures. Consult the linked publications for official figures. The original artwork is credited to CISC7204 Class E, Team 01.

## Methods

The team aligned the official series by calendar month. The Python script checks the 36-month window, reconstructs the monthly bus series from daily averages, and computes Pearson correlations. It fits separate least-squares models of hotel occupancy and bus trips on arrivals, then correlates the two sets of residuals. For the partial-correlation test, one control and 36 observations give 33 degrees of freedom. It also compares the July and October averages across the three years and divides quarterly bus trips by quarterly arrivals.

## Findings

| Comparison | Result |
| --- | --- |
| Visitor arrivals and hotel occupancy | Monthly Pearson `r = 0.913`. |
| Visitor arrivals and bus trips | Monthly Pearson `r = 0.759`. |
| Hotel occupancy and bus trips | Monthly Pearson `r = 0.741` before adjustment. After controlling for arrivals, partial `r = 0.179` with nominal two-sided `p = 0.303`. This analysis found insufficient evidence for a residual linear association. |
| July and October | October averaged 3.12 million arrivals and 86.8% occupancy, compared with 3.08 million arrivals and 89.9% occupancy in July. October's occupancy was 3.1 percentage points lower. |
| Quarterly bus trips per arrival | The ratio of all public bus trips to arrivals fell 41.5%, from 9.96 in 2023 Q1 to 5.83 in 2025 Q4. |

## Limitations

The series describe citywide monthly activity and may share trends, seasonality and serial dependence. The p-value uses the conventional partial-correlation test and should be treated as nominal. Bus trip totals include residents and visitors, so the citywide ratio cannot identify how often visitors rode buses. The monthly data support descriptive associations and do not establish causality.

## Reproduce the analysis

1. Clone this repository or select **Code → Download ZIP** and extract it. The input CSV is already in the `data/` directory. Use the official links above to review its provenance.
2. Open a terminal in the repository folder. With Python 3.12 installed, run the following commands in PowerShell.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe analysis.py
```

On macOS or Linux:

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python analysis.py
```

3. Compare terminal output with the findings table and the original figures below. The original team figures are shipped as PNGs. The script reproduces the underlying numerical results and prints the partial-correlation and July–October calculations.

If you already have the original team project, run the same calculations directly from its two original CSVs, `monthly_panel_2023_01_2026_09.csv` and `demand_monthly_arrivals.csv`. Pass the path to their containing directory with `--source-directory`. For example, in PowerShell:

```powershell
.\.venv\Scripts\python.exe analysis.py --source-directory "C:\path\to\Team01\Dashboard\data"
```

## Original report figures

[Open the correlation matrix at full size](images/monthly-correlations.png).

![Pearson correlation matrix across the six monthly indicators, January 2023 to December 2025](images/monthly-correlations.png)

[Open the bus trip comparison at full size](images/bus-ridership.png).

![Monthly arrivals and bus trips scatterplot alongside the quarterly all-bus-trips-to-arrivals ratio](images/bus-ridership.png)
