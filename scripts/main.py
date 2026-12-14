"""
Runs the whole air-alert analysis from top to bottom.
Run it from the project folder (all paths are relative to it):

    python main.py

Files used:
    load_data.py     download_data
    data_prep.py     run_data_prep
    explore_data.py  explore_data
    questions.py     top_and_bottom, count_per_category, sort_calendar_categories, filter_by_duration
    plots.py         plot_bar_chart, plot_histogram, plot_scatter
"""

# ===================================================================== settings
# DOWNLOAD_URL = "https://data.kyivcity.gov.ua/dataset/bb0f27d3-00e2-414a-9d6e-a8b6633f8a2a/resource/5e4fb8a8-f0c8-4a12-885f-192d1f0dba75/download/airalerts.json"        
PATH_TO_LOCAL_FILE = "data/airalerts.json"  # if you already downloaded the data, set this to the local file path
RAW_FILE = "data/airalerts_all.csv"          # where to save the downloaded data (or where to read it from if PATH_TO_LOCAL_FILE is set)
DATE_FROM = "1 sept 2026"
DATE_TO = "30 Nov 2026"      # None = last date in the data
RUN_EXPLORE = True           # print the data overview
MAKE_PLOTS = True            # create and save charts in results/
SHOW_PLOTS = False           # also open each chart in a window (the run pauses until you close it)

import matplotlib
if not SHOW_PLOTS:
    matplotlib.use("Agg")    # draw charts to files only; plt.show() then does nothing

import warnings
warnings.filterwarnings("ignore", message=".*non-interactive.*")  # plt.show() under Agg

import pandas as pd
from scipy.stats import chisquare

from load_data import load_data
from explore_data import explore_data
from data_prep import run_data_prep
from questions import top_and_bottom, count_per_category, sort_calendar_categories, filter_by_duration
from plots import plot_bar_chart, plot_histogram, plot_scatter


def section(title):
    print("\n" + "=" * 70 + "\n" + title + "\n" + "=" * 70)


# ===================================================================== 1. download
if PATH_TO_LOCAL_FILE:
    section("Loading preliminary downloaded data")
    load_data(PATH_TO_LOCAL_FILE, output_file=RAW_FILE)


# ===================================================================== 2. explore downloaded data
if RUN_EXPLORE:
    section("Exploring data")
    df = pd.read_csv(RAW_FILE)
    explore_data(df)

# ===================================================================== 3. prepare data for analysis
# splits every alert into hourly pieces and keeps dates from DATE_FROM on
section("Preparing data")
run_data_prep(input_file=RAW_FILE, date_from=DATE_FROM, date_to=DATE_TO)

df = pd.read_csv("data/dates_selected_for_analysis.csv")   # one row per alert per hour
print(f"{len(df)} hourly rows, {df['uid'].nunique()} alerts")

# ===================================================================== 4. one row per alert

df_grouped_by_id = df.groupby(["uid"]).agg(date = ("date", "first"), month_name = ("month_name", "first"), weekday = ("weekday", "first"),
                                           hour_start = ("hour", "first"), duration_minutes = ("duration_minutes", "first"),
                                           total_duration_minutes=("total_duration_minutes", "first"),).reset_index()

df_grouped_by_id.to_csv("data/data_grouped_by_id.csv", index = False, encoding="utf-8-sig")


# ===================================================================== Q1
section("Q1. Statistics on alert duration")
print("Statistics on alerts duration (min):\n", df_grouped_by_id["total_duration_minutes"].describe())

if MAKE_PLOTS:
    plot_histogram(df_grouped_by_id, column="total_duration_minutes")


# ===================================================================== Q2
section("Q2. Longest and shortest alerts")
top_and_bottom(df_grouped_by_id, ["total_duration_minutes"])


# ===================================================================== Q3
section("Q3. Alerts per weekday and month")
df_grouped_by_weekday = count_per_category(df_grouped_by_id, ["weekday"])
df_grouped_by_month = count_per_category(df_grouped_by_id, ["month_name"])

df_grouped_by_weekday = sort_calendar_categories(df_grouped_by_weekday, sort_columns=["weekday"])
print(df_grouped_by_weekday)

df_grouped_by_month = sort_calendar_categories(df_grouped_by_month, sort_columns=["month_name"])
print(df_grouped_by_month)

if MAKE_PLOTS:
    plot_bar_chart(df_grouped_by_weekday, x_cols=["weekday"], y_col="count")
    plot_bar_chart(df_grouped_by_month, x_cols=["month_name"], y_col="count")


# ===================================================================== Q4
section("Q4. Alerts longer than 10 minutes")
df_long_alerts = filter_by_duration(df_grouped_by_id, duration_column="total_duration_minutes", min_duration=10)


