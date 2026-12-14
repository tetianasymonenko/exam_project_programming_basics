# Analysis of air alerts in Kyiv dataset

**Oral exam date:** 18 December 2026 *

This project analyses air-raid alerts in Kyiv in **autumn 2026 (1 September – 30 November)**.
It answers how long alerts last, whether some hours or weekdays have more alerts than others,
and whether the hour an alert starts says anything about how long it lasts.

---

## How to run

```bash
# 1. clone the repository
git clone https://github.com/tetianasymonenko/exam_project_programming_basics
cd exam_project_programming_basics

# 2. run the whole analysis
python main.py
```

`main.py` runs everything from top to bottom and prints the answers to the terminal.
Charts are saved to `results/`, prepared tables to `data/`.

Settings are at the top of `main.py`:

| Setting | Meaning |
|---|---|
| `PATH_TO_LOCAL_FILE` | path to the downloaded JSON file, set to use the CSV already in `data/` |
| `DATE_FROM`, `DATE_TO` | period to analyse (`DATE_TO = None` means "up to the last date in the data") |
| `RUN_EXPLORE` | print an overview of the raw data |
| `MAKE_PLOTS` / `SHOW_PLOTS` | save charts / also open them in a window |

---

## Data

- **Source:** Kyiv City Open Data Portal — dataset "Air alerts" (Повітряні тривоги)
- **Link:** https://data.kyivcity.gov.ua/dataset/bb0f27d3-00e2-414a-9d6e-a8b6633f8a2a
- **File:** `data/airalerts_all.csv` (downloaded from the JSON resource, 3,027 rows,
  28 Feb 2022 – 12 Dec 2026)

**One row = one air-raid alert in the city of Kyiv**, with its start and end time.

| Column | Meaning |
|---|---|
| `uid` | alert id |
| `dateTimeStart`, `dateTimeEnd` | start and end of the alert (Kyiv local time) |
| `level` | threat level: yellow / red (filled only for recent alerts) |
| `cause` | reason: drones, missiles, ballistic missiles, massive drone attack, missiles + drones (filled only for recent alerts) |
| `CATUTTC`, `addressAdminUnitL1/L2`, `addressPostName`, `type` | region code, address and alert type — the same for every row (Kyiv, "air alert"), so they are dropped |

---

## Repository structure

| File | What it does |
|---|---|
| `main.py` | runs the whole analysis: settings → download → explore → prepare → Q1–Q5 → my questions |
| `load_data.py` | `download_data()` — downloads the JSON and saves it as CSV; friendly messages on errors |
| `data_prep.py` | `remove_constant_columns()`, `alert_duration_by_hour()`, `filter_data_by_date()`, `run_data_prep()` |
| `explore_data.py` | `explore_data()`, `df_unique_values()` — first look at the data |
| `questions.py` | `top_and_bottom()`, `count_per_category()`, `sort_calendar_categories()`, `filter_by_duration()` |
| `plots.py` | `plot_bar_chart()`, `plot_histogram()`, `plot_scatter()` — save charts to `results/` |

### How the data is prepared

1. **Drop constant columns** (region, address, type).
2. **Split every alert into clock hours** (`alert_duration_by_hour`).
   An alert from 13:40 to 15:10 becomes three rows: 13:00 → 20 min, 14:00 → 60 min, 15:00 → 10 min.
   This is needed to answer "how much of each hour is under alert".
3. **Keep the analysis period** (1 Sep – 30 Nov 2026) → `data/dates_selected_for_analysis.csv`
   (1,187 hourly rows).
4. **Group back to one row per alert** (607 alerts) with its start hour, weekday, month and
   total duration → `data/data_grouped_by_id.csv`.

---

## Answers

Period: **1 September – 30 November 2026, 91 days, 607 alerts** (about 6.7 alerts per day).

### Q1. How long do alerts last?

| Statistic | Minutes |
|---|---|
| count | 607 |
| mean | 57.1 |
| median | 31.9 |
| 25% / 75% | 14.4 / 64.7 |
| min | 0.9 |
| max | 764.1 (≈ 12.7 hours) |

A typical alert lasts about **half an hour**. The mean is almost twice the median because of a
few very long (overnight) alerts — the distribution has a long right tail
(`results/histogram_total_duration_minutes.png`).

### Q2. Longest and shortest alerts

**3 longest alerts**

| uid | Date | Start hour | Duration |
|---|---|---|---|
| 2547 | 2026-09-29 | 23 | 764.1 min (12.7 h) |
| 2791 | 2026-11-02 | 20 | 618.6 min (10.3 h) |
| 2402 | 2026-09-07 | 19 | 601.3 min (10.0 h) |

**3 shortest alerts**

| uid | Date | Start hour | Duration |
|---|---|---|---|
| 2944 | 2026-11-24 | 20 | 0.9 min |
| 2602 | 2026-10-07 | 13 | 1.5 min |
| 2450 | 2026-09-17 | 9 | 1.6 min |

All three longest alerts **started in the evening and lasted through the night**.

### Q3. How many alerts per month and weekday?

**By weekday**

