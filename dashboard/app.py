import streamlit as st
import pandas as pd
import plotly.express as px

from src.database import get_engine

from dashboard.queries import (
    get_pipeline_runs,
    get_quality_metrics,
    get_pipeline_summary,
)

# TODO 1:
# Configure the Streamlit page.
# Page title: PipelineGuard AI
# Layout: wide
st.set_page_config(
    page_title="PipelineGuard AI",
    layout="wide"
)
# TODO 2:
# Display the dashboard title and caption.
st.title("PipelineGuard AI")
st.caption("Dashboard for monitoring pipeline executions and quality metrics.")

# TODO 3:
# Create the database engine.
engine = get_engine()

# TODO 4:
# Retrieve the pipeline summary.
try:
    summary = get_pipeline_summary(engine)
    runs_df = get_pipeline_runs(engine)
    quality_df = get_quality_metrics(engine)
finally:
    engine.dispose()


# TODO 5:
# Create three columns for the first KPI row.
# Display:
# - Total executions
# - Success rate
# - Failed executions

col1, col2, col3 = st.columns(3)
col1.metric("Total Executions", summary["total_runs"])
col2.metric("Success Rate", f"{summary['success_rate']:.2f}%")
col3.metric("Failed Executions", summary["failed_runs"])
# TODO 6:
# Create three columns for the second KPI row.
# Display:
# - Average duration
# - Quality pass rate
# - Average removal rate
col4, col5, col6 = st.columns(3)
col4.metric("Average Duration", f"{summary['average_duration']:.2f} s")
col5.metric("Quality Pass Rate", f"{summary['quality_pass_rate']:.2f}%")
col6.metric("Average Removal Rate", f"{summary['average_removal_rate']:.2f}%")

# TODO 7:
# Add a horizontal divider.
st.divider()

st.subheader("Pipeline Execution Analytics")
if runs_df.empty:
    st.info("No pipeline execution data available.")
else:
    # TODO 1:
    # Create two columns for the charts.
    chart_col1, chart_col2 = st.columns(2)
    # TODO 2:
    # Count the number of executions for each status.
    # Store the result in status_counts.
status_counts = (
    runs_df["status"]
    .value_counts()
    .reset_index()
)

status_counts.columns = ["status", "count"]
# TODO 3:
# Create a Plotly donut chart.
# Display SUCCESS, FAILED and RUNNING.
fig_status = px.pie(
    status_counts,
    names="status",
    values="count",
    hole=0.5,
    title="Execution Status Distribution"
)
status_colors = {
    "SUCCESS": "#22c55e",
    "FAILED": "#ef4444",
    "RUNNING": "#f59e0b"
}
fig_status = px.pie(
    status_counts,
    names="status",
    values="count",
    color="status",
    color_discrete_map=status_colors,
    hole=0.5,
    title="Execution Status Distribution"
)
# TODO 4:
# Sort runs_df by started_at in ascending order.
sorted_runs = runs_df.sort_values("started_at")

# TODO 5:
# Create a bar chart showing execution duration.
# X-axis: started_at
# Y-axis: duration_seconds
# Color: status

fig_duration = px.bar(
    sorted_runs,
    x="started_at",
    y="duration_seconds",
    color="status",
    color_discrete_map=status_colors,
    title="Execution Duration Over Time"
)

# TODO 6:
# Display both charts in their respective columns.

chart_col1.plotly_chart(
    fig_status,
    width="stretch"
)
chart_col2.plotly_chart(
    fig_duration,
    width="stretch"
)
# TODO 7:
# Add a horizontal divider.
st.divider()

st.subheader("Data Quality Analytics")
if quality_df.empty:
    st.info("No data quality records available.")

# TODO 1:
# Create a color mapping for PASS and FAIL.
quality_colors = {
    "PASS": "#22c55e",
    "FAIL": "#ef4444"
}

# TODO 2:
# Sort quality_df by started_at in ascending order.
sorted_quality = quality_df.sort_values("started_at").copy()
sorted_quality["removal_rate_pct"] = (
    sorted_quality["removal_rate"] * 100
)
# TODO 3:
# Calculate the removal rate as a percentage.
# Create a new column called removal_rate_pct.
# TODO 4:
# Count PASS and FAIL quality records.
quality_counts = (
    sorted_quality["quality_status"]
    .value_counts()
    .reset_index()
)
quality_counts.columns = ["status", "count"]

# TODO 5:
# Create a donut chart showing quality status.
fig_quality = px.pie(
    quality_counts,
    names="status",
    values="count",
    color="status",
    color_discrete_map=quality_colors,
    hole=0.5,
    title="Data Quality Status Distribution"
)

# TODO 6:
# Create a line chart showing removal rate over time.
# X-axis: started_at
# Y-axis: removal_rate_pct
# TODO 7:
# Add a horizontal threshold line at 10%.
fig_removal_rate = px.line(
    sorted_quality,
    x="started_at",
    y="removal_rate_pct",
    title="Removal Rate Over Time"
)
fig_removal_rate.add_hline(
    y=10, 
    line_dash="dash", 
    line_color="red",
    annotation_text="Normal Threshold: 10%")

# TODO 8:
# Display both charts side by side.
fig_records = px.bar(
    sorted_quality,
    x="started_at",
    y=["raw_count", "clean_count"],
    barmode="group",
    title="Raw vs Cleaned Records"
)
# TODO 9:
# Create a grouped bar chart comparing
# raw_count and clean_count.
# TODO 10:
# Display the bar chart and add a divider.
display_col1, display_col2 = st.columns(2)

display_col1.plotly_chart(
    fig_quality,
    width="stretch"
)

display_col2.plotly_chart(
    fig_removal_rate,
    width="stretch"
)

st.plotly_chart(
    fig_records,
    width="stretch"
)

st.divider()

st.subheader("Pipeline Execution History")
if runs_df.empty:
    st.info("No pipeline execution data available.")
else:
# TODO 1: Sort executions.
    sorted_runs = runs_df.sort_values(
    "started_at",
    ascending=False
).copy()

# TODO 2 and 3: Select and display columns.
st.dataframe(
    sorted_runs[[
        "run_id",
        "pipeline_name",
        "started_at",
        "finished_at",
        "status",
        "duration_seconds"
    ]],
    width="stretch",
    hide_index=True
)

st.divider()

st.subheader("Failed Execution History")

# TODO 4: Filter failed executions.
failed_df = sorted_runs[
    sorted_runs["status"] == "FAILED"
].copy()

# TODO 5: Handle empty data.
if failed_df.empty:
    st.success("No failed executions detected.")

else:
    # TODO 6: Display warning.
    st.warning(
        f"Number of failed executions: {len(failed_df)}"
    )

    # TODO 7 and 8: Display failed executions.
    st.dataframe(
        failed_df[[
            "run_id",
            "started_at",
            "duration_seconds",
            "error_message"
        ]],
        width="stretch",
        hide_index=True
    )

st.divider()