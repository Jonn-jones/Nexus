import streamlit as st
import pandas as pd
import plotly.express as px

from datetime import datetime
from pathlib import Path


# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Laboratory Sample Tracker",
    page_icon="🧪",
    layout="wide"
)


# ==========================================
# 2. FILE PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

SAMPLES_FILE = BASE_DIR / "data" / "raw" / "samples.csv"
MOVEMENTS_FILE = BASE_DIR / "data" / "raw" / "sample_movements.csv"


# ==========================================
# 3. LOAD DATA
# ==========================================

def load_data():

    samples = pd.read_csv(SAMPLES_FILE)
    movements = pd.read_csv(MOVEMENTS_FILE)

    if "completed_at" not in samples.columns:
        samples["completed_at"] = ""

    return samples, movements


# ==========================================
# 4. SAVE DATA
# ==========================================

def save_samples(samples):

    samples.to_csv(
        SAMPLES_FILE,
        index=False
    )


def save_movements(movements):

    movements.to_csv(
        MOVEMENTS_FILE,
        index=False
    )


# ==========================================
# 5. LOAD APPLICATION DATA
# ==========================================

try:

    samples, movements = load_data()

except FileNotFoundError:

    st.error(
        "Could not find the sample data files. "
        "Check that data/raw/samples.csv and "
        "data/raw/sample_movements.csv exist."
    )

    st.stop()


# ==========================================
# 6. DASHBOARD HEADER
# ==========================================

st.title("🧪 Laboratory Sample Tracker")

st.caption(
    "Monitor laboratory samples, department movements, "
    "sample status and turnaround time."
)

st.divider()


# ==========================================
# 7. DASHBOARD METRICS
# ==========================================

total_samples = len(samples)

processing_count = (
    samples["final_status"] == "In Progress"
).sum()

completed_count = (
    samples["final_status"] == "Completed"
).sum()

pending_count = (
    samples["final_status"] == "Pending"
).sum()


col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Samples", total_samples)
col2.metric("Processing", processing_count)
col3.metric("Completed", completed_count)
col4.metric("Pending", pending_count)

st.divider()


# ==========================================
# 8. DASHBOARD TABS
# ==========================================

tab1, tab2, tab3, tab4 = st.tabs([
    "Register Sample",
    "Record Movement",
    "Update Status",
    "Monitor Samples"
])


# ==========================================
# TAB 1: REGISTER SAMPLE
# ==========================================

with tab1:

    st.subheader("Register New Laboratory Sample")

    with st.form("register_sample_form"):

        sample_id = st.text_input("Sample ID")

        sample_type = st.selectbox(
            "Sample Type",
            ["Blood", "Urine", "Stool", "Other"]
        )

        priority = st.selectbox(
            "Priority",
            ["Normal", "High", "Urgent"]
        )

        expected_minutes = st.number_input(
            "Expected Turnaround Time (Minutes)",
            min_value=1,
            value=120
        )

        submitted = st.form_submit_button("Register Sample")

        if submitted:

            sample_id = sample_id.strip()

            if not sample_id:

                st.error("Please enter a Sample ID.")

            elif sample_id in samples["sample_id"].astype(str).values:

                st.error("This Sample ID already exists.")

            else:

                new_sample = {
                    "sample_id": sample_id,
                    "sample_type": sample_type,
                    "received_at": datetime.now().isoformat(
                        timespec="seconds"
                    ),
                    "priority": priority,
                    "expected_turnaround_minutes": expected_minutes,
                    "final_status": "In Progress",
                    "completed_at": ""
                }

                samples = pd.concat(
                    [
                        samples,
                        pd.DataFrame([new_sample])
                    ],
                    ignore_index=True
                )

                save_samples(samples)

                st.success("Sample registered successfully!")


# ==========================================
# TAB 2: RECORD SAMPLE MOVEMENT
# ==========================================

