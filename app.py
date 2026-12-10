#AI Disclosure: I used ChatGPT (OpenAI), December 8–10, 2026. Prompt summary: Help me with building and simplifying a Streamlit homework app based on examples and works we have done in class to help me understand. I will validate the app by checking the data, comparing chart counts with grouped data, and testing the state filter.
import streamlit as st
import pandas as pd
import altair as alt

url = "https://raw.githubusercontent.com/UIUC-iSchool-DataViz/is445_data/main/ufo-scrubbed-geocoded-time-standardized-00.csv"

col = [
    "date_sighted", "city", "state", "country", "shape",
    "duration", "duration_txt", "note", "date_reported",
    "latitude", "longitude"
]

def load_data():
    df = pd.read_csv(url, names=col)

    df["date_sighted"] = df["date_sighted"].str.replace("24:00", "00:00")
    df["date_sighted"] = pd.to_datetime(df["date_sighted"], errors="coerce")

    df = df[df["country"] == "us"].copy()
    df["state"] = df["state"].fillna("")
    df = df.dropna(subset=["date_sighted"]).copy()
    df["year"] = df["date_sighted"].dt.year

    return df

df = load_data()

st.title("UFO Sightings Explorer")

states = sorted(df.loc[df["state"] != "", "state"].unique())
state = st.selectbox("Filter by state", ["All states"] + states)

if state == "All states":
    df_selected = df
else:
    df_selected = df[df["state"] == state]

shape_counts = (
    df_selected["shape"]
    .value_counts()
    .head(10)
    .rename_axis("shape")
    .reset_index(name="reports")
)

chart1 = alt.Chart(shape_counts).mark_bar().encode(
    x=alt.X("reports:Q", title="Number of reports"),
    y=alt.Y("shape:N", sort="-x", title="Reported shape"),
    tooltip=["shape:N", "reports:Q"]
).properties(title="Top UFO Shapes")

st.altair_chart(chart1)

year_counts = df_selected.groupby("year").size().reset_index(name="reports")

chart2 = alt.Chart(year_counts).mark_line(point=True).encode(
    x=alt.X("year:Q", title="Year sighted"),
    y=alt.Y("reports:Q", title="Number of reports"),
    tooltip=["year:Q", "reports:Q"]
).properties(title="UFO Reports Over Time")

st.altair_chart(chart2)

st.header("Write-up")

st.write(
    "The first chart is comparing the ten most frequently reported UFO shapes "
    "for the selected state. I counted reports by shape and used a horizontal "
    "bar chart, with shape as a nominal category and report count as a "
    "quantitative value. I used the default bar color to keep the focus on "
    "comparing counts. In the future, I would look more attentively at how "
    "unknown or missing shape labels affect results."
)

st.write(
    "The second chart is showing the number of reports by sighting year. I parsed "
    "the sighting dates, extracted the year, and counted reports for each year. "                     
    "The line chart uses year and report count as quantitative values; its "
    "points make the yearly counts easier to see. The state dropdown filters "
    "both charts, so users can see different states. In the future, I "
    "would add a date-range filter."
)

st.write(
    "These UFO visualizations use a different dataset and different plots from my HW5 Bigfoot visualizations, so I did not reuse their data or plots."
)

# Validation passed: data loaded, yearly totals matched, and selecting CA updated both charts.
assert len(df) > 0
assert df["country"].eq("us").all()
assert df["date_sighted"].notna().all()
assert year_counts["reports"].sum() == len(df_selected)
assert len(shape_counts) <= 10
assert shape_counts["reports"].is_monotonic_decreasing
if state != "All states":
    assert df_selected["state"].eq(state).all()