# ===================================================================== Q5
section("Q5. Start hour vs duration")
correlation = df_grouped_by_id["hour_start"].corr(df_grouped_by_id["total_duration_minutes"], method="spearman")
print(f"Correlation between hour of alert start and alert duration: {correlation}")

if MAKE_PLOTS:
    plot_scatter(df_grouped_by_id, x_col="hour_start", y_col="total_duration_minutes")


# ===================================================================== my question 1
section("My question 1. Are there time slots when alerts are more likely?")

# focusing on alerts that occur between 8 AM and 10 PM
df_filtered = df[df["hour"].between(8, 21)]

# number of alerts by hour and average number per day
df_grouped_by_hour = count_per_category(df_filtered, ["hour"]).sort_values(by="hour").reset_index(drop=True)

dates = pd.to_datetime(df["date"])
days_count = (dates.max() - dates.min()).days + 1

df_grouped_by_hour["average_count_per_day"] = df_grouped_by_hour["count"] / days_count
print(df_grouped_by_hour)

if MAKE_PLOTS:
    plot_bar_chart(df_grouped_by_hour, x_cols=["hour"], y_col="average_count_per_day",
                   title="Average Alerts per Day by Hour (8 AM - 10 PM)")

# total duration of alerts per hour and % of time spent under alerts
alert_minutes = df_filtered.groupby("hour")["duration_minutes"].sum()
time_percentage_under_alert = (alert_minutes / (days_count * 60) * 100).reset_index(name="time_percentage_under_alert")
print(time_percentage_under_alert)

if MAKE_PLOTS:
    plot_bar_chart(time_percentage_under_alert, x_cols=["hour"], y_col="time_percentage_under_alert",
                   title="Time Spent Under Alerts per Hour (8 AM - 10 PM)")

# Chi-square test: are alerts spread evenly across hours?
observed = df_grouped_by_hour["count"].values
chi2, p_value = chisquare(observed)
print("H0: The distribution of alerts across hours is uniform.")
print("Chi-square statistic:", chi2)
print("P-value:", p_value)

# same by hour of start
df_grouped_by_hour_start = count_per_category(df_grouped_by_id[df_grouped_by_id["hour_start"].between(8, 21)], ["hour_start"])\
    .sort_values(by="hour_start").reset_index(drop=True)
print(df_grouped_by_hour_start)

if MAKE_PLOTS:
    plot_bar_chart(df_grouped_by_hour_start, x_cols=["hour_start"], y_col="count",
                   title="Alerts per Hour of Start (8 AM - 10 PM)")

# as written it repeats the test above.
observed = df_grouped_by_hour_start["count"].values
chi2, p_value = chisquare(observed)
print("H0: The distribution of alerts across hours of start is uniform - alert can start at any hour with equal probability.")
print("Chi-square statistic:", chi2)
print("P-value:", p_value)


# ===================================================================== my question 2
section("My question 2. Are there weekdays when alerts are more likely?")

# count alerts per weekday, in calendar order
df_grouped_by_weekday = count_per_category(df_grouped_by_id, ["weekday"])
df_grouped_by_weekday = sort_calendar_categories(df_grouped_by_weekday, sort_columns=["weekday"])

# average number of alerts per weekday per observed week
weeks_count = days_count / 7
df_grouped_by_weekday["average_count_per_week"] = df_grouped_by_weekday["count"] / weeks_count
print(df_grouped_by_weekday)

if MAKE_PLOTS:
    plot_bar_chart(df_grouped_by_weekday, x_cols=["weekday"], y_col="average_count_per_week",
                   title="Average Alert Occurrences per Week by Weekday")

# total duration of alerts per weekday and % of time spent under alerts (for all alerts)
alert_minutes_weekday = df.groupby("weekday")["duration_minutes"].sum()
time_percentage_under_alert_weekday = (alert_minutes_weekday / (weeks_count * 24 * 60) * 100).reset_index(name="time_percentage_under_alert")
time_percentage_under_alert_weekday = sort_calendar_categories(time_percentage_under_alert_weekday, sort_columns=["weekday"])

print(time_percentage_under_alert_weekday)

if MAKE_PLOTS:
    plot_bar_chart(time_percentage_under_alert_weekday, x_cols=["weekday"], y_col="time_percentage_under_alert",
                   title="Time Spent Under Alerts by Weekday")

# Chi-square test: are alerts spread evenly across weekdays?
observed = df_grouped_by_weekday["count"].values
chi2, p_value = chisquare(observed)
print("H0: Alerts are equally distributed across the seven weekdays.")
print("Chi-square statistic:", chi2)
print("P-value:", p_value)


print("\nDone. Charts are in results/, prepared data in data/.")