with tab2:

    st.subheader("Record Sample Department Movement")

    if not samples.empty:

        selected_sample = st.selectbox(
            "Select Sample",
            samples["sample_id"].astype(str).tolist(),
            key="movement_sample"
        )

        department = st.selectbox(
            "Destination Department",
            [
                "Reception",
                "Hematology",
                "Biochemistry",
                "Microbiology",
                "Immunology",
                "Results"
            ]
        )

        if st.button("Record Movement"):

            sample_status = samples.loc[
                samples["sample_id"].astype(str) == selected_sample,
                "final_status"
            ].iloc[0]

            if sample_status in ["Completed", "Rejected"]:

                st.error("This sample is already closed.")

            else:

                active = movements[
                    (
                        movements["sample_id"].astype(str)
                        == selected_sample
                    )
                    &
                    (
                        movements["departed_at"].isna()
                        |
                        (
                            movements["departed_at"]
                            .astype(str)
                            .str.strip() == ""
                        )
                    )
                ]

                current_time = datetime.now().isoformat(
                    timespec="seconds"
                )

                # Complete previous movement
                if not active.empty:

                    movements.loc[
                        active.index[-1],
                        "departed_at"
                    ] = current_time

                    movements.loc[
                        active.index[-1],
                        "status"
                    ] = "Completed"

                # Create new movement
                new_movement = {
                    "movement_id": str(len(movements) + 1),
                    "sample_id": selected_sample,
                    "department": department,
                    "arrived_at": current_time,
                    "departed_at": "",
                    "status": "Processing",
                    "notes": ""
                }

                movements = pd.concat(
                    [
                        movements,
                        pd.DataFrame([new_movement])
                    ],
                    ignore_index=True
                )

                save_movements(movements)

                st.success(
                    f"Movement recorded: {department}"
                )

    else:

        st.info(
            "Register a sample before recording movements."
        )


# ==========================================
# TAB 3: UPDATE SAMPLE STATUS
# ==========================================

with tab3:

    st.subheader("Update Sample Status")

    if not samples.empty:

        selected = st.selectbox(
            "Choose Sample",
            samples["sample_id"].astype(str).tolist(),
            key="status_sample"
        )

        new_status = st.selectbox(
            "New Status",
            [
                "In Progress",
                "Pending",
                "Completed",
                "Rejected"
            ]
        )

        if st.button("Update Status"):

            sample_index = samples[
                samples["sample_id"].astype(str) == selected
            ].index

            current_status = samples.loc[
                sample_index[0],
                "final_status"
            ]

            if new_status == "Completed":

                if current_status != "Completed":

                    samples.loc[
                        sample_index,
                        "completed_at"
                    ] = datetime.now().isoformat(
                        timespec="seconds"
                    )

            else:

                samples.loc[
                    sample_index,
                    "completed_at"
                ] = ""

            samples.loc[
                sample_index,
                "final_status"
            ] = new_status

            save_samples(samples)

            st.success(
                "Sample status updated successfully!"
            )

    else:

        st.info("No samples available.")


# ==========================================
# TAB 4: MONITOR SAMPLES
# ==========================================