| Weekday | Alerts |
|---|---|
| Monday | 72 |
| Tuesday | 83 |
| Wednesday | 87 |
| Thursday | **98** |
| Friday | 93 |
| Saturday | 88 |
| Sunday | 86 |

**By month**

| Month | Alerts |
|---|---|---|---|
| September | 191 |
| October | **224** |
| November | 192 |

Over September-November Thursdays have the highest alerts count. October had the most alerts (224).

### Q4. What share of alerts last longer than 10 minutes?

**83.9 %** (509 of 607 alerts). Only about one alert in six is a short one.

### Q5. Is the start hour related to the duration?

Spearman correlation between start hour and duration: **−0.03** — practically **no relationship**.
Alerts that start in the morning are not shorter or longer than those that start in the evening, but time cyclicity was not considered in the analysis.
(`results/scatter_hour_start_vs_total_duration_minutes.png`).


### My question 1. Are there hours when alerts are more likely? (08:00 – 21:59)

For analysis I selected timeslots between 8.00 and 22.00 so results could be appplied for logistics planning.

**Alerts active in each hour** (`count` = number of alerts that were on during that hour,
`average_count_per_day` = count ÷ 91 days):

```
    hour  count  average_count_per_day
0      8     55               0.604396
1      9     61               0.670330
2     10     52               0.571429
3     11     45               0.494505
4     12     47               0.516484
5     13     40               0.439560
6     14     37               0.406593
7     15     43               0.472527
8     16     45               0.494505
9     17     41               0.450549
10    18     44               0.483516
11    19     54               0.593407
12    20     59               0.648352
13    21     52               0.571429
```

**Share of each hour spent under alert** (minutes under alert in that hour ÷ (91 days × 60 min) × 100):

```
    hour  time_percentage_under_alert
0      8                    30.310440
1      9                    33.275641
2     10                    28.503663
3     11                    28.652015
4     12                    22.321734
5     13                    17.591880
6     14                    **15.951770**
7     15                    23.307998
8     16                    19.815324
9     17                    22.651709
10    18                    22.244200
11    19                    27.365995
12    20                    29.911172
13    21                    30.481685
```

```
H0: The distribution of alerts across hours is uniform.
Chi-square statistic: 14.525925925925927
P-value: 0.3378747692157077
```

**Alerts by hour of start:**

```
    hour_start  count
0            8     29
1            9     31
2           10     24
3           11     20
4           12     24
5           13     23
6           14     24
7           15     30
8           16     20
9           17     21
10          18     25
11          19     31
12          20     30
13          21     24

H0: The distribution of alerts across hours of start is uniform - alert can start at any hourwith equal probability.
Chi-square statistic: 8.235955056179776
P-value: 0.8278955893805596
```

**Answer:** alerts are slightly more likely to be active in the **morning (8–10)** and **evening (19–21)** but there was no statistically significant difference observed (p-values are high). Air alerts occuring in each timeslot are not indipendent events so Chi-square test result are not accurate and a better approach is needed to make a final conclusion. 


### My question 2. Are there weekdays when alerts are more likely?

`average_count_per_week` is the average number of alerts in one weekday (e.g. on an average Monday).

```
     weekday  count  average_count_per_week
0     Monday     72                5.538462
1    Tuesday     83                6.384615
2  Wednesday     87                6.692308
3   Thursday     98                7.538462
4     Friday     93                7.153846
5   Saturday     88                6.769231
6     Sunday     86                6.615385
```

**Share of each weekday spent under alert** (minutes under alert ÷ (13 days × 24 × 60 min) × 100):

```
     weekday  time_percentage_under_alert
0     Monday                    19.783476
1    Tuesday                    29.676727
2  Wednesday                    32.773593
3   Thursday                    29.789352
4     Friday                    22.438925
5   Saturday                    26.706464
6     Sunday                    23.368412
```

```
H0: Alerts are equally distributed across the seven weekdays.
Chi-square statistic: 4.606260296540364
P-value: 0.5952089286236564
```

**Answer:** Monday had the fewest alerts (5.5 per day, about 4.7 hours under alert) and Thursday the most (7.5 per day). Wednesday has the most *time* under alert (33% of 24 hours or about 8 hours). The chi-square test gives p = 0.60, so H0 cannot be rejected: the differences between weekdays are **not statistically significant** — air alert occur randomly.

---

## Conclusions

- In autumn 2026 Kyiv had on average **6.7 alerts a day**; a typical alert lasts **about 30 minutes**, and 84 % last longer than 10 minutes. Alerts took 15-33% of each selected timeslot with 15% being for 14.00-14.59.

- **As expected, air raids are not predictable:** in conducted analysis no significant difference was found in how alerts were distributed by timeslots or weekdays over the autumn months. So I should better proceed with operative situation monitoring in planning logistics around the city.  

---

## Problems and how I solved them
In this project I needed to understand how to work with a datetime category and apply additional transformations and formulas beyond the the course because datetime is a specific category.

Another challenge was to navigate in all pandas functions available and their parameters to choose appropriate solution for the code, with which AI helped, but I would like to continue practicing to gain more independence in that.

Code running errors I tackled by using print function on each step to see where things went wrong.