with tab4:

    st.subheader("Sample Monitoring Dashboard")

    if not samples.empty:

        # ==================================
        # PREPARE SAMPLE DATA
        # ==================================

        display = samples.copy()

        display["received_at"] = pd.to_datetime(
            display["received_at"],
            errors="coerce"
        )

        display["completed_at"] = pd.to_datetime(
            display["completed_at"],
            errors="coerce"
        )

        display["expected_turnaround_minutes"] = pd.to_numeric(
            display["expected_turnaround_minutes"],
            errors="coerce"
        )

        now = pd.Timestamp.now()

        display["end_time"] = (
            display["completed_at"].fillna(now)
        )

        display["turnaround_minutes"] = (
            display["end_time"] - display["received_at"]
        ).dt.total_seconds() / 60

        completed_samples = display[
            (display["final_status"] == "Completed")
            & display["completed_at"].notna()
        ].copy()


        # ==================================
        # SAMPLE SEARCH AND FILTERS
        # ==================================

        st.divider()

        st.subheader("Search and Filter Samples")

        filter_col1, filter_col2, filter_col3 = st.columns(3)

        with filter_col1:

            search_id = st.text_input("Search Sample ID")

        with filter_col2:

            status_options = (
                display["final_status"]
                .dropna()
                .unique()
                .tolist()
            )

            status_filter = st.selectbox(
                "Filter by Status",
                ["All"] + status_options
            )

        with filter_col3:

            priority_options = (
                display["priority"]
                .dropna()
                .unique()
                .tolist()
            )

            priority_filter = st.selectbox(
                "Filter by Priority",
                ["All"] + priority_options
            )

        filtered_samples = display.copy()

        if search_id:

            filtered_samples = filtered_samples[
                filtered_samples["sample_id"]
                .astype(str)
                .str.contains(
                    search_id,
                    case=False,
                    na=False
                )
            ]

        if status_filter != "All":

            filtered_samples = filtered_samples[
                filtered_samples["final_status"] == status_filter
            ]

        if priority_filter != "All":

            filtered_samples = filtered_samples[
                filtered_samples["priority"] == priority_filter
            ]

        st.dataframe(
            filtered_samples,
            use_container_width=True
        )


        # ==================================
        # TURNAROUND TIME PERFORMANCE
        # ==================================

        st.divider()

        st.subheader("⏱️ Turnaround Time Performance")

        tat1, tat2, tat3 = st.columns(3)

        if not completed_samples.empty:

            average_tat = completed_samples[
                "turnaround_minutes"
            ].mean()

            longest_tat = completed_samples[
                "turnaround_minutes"
            ].max()

            tat1.metric("Average TAT", f"{average_tat:.1f} min")
            tat2.metric("Longest TAT", f"{longest_tat:.1f} min")
            tat3.metric("Completed Samples", len(completed_samples))

        else:

            tat1.metric("Average TAT", "N/A")
            tat2.metric("Longest TAT", "N/A")
            tat3.metric("Completed Samples", 0)

            st.info(
                "Complete a sample to view actual turnaround-time statistics."
            )


        # ==================================
        # INDIVIDUAL SAMPLE TAT
        # ==================================

        st.subheader("Individual Sample Turnaround Time")

        display["TAT Status"] = display.apply(
            lambda row: (
                "Rejected"
                if row["final_status"] == "Rejected"
                else (
                    "Within Target"
                    if pd.notna(row["turnaround_minutes"])
                    and pd.notna(row["expected_turnaround_minutes"])
                    and row["turnaround_minutes"]
                    <= row["expected_turnaround_minutes"]
                    else "Exceeded Target"
                )
            ),
            axis=1
        )

        tat_columns = [
            "sample_id",
            "received_at",
            "completed_at",
            "turnaround_minutes",
            "expected_turnaround_minutes",
            "TAT Status",
            "final_status"
        ]

        st.dataframe(
            display[tat_columns].rename(
                columns={
                    "sample_id": "Sample ID",
                    "received_at": "Received At",
                    "completed_at": "Completed At",
                    "turnaround_minutes": "Elapsed / Actual TAT (Minutes)",
                    "expected_turnaround_minutes": "Expected TAT (Minutes)",
                    "final_status": "Final Status"
                }
            ),
            use_container_width=True
        )


        # ==================================
        # OVERALL SAMPLE PERFORMANCE
        # ==================================

        st.divider()

        st.subheader("Overall Sample Performance")

        display["elapsed_minutes"] = (
            now - display["received_at"]
        ).dt.total_seconds() / 60

        display["delay"] = display.apply(
            lambda row: (
                "Delayed"
                if pd.notna(row["elapsed_minutes"])
                and pd.notna(row["expected_turnaround_minutes"])
                and row["elapsed_minutes"]
                > row["expected_turnaround_minutes"]
                and row["final_status"] not in [
                    "Completed",
                    "Rejected"
                ]
                else "On Time"
            ),
            axis=1
        )

        st.dataframe(
            display[
                [
                    "sample_id",
                    "sample_type",
                    "priority",
                    "final_status",
                    "elapsed_minutes",
                    "delay"
                ]
            ],
            use_container_width=True
        )

        delayed = display[
            display["delay"] == "Delayed"
        ]

        if not delayed.empty:

            st.warning(
                f"{len(delayed)} sample(s) have exceeded "
                "their expected turnaround time."
            )

            st.dataframe(
                delayed[
                    [
                        "sample_id",
                        "sample_type",
                        "priority",
                        "elapsed_minutes",
                        "expected_turnaround_minutes"
                    ]
                ],
                use_container_width=True
            )

        else:

            st.success("No delayed samples detected.")


        # ==================================
        # INTERACTIVE SAMPLE ANALYTICS
        # ==================================

        st.divider()

        st.subheader("📊 Sample Analytics")

        chart_col1, chart_col2 = st.columns(2)

        with chart_col1:

            st.write("Samples by Status")

            status_data = (
                samples["final_status"]
                .value_counts()
                .reset_index()
            )

            status_data.columns = ["Status", "Count"]

            fig_status = px.pie(
                status_data,
                names="Status",
                values="Count",
                title="Sample Status Distribution",
                hole=0.4
            )

            st.plotly_chart(
                fig_status,
                use_container_width=True
            )

        with chart_col2:

            st.write("Samples by Type")

            type_data = (
                samples["sample_type"]
                .value_counts()
                .reset_index()
            )

            type_data.columns = ["Sample Type", "Count"]

            fig_type = px.pie(
                type_data,
                names="Sample Type",
                values="Count",
                title="Sample Type Distribution",
                hole=0.4
            )

            st.plotly_chart(
                fig_type,
                use_container_width=True
            )


        # ==================================
        # TURNAROUND TIME TRENDS
        # ==================================

        st.divider()

        st.subheader("📈 Turnaround Time Trends")

        if not completed_samples.empty:

            trend_data = completed_samples.copy()

            trend_data["completion_date"] = (
                trend_data["completed_at"].dt.date
            )

            trend_data = (
                trend_data.groupby("completion_date")[
                    "turnaround_minutes"
                ]
                .mean()
                .reset_index()
            )

            fig_trend = px.line(
                trend_data,
                x="completion_date",
                y="turnaround_minutes",
                markers=True,
                title="Average Daily Turnaround Time",
                labels={
                    "completion_date": "Completion Date",
                    "turnaround_minutes": "Average TAT (Minutes)"
                }
            )

            st.plotly_chart(
                fig_trend,
                use_container_width=True
            )

        else:

            st.info(
                "Complete samples to generate turnaround-time trends."
            )


        # ==================================
        # DEPARTMENT TIME MONITORING
        # ==================================

        st.divider()

        st.subheader("Department Time Monitoring")

        if not movements.empty:

            movement_display = movements.copy()

            movement_display["arrived_at"] = pd.to_datetime(
                movement_display["arrived_at"],
                errors="coerce"
            )

            movement_display["departed_at"] = pd.to_datetime(
                movement_display["departed_at"],
                errors="coerce"
            )

            movement_display["end_time"] = (
                movement_display["departed_at"].fillna(now)
            )

            movement_display["time_spent_minutes"] = (
                movement_display["end_time"]
                - movement_display["arrived_at"]
            ).dt.total_seconds() / 60

            st.write("Department Movement History")

            st.dataframe(
                movement_display[
                    [
                        "sample_id",
                        "department",
                        "arrived_at",
                        "departed_at",
                        "status",
                        "time_spent_minutes"
                    ]
                ],
                use_container_width=True
            )

            # Department movement counts

            st.divider()

            st.subheader("Department Movement Counts")

            department_counts = (
                movements["department"]
                .value_counts()
                .reset_index()
            )

            department_counts.columns = [
                "Department",
                "Number of Movements"
            ]

            st.bar_chart(
                department_counts.set_index("Department")
            )

            # Department performance

            st.divider()

            st.subheader("Department Performance")

            department_data = (
                movement_display.dropna(
                    subset=["time_spent_minutes"]
                )
                .groupby("department")["time_spent_minutes"]
                .mean()
                .reset_index()
            )

            department_data.columns = [
                "Department",
                "Average Time (Minutes)"
            ]

            if not department_data.empty:

                fig_department = px.bar(
                    department_data,
                    x="Department",
                    y="Average Time (Minutes)",
                    title="Average Time Spent per Department",
                    text_auto=".1f"
                )

                st.plotly_chart(
                    fig_department,
                    use_container_width=True
                )

            else:

                st.info(
                    "Department timing data is not available yet."
                )

        else:

            st.info(
                "No department movements recorded yet."
            )


        # ==================================
        # SAMPLE MOVEMENT TIMELINE
        # ==================================

        st.divider()

        st.subheader("🛣️ Sample Movement Timeline")

        if not movements.empty:

            timeline_sample = st.selectbox(
                "Select Sample to View Journey",
                samples["sample_id"].astype(str).tolist(),
                key="timeline_sample"
            )

            timeline_data = movements[
                movements["sample_id"].astype(str)
                == timeline_sample
            ].copy()

            if not timeline_data.empty:

                timeline_data["arrived_at"] = pd.to_datetime(
                    timeline_data["arrived_at"],
                    errors="coerce"
                )

                timeline_data["departed_at"] = pd.to_datetime(
                    timeline_data["departed_at"],
                    errors="coerce"
                )

                timeline_data["end_time"] = (
                    timeline_data["departed_at"].fillna(
                        pd.Timestamp.now()
                    )
                )

                timeline_data["time_spent_minutes"] = (
                    timeline_data["end_time"]
                    - timeline_data["arrived_at"]
                ).dt.total_seconds() / 60

                timeline_data = timeline_data.sort_values(
                    "arrived_at"
                )

                for _, movement in timeline_data.iterrows():

                    st.markdown(
                        f"### 📍 {movement['department']}"
                    )

                    st.write(
                        f"**Arrival:** {movement['arrived_at']}"
                    )

                    if pd.notna(movement["departed_at"]):

                        st.write(
                            f"**Departure:** {movement['departed_at']}"
                        )

                    else:

                        st.info(
                            "Currently processing in this department."
                        )

                    if pd.notna(movement["time_spent_minutes"]):

                        st.write(
                            f"**Time spent:** "
                            f"{movement['time_spent_minutes']:.1f} minutes"
                        )

                    st.divider()

            else:

                st.info(
                    "No movement history found for this sample."
                )

        else:

            st.info(
                "Record sample movements to view the timeline."
            )


        # ==================================
        # DOWNLOADABLE REPORTS
        # ==================================

        st.divider()

        st.subheader("📥 Download Reports")

        report_col1, report_col2, report_col3 = st.columns(3)

        with report_col1:

            st.download_button(
                label="📄 Download Sample Report",
                data=filtered_samples.to_csv(
                    index=False
                ).encode("utf-8"),
                file_name="sample_report.csv",
                mime="text/csv"
            )

        with report_col2:

            if not movements.empty:

                st.download_button(
                    label="📋 Download Movement Report",
                    data=movement_display.to_csv(
                        index=False
                    ).encode("utf-8"),
                    file_name="department_movement_report.csv",
                    mime="text/csv"
                )

            else:

                st.info("No movement records available.")

        with report_col3:

            st.download_button(
                label="⚠️ Download Delayed Samples",
                data=delayed.to_csv(
                    index=False
                ).encode("utf-8"),
                file_name="delayed_samples_report.csv",
                mime="text/csv"
            )


    else:

        # ==================================
        # EMPTY DASHBOARD
        # ==================================

        st.info(
            "No samples registered yet. "
            "Register your first sample to view monitoring and analytics."
        )

        st.subheader("📊 Sample Analytics")

        st.write(
            "Your sample charts and turnaround-time analytics "
            "will appear here after registering samples."
        )