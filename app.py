
import streamlit as st
import pandas as pd
import sqlite3
import matplotlib.pyplot as plt
from pathlib import Path
import universal_data_engine_restored as ude
from generic_dashboard import render_generic_dashboard

# PAGE CONFIGURATION
st.set_page_config(
    page_title="AI IT Operations Intelligence",
    page_icon="💻",
    layout="wide",
    initial_sidebar_state="expanded"
)

# GLOBAL DATASET
if 'global_dataset' not in st.session_state:
    project_folder = Path(__file__).resolve().parent
    csv_path = project_folder / 'FINAL_IT_Operations_Dataset.csv'
    db_path = project_folder / 'IT_Operations.db'

    if csv_path.exists():
        st.session_state.global_dataset = pd.read_csv(csv_path)
        st.session_state.global_dataset_name = csv_path.name

    elif db_path.exists():
        try:
            with sqlite3.connect(str(db_path)) as connection:
                data = pd.read_sql_query(
                    'SELECT * FROM IT_Operations',
                    connection
                )

            if data.empty:
                st.error('IT_Operations database table is empty.')
                st.stop()

            st.session_state.global_dataset = data
            st.session_state.global_dataset_name = 'IT_Operations.db - IT_Operations'

        except Exception as error:
            st.error(f'Database Loading Error: {error}')
            st.stop()

    else:
        st.error('Default CSV and SQLite database were not found.')
        st.stop()

df = st.session_state.global_dataset.copy()

# DATA PREPARATION
numeric_columns = df.select_dtypes(include="number").columns.tolist()
is_it_dataset = all(
    col in df.columns for col in
    ["Team", "Ticket_ID", "Resolution_Hours", "Satisfaction_Score", "Priority"]
)

total_tickets = len(df)
avg_resolution = (
    df["Resolution_Hours"].mean()
    if "Resolution_Hours" in df.columns
    and pd.api.types.is_numeric_dtype(df["Resolution_Hours"])
    else 0
)
avg_satisfaction = (
    df["Satisfaction_Score"].mean()
    if "Satisfaction_Score" in df.columns
    and pd.api.types.is_numeric_dtype(df["Satisfaction_Score"])
    else 0
)
unusual_count = (
    (df["Anomaly_Status"] == "Unusual").sum()
    if "Anomaly_Status" in df.columns else 0
)
reopened_count = (
    int((df["Reopen_Count"] > 0).sum())
    if "Reopen_Count" in df.columns
    and pd.api.types.is_numeric_dtype(df["Reopen_Count"])
    else 0
)

if is_it_dataset:
    team_data = df.groupby("Team").agg(
        Total_Tickets=("Ticket_ID", "count"),
        Average_Resolution=("Resolution_Hours", "mean"),
        Satisfaction=("Satisfaction_Score", "mean")
    ).round(2).reset_index()
    priority_data = df.groupby("Priority")["Resolution_Hours"].mean().round(2)
else:
    team_data = pd.DataFrame()
    priority_data = pd.Series(dtype="float64")

# CUSTOM CSS
st.markdown("""
<style>

.stApp {
    background: #090D1F;
    color: #F4F0FF;
}

[data-testid="stHeader"] {
    background: transparent;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg,#17132F,#25163D);
    border-right: 1px solid #49336B;
}

h1 {
    color: #D7B8FF !important;
    font-weight: 800 !important;
}

h2, h3 {
    color: #C9A5FF !important;
}

p, label, span {
    color: #E5DDF5;
}

div[data-testid="stMetric"] {
    background: linear-gradient(135deg,#211A3D,#30204B);
    border: 1px solid #684A91;
    padding: 22px;
    border-radius: 15px;
}

div[data-testid="stMetricValue"] {
    color: #F0C8FF;
}

div[data-testid="stMetricLabel"] {
    color: #CBB8E8;
}

.stButton button {
    background: #8B5CF6;
    color: white;
    border-radius: 10px;
    border: none;
}

hr {
    border-color: #45345F;
}

</style>
""", unsafe_allow_html=True)

# SIDEBAR
st.sidebar.markdown("# 💜 IT INTELLIGENCE")
st.sidebar.caption("OPERATIONS ANALYTICS PLATFORM")
st.sidebar.divider()

page = st.sidebar.radio(
    "MAIN MENU",
    [
        "Universal Data Engine",
        "Executive Overview",
        "Ticket Analytics",
        "Team Performance",
        "Anomaly Detection",
        "SLA Early Warning",
        "SQL Insights",
        "Data Explorer",
        "Reports"
    ]
)
st.sidebar.divider()
st.sidebar.caption("PROJECT VERSION 2027")
st.sidebar.success("● System Status: Active")

# MAIN HEADER
st.markdown(
    "<h1>AI IT Operations Intelligence</h1>",
    unsafe_allow_html=True
)

st.caption(
    "SMART IT OPERATIONS  |  PERFORMANCE ANALYTICS  |  DATA INTELLIGENCE"
)

st.divider()

# EXECUTIVE OVERVIEW

if not is_it_dataset and page != "Universal Data Engine":
    render_generic_dashboard(page, df, st.session_state.get("global_dataset_name", "Uploaded Dataset"))
elif page == "Executive Overview":

    st.header("AI IT Operations Intelligence")
    st.write(
        "Executive command centre for IT support performance, "
        "workload monitoring and operational intelligence."
    )

    # EXECUTIVE METRICS
    total_tickets = len(df)
    avg_resolution = df["Resolution_Hours"].mean()
    avg_satisfaction = df["Satisfaction_Score"].mean()

    unusual_count = (
        (df["Anomaly_Status"] == "Unusual").sum()
        if "Anomaly_Status" in df.columns else 0
    )

    reopened_count = (
        int((df["Reopen_Count"] > 0).sum())
        if "Reopen_Count" in df.columns else 0
    )

    st.markdown("""
    <style>
    .exec-card {
        background: linear-gradient(135deg, #211B42, #382044);
        padding: 20px;
        border-radius: 14px;
        border: 1px solid #8B5CF6;
        min-height: 115px;
    }
    .exec-label {
        color: #D8C9FF;
        font-size: 13px;
    }
    .exec-value {
        color: white;
        font-size: 27px;
        font-weight: 700;
        margin-top: 12px;
    }
    </style>
    """, unsafe_allow_html=True)

    cards = [
        ("TOTAL TICKETS", f"{total_tickets}"),
        ("AVG RESOLUTION", f"{avg_resolution:.2f} hrs"),
        ("CUSTOMER SATISFACTION", f"{avg_satisfaction:.2f}/5"),
        ("UNUSUAL RECORDS", f"{unusual_count}")
    ]

    columns = st.columns(4)

    for col, item in zip(columns, cards):
        with col:
            st.markdown(f"""
            <div class="exec-card">
                <div class="exec-label">{item[0]}</div>
                <div class="exec-value">{item[1]}</div>
            </div>
            """, unsafe_allow_html=True)

    st.divider()

    # BUSINESS PERFORMANCE DATA
    team_summary = df.groupby("Team").agg(
        Total_Tickets=("Ticket_ID", "count"),
        Average_Resolution=("Resolution_Hours", "mean"),
        Satisfaction=("Satisfaction_Score", "mean")
    ).reset_index()

    priority_summary = df.groupby("Priority").agg(
        Total_Tickets=("Ticket_ID", "count"),
        Average_Resolution=("Resolution_Hours", "mean")
    ).reset_index()

    # CHART 1 AND 2
    st.markdown("### Operational Performance Analytics")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### Ticket Distribution by Team")

        fig, ax = plt.subplots(figsize=(6, 4))

        ax.bar(
            team_summary["Team"],
            team_summary["Total_Tickets"],
            color="#A78BFA"
        )

        ax.set_ylabel("Total Tickets")
        ax.set_xlabel("Team")
        ax.tick_params(axis="x", rotation=25)
        ax.set_title("Team Workload")

        st.pyplot(fig)
        plt.close(fig)

    with col2:
        st.markdown("#### Priority Distribution")

        fig, ax = plt.subplots(figsize=(6, 4))

        ax.pie(
            priority_summary["Total_Tickets"],
            labels=priority_summary["Priority"],
            autopct="%1.1f%%",
            startangle=90,
            wedgeprops={"width": 0.42}
        )

        ax.set_title("Ticket Priority Breakdown")

        st.pyplot(fig)
        plt.close(fig)

    st.divider()

    # CHART 3 AND 4
    st.markdown("### Service Quality & Efficiency")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### Average Resolution by Team")

        fig, ax = plt.subplots(figsize=(6, 4))

        ax.bar(
            team_summary["Team"],
            team_summary["Average_Resolution"],
            color="#C084FC"
        )

        ax.set_ylabel("Hours")
        ax.set_title("Resolution Efficiency")
        ax.tick_params(axis="x", rotation=25)

        st.pyplot(fig)
        plt.close(fig)

    with col2:
        st.markdown("#### Customer Satisfaction by Team")

        fig, ax = plt.subplots(figsize=(6, 4))

        ax.bar(
            team_summary["Team"],
            team_summary["Satisfaction"],
            color="#E879F9"
        )

        ax.set_ylabel("Satisfaction Score")
        ax.set_ylim(0, 5)
        ax.set_title("Customer Experience")
        ax.tick_params(axis="x", rotation=25)

        st.pyplot(fig)
        plt.close(fig)

    st.divider()

    # ANOMALY MONITORING
    st.markdown("### Machine Learning Anomaly Monitoring")

    if "Anomaly_Status" in df.columns:

        anomaly_counts = df["Anomaly_Status"].value_counts()

        col1, col2 = st.columns(2)

        with col1:
            st.metric("Normal Records", int(
                (df["Anomaly_Status"] == "Normal").sum()
            ))

            st.metric("Unusual Records", int(unusual_count))

        with col2:
            fig, ax = plt.subplots(figsize=(5, 3))

            ax.pie(
                anomaly_counts.values,
                labels=anomaly_counts.index,
                autopct="%1.1f%%",
                startangle=90
            )

            ax.set_title("Anomaly Distribution")

            st.pyplot(fig)
            plt.close(fig)

    st.divider()

    # EXECUTIVE BUSINESS INSIGHTS
    st.markdown("### Executive Business Insights")

    best_team = team_summary.loc[
        team_summary["Average_Resolution"].idxmin()
    ]

    slowest_team = team_summary.loc[
        team_summary["Average_Resolution"].idxmax()
    ]

    top_satisfaction = team_summary.loc[
        team_summary["Satisfaction"].idxmax()
    ]

    col1, col2 = st.columns(2)

    with col1:
        st.success(
            f"Best Resolution Performance: {best_team['Team']} "
            f"({best_team['Average_Resolution']:.2f} hours)"
        )

        st.info(
            f"Highest Customer Satisfaction: {top_satisfaction['Team']} "
            f"({top_satisfaction['Satisfaction']:.2f}/5)"
        )

    with col2:
        st.warning(
            f"Highest Average Resolution Time: {slowest_team['Team']} "
            f"({slowest_team['Average_Resolution']:.2f} hours)"
        )

        st.info(f"Reopened Tickets: {reopened_count}")

    st.divider()

    # TEAM SUMMARY TABLE
    st.markdown("### Executive Team Performance Summary")
    st.dataframe(team_summary, use_container_width=True)

# TICKET ANALYTICS

elif page == "Ticket Analytics":

    st.subheader("Ticket Analytics")
    st.write("Advanced IT Ticket Performance Analysis")


    # PREMIUM KPI CARDS

    st.markdown("""
    <style>
    .kpi-card {
        background: linear-gradient(135deg, #211B42, #382044);
        padding: 22px;
        border-radius: 15px;
        border: 1px solid #8B5CF6;
        min-height: 125px;
        box-shadow: 0 4px 15px #00000055;
    }
    .kpi-title {
        color: #D8C9FF;
        font-size: 14px;
    }
    .kpi-value {
        color: white;
        font-size: 29px;
        font-weight: bold;
        margin-top: 10px;
    }
    .kpi-sub {
        color: #D8A8F5;
        font-size: 12px;
    }
    </style>
    """, unsafe_allow_html=True)

    k1, k2, k3, k4 = st.columns(4)

    cards = [
        ("🎫 TOTAL TICKETS", f"{len(df)}", "Overall workload"),
        ("⏱ AVG RESOLUTION", f"{df['Resolution_Hours'].mean():.2f} hrs", "Resolution efficiency"),
        ("⭐ SATISFACTION", f"{df['Satisfaction_Score'].mean():.2f}/5", "Customer experience"),
        ("⚠ UNUSUAL RECORDS", f"{(df['Anomaly_Status'] == 'Unusual').sum()}", "Anomaly monitoring")
    ]

    for col, item in zip([k1, k2, k3, k4], cards):
        with col:
            st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-title">{item[0]}</div>
                <div class="kpi-value">{item[1]}</div>
                <div class="kpi-sub">{item[2]}</div>
            </div>
            """, unsafe_allow_html=True)

    st.write("")



    # PRIORITY DONUT CHART
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### Ticket Priority Distribution")

        priority_counts = df["Priority"].value_counts()

        fig, ax = plt.subplots(figsize=(6, 4))

        ax.pie(
            priority_counts,
            labels=priority_counts.index,
            autopct="%1.1f%%",
            startangle=90,
            wedgeprops=dict(width=0.45),
            colors=["#A78BFA", "#E879F9", "#818CF8", "#C084FC"]
        )

        ax.set_title("Priority Donut Chart")
        fig.patch.set_facecolor("#090D1F")
        ax.set_facecolor("#090D1F")

        st.pyplot(fig)
        plt.close(fig)

    # CATEGORY PIE CHART
    with col2:
        st.markdown("### Ticket Category Analysis")

        category_counts = df["Category"].value_counts()

        fig, ax = plt.subplots(figsize=(6, 4))

        ax.pie(
            category_counts,
            labels=category_counts.index,
            autopct="%1.1f%%",
            startangle=90,
            colors=["#A78BFA", "#E879F9", "#818CF8", "#C084FC"]
        )

        ax.set_title("Category Distribution")
        fig.patch.set_facecolor("#090D1F")
        ax.set_facecolor("#090D1F")

        st.pyplot(fig)
        plt.close(fig)

    st.divider()

    # RESOLUTION HISTOGRAM
    st.markdown("### Resolution Time Distribution")

    fig, ax = plt.subplots(figsize=(10, 4))

    ax.hist(
        df["Resolution_Hours"],
        bins=6,
        color="#E879F9",
        edgecolor="white"
    )

    ax.set_xlabel("Resolution Hours")
    ax.set_ylabel("Number of Tickets")
    ax.set_title("Resolution Time Histogram")

    st.pyplot(fig)
    plt.close(fig)

    st.divider()

    # TEAM ANALYSIS
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### Team-wise Ticket Distribution")

        team_counts = df["Team"].value_counts()

        st.bar_chart(team_counts, color="#A78BFA")

    with col2:
        st.markdown("### Priority-wise Average Resolution")

        priority_resolution = df.groupby(
            "Priority"
        )["Resolution_Hours"].mean()

        st.bar_chart(
            priority_resolution,
            color="#E879F9"
        )

    st.divider()

    # TICKET DETAILS
    st.markdown("### Complete Ticket Details")

    st.dataframe(df, use_container_width=True)

    st.download_button(
        "Download Ticket Analytics CSV",
        df.to_csv(index=False).encode("utf-8"),
        "Ticket_Analytics.csv",
        "text/csv"
    )

# TEAM PERFORMANCE

elif page == "Team Performance":

    st.subheader("Team Performance Intelligence")
    st.write("Analyze team productivity, resolution efficiency and customer satisfaction.")

    # KPI CARDS
    total_teams = len(team_data)
    avg_resolution = team_data["Average_Resolution"].mean()
    avg_satisfaction = team_data["Satisfaction"].mean()

    c1, c2, c3 = st.columns(3)

    c1.metric("Total Teams", total_teams)
    c2.metric("Avg Resolution Hours", f"{avg_resolution:.2f}")
    c3.metric("Avg Satisfaction", f"{avg_satisfaction:.2f}/5")

    st.divider()

    # TEAM PERFORMANCE TABLE
    st.markdown("### Team Performance Summary")
    st.dataframe(team_data, use_container_width=True)

    # CHARTS
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### Average Resolution by Team")
        st.bar_chart(
            team_data.set_index("Team")["Average_Resolution"],
            color="#A78BFA"
        )

    with col2:
        st.markdown("### Customer Satisfaction by Team")
        st.bar_chart(
            team_data.set_index("Team")["Satisfaction"],
            color="#E879F9"
        )

    st.divider()

    # TEAM COMPARISON
    st.markdown("### Team Performance Comparison")

    best_team = team_data.loc[
        team_data["Average_Resolution"].idxmin()
    ]

    highest_satisfaction = team_data.loc[
        team_data["Satisfaction"].idxmax()
    ]

    c1, c2 = st.columns(2)

    c1.success(
        f"Best Resolution Performance: {best_team['Team']} "
        f"({best_team['Average_Resolution']:.2f} hours)"
    )

    c2.info(
        f"Highest Customer Satisfaction: {highest_satisfaction['Team']} "
        f"({highest_satisfaction['Satisfaction']:.2f}/5)"
    )

    # DOWNLOAD
    st.markdown("### Export Team Report")

    csv_data = team_data.to_csv(index=False).encode("utf-8")

    st.download_button(
        "Download Team Performance CSV",
        data=csv_data,
        file_name="Team_Performance_Report.csv",
        mime="text/csv"
    )

# ANOMALY DETECTION

elif page == "Anomaly Detection":

    st.subheader("Machine Learning - Anomaly Detection")
    st.write("Identify unusual IT tickets and analyze operational irregularities.")

    if "Anomaly_Status" in df.columns:

        unusual_data = df[df["Anomaly_Status"] == "Unusual"]
        normal_data = df[df["Anomaly_Status"] == "Normal"]

        total_records = len(df)
        unusual_count = len(unusual_data)
        normal_count = len(normal_data)

        anomaly_rate = (
            unusual_count / total_records * 100
            if total_records > 0 else 0
        )

        # KPI CARDS
        st.markdown("### Detection Overview")

        c1, c2, c3, c4 = st.columns(4)

        c1.metric("Total Records", total_records)
        c2.metric("Normal Records", normal_count)
        c3.metric("Unusual Records", unusual_count)
        c4.metric("Anomaly Rate", f"{anomaly_rate:.1f}%")

        st.divider()

        # ANOMALY DISTRIBUTION
        st.markdown("### Anomaly Distribution")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("#### Normal vs Unusual")

            if total_records > 0:
                fig, ax = plt.subplots()
                ax.pie(
                    [normal_count, unusual_count],
                    labels=["Normal", "Unusual"],
                    autopct="%1.1f%%",
                    startangle=90,
                    colors=["#A78BFA", "#F472B6"],
                    wedgeprops={"width": 0.42}
                )
                ax.set_title("Anomaly Status Distribution")
                st.pyplot(fig)
                plt.close(fig)

        with col2:
            st.markdown("#### Detection Summary")

            status_data = pd.DataFrame({
                "Status": ["Normal", "Unusual"],
                "Records": [normal_count, unusual_count]
            })

            st.bar_chart(
                status_data.set_index("Status"),
                color="#C084FC"
            )

        st.divider()

        # Z-SCORE ANALYSIS
        if "Resolution_ZScore" in df.columns:

            st.markdown("### Resolution Z-Score Analysis")

            zscore_data = df[["Ticket_ID", "Resolution_ZScore", "Anomaly_Status"]].copy()

            st.bar_chart(
                zscore_data.set_index("Ticket_ID")["Resolution_ZScore"],
                color="#E879F9"
            )

            st.caption(
                "Z-score indicates how far a ticket's resolution time "
                "is from the average resolution time."
            )

            st.dataframe(zscore_data, use_container_width=True)

        st.divider()

        # UNUSUAL RECORDS
        st.markdown("### Unusual Ticket Records")

        if not unusual_data.empty:
            st.warning(f"{unusual_count} unusual record(s) detected.")

            st.dataframe(
                unusual_data,
                use_container_width=True
            )
        else:
            st.success("No unusual records detected.")

        # COMPLETE RESULTS
        st.markdown("### Complete Detection Results")

        st.dataframe(df, use_container_width=True)

        # DOWNLOAD REPORT
        st.markdown("### Export Anomaly Report")

        report_csv = df.to_csv(index=False).encode("utf-8")

        st.download_button(
            "Download Anomaly Detection Report",
            data=report_csv,
            file_name="Anomaly_Detection_Report.csv",
            mime="text/csv"
        )

    else:
        st.warning("Anomaly_Status column is missing.")
# SLA EARLY WARNING
elif page == "SLA Early Warning":

    st.header("SLA Early Warning Dashboard")
    st.write(
        "Monitor IT ticket resolution performance "
        "and identify SLA violations."
    )

    sla_limits = {
        "Critical": 4,
        "High": 8,
        "Medium": 24,
        "Low": 48
    }

    sla_df = df.copy()

    sla_df["SLA_Limit_Hours"] = (
        sla_df["Priority"].map(sla_limits)
    )

    sla_df["SLA_Status"] = sla_df.apply(
        lambda row: (
            "Breached"
            if row["Resolution_Hours"] >
            row["SLA_Limit_Hours"]
            else "Met"
        ),
        axis=1
    )

    total = len(sla_df)

    breached = (
        sla_df["SLA_Status"] == "Breached"
    ).sum()

    met = total - breached

    compliance = (
        (met / total) * 100 if total > 0 else 0
    )

    st.markdown("### SLA Performance Overview")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Tickets", total)
    c2.metric("SLA Met", int(met))
    c3.metric("SLA Breached", int(breached))
    c4.metric("SLA Compliance", f"{compliance:.1f}%")

    st.markdown("### SLA Ticket Details")

    st.dataframe(
        sla_df[
            [
                "Ticket_ID",
                "Team",
                "Priority",
                "Resolution_Hours",
                "SLA_Limit_Hours",
                "SLA_Status"
            ]
        ],
        use_container_width=True
    )

    st.markdown("### SLA Status Distribution")

    st.bar_chart(
        sla_df["SLA_Status"].value_counts()
    )

    st.markdown("### SLA Priority Analysis")

    priority_report = sla_df.groupby(
        "Priority"
    ).agg(
        Total_Tickets=("Ticket_ID", "count"),
        Average_Resolution=("Resolution_Hours", "mean"),
        SLA_Breaches=("SLA_Status",
                      lambda x: (x == "Breached").sum())
    ).reset_index()

    st.dataframe(
        priority_report,
        use_container_width=True
    )

    st.download_button(
        "Download SLA Report",
        data=sla_df.to_csv(index=False).encode("utf-8"),
        file_name="SLA_Early_Warning_Report.csv",
        mime="text/csv"
    )

# SQL INSIGHTS

elif page == "SQL Insights":

    import sqlite3

    st.header("SQL Business Intelligence")
    st.write("Explore IT Operations data through interactive SQL analysis.")

    db_path = Path(__file__).resolve().parent / "IT_Operations.db"

    try:
        conn = sqlite3.connect(str(db_path))

        # SQL KPI CARDS
        st.markdown("### Database Overview")

        kpi_data = pd.read_sql_query("""
            SELECT
                COUNT(*) AS Total_Tickets,
                COUNT(DISTINCT Team) AS Total_Teams,
                ROUND(AVG(Resolution_Hours), 2) AS Avg_Resolution,
                ROUND(AVG(Satisfaction_Score), 2) AS Avg_Satisfaction
            FROM IT_Operations
        """, conn)

        k1, k2, k3, k4 = st.columns(4)

        k1.metric("Total Tickets", int(kpi_data["Total_Tickets"][0]))
        k2.metric("Total Teams", int(kpi_data["Total_Teams"][0]))
        k3.metric("Avg Resolution", f'{kpi_data["Avg_Resolution"][0]:.2f} hrs')
        k4.metric("Satisfaction", f'{kpi_data["Avg_Satisfaction"][0]:.2f}/5')

        st.divider()

        # PREDEFINED BUSINESS QUERIES
        st.markdown("### Predefined SQL Business Analysis")

        sql_queries = {
            "Team Performance": """
                SELECT Team,
                       COUNT(*) AS Total_Tickets,
                       ROUND(AVG(Resolution_Hours), 2) AS Avg_Resolution,
                       ROUND(AVG(Satisfaction_Score), 2) AS Avg_Satisfaction
                FROM IT_Operations
                GROUP BY Team
                ORDER BY Avg_Resolution ASC
            """,

            "Priority Distribution": """
                SELECT Priority, COUNT(*) AS Total_Tickets
                FROM IT_Operations
                GROUP BY Priority
                ORDER BY Total_Tickets DESC
            """,

            "Category Analysis": """
                SELECT Category, COUNT(*) AS Total_Tickets,
                       ROUND(AVG(Resolution_Hours), 2) AS Avg_Resolution
                FROM IT_Operations
                GROUP BY Category
                ORDER BY Total_Tickets DESC
            """,

            "Unusual Tickets": """
                SELECT *
                FROM IT_Operations
                WHERE Anomaly_Status = 'Unusual'
            """,

            "Highest Resolution Tickets": """
                SELECT Ticket_ID, Team, Priority, Resolution_Hours
                FROM IT_Operations
                ORDER BY Resolution_Hours DESC
                LIMIT 5
            """
        }

        selected_analysis = st.selectbox(
            "Select Business Analysis",
            list(sql_queries.keys())
        )

        if st.button("Run Business Analysis"):
            result = pd.read_sql_query(
                sql_queries[selected_analysis], conn
            )

            st.success("Business Analysis Completed!")
            st.dataframe(result, use_container_width=True)

            st.download_button(
                "Download Business Analysis CSV",
                result.to_csv(index=False).encode("utf-8"),
                "SQL_Business_Analysis.csv",
                "text/csv"
            )

        st.divider()

        # CUSTOM SQL EXPLORER
        st.markdown("### Interactive SQL Query Explorer")

        query = st.text_area(
            "Enter SQL Query",
            value="SELECT * FROM IT_Operations LIMIT 10",
            height=130
        )

        if st.button("Run SQL Query"):

            clean_query = query.strip()

            if not clean_query.lower().startswith(("select", "with")):
                st.error("Only SELECT queries are allowed.")

            elif ";" in clean_query:
                st.error("Please enter only one SQL query without semicolons.")

            else:
                try:
                    result = pd.read_sql_query(clean_query, conn)

                    st.success(f"Query Executed! Records Found: {len(result)}")

                    st.dataframe(result, use_container_width=True)

                    st.download_button(
                        "Download SQL Result",
                        result.to_csv(index=False).encode("utf-8"),
                        "SQL_Insights.csv",
                        "text/csv"
                    )

                except Exception as e:
                    st.error(f"SQL Error: {e}")

        conn.close()

    except Exception as e:
        st.error(f"Database Error: {e}")

# DATA EXPLORER

elif page == "Data Explorer":

    st.header("Interactive IT Operations Data Explorer")
    st.write("Filter, search and explore the IT support dataset.")

    filtered_data = df.copy()

    # DATA FILTERS
    st.markdown("### Data Filters")

    c1, c2 = st.columns(2)

    with c1:
        team_options = ["All"] + sorted(
            df["Team"].dropna().astype(str).unique().tolist()
        )

        selected_team = st.selectbox("Select Team", team_options)

    with c2:
        priority_options = ["All"] + sorted(
            df["Priority"].dropna().astype(str).unique().tolist()
        )

        selected_priority = st.selectbox(
            "Select Priority", priority_options
        )

    c3, c4 = st.columns(2)

    with c3:
        category_options = ["All"] + sorted(
            df["Category"].dropna().astype(str).unique().tolist()
        )

        selected_category = st.selectbox(
            "Select Category", category_options
        )

    with c4:
        if "Anomaly_Status" in df.columns:
            anomaly_options = ["All"] + sorted(
                df["Anomaly_Status"].dropna().astype(str).unique().tolist()
            )

            selected_anomaly = st.selectbox(
                "Select Anomaly Status", anomaly_options
            )
        else:
            selected_anomaly = "All"

    # APPLY FILTERS
    if selected_team != "All":
        filtered_data = filtered_data[
            filtered_data["Team"].astype(str) == selected_team
        ]

    if selected_priority != "All":
        filtered_data = filtered_data[
            filtered_data["Priority"].astype(str) == selected_priority
        ]

    if selected_category != "All":
        filtered_data = filtered_data[
            filtered_data["Category"].astype(str) == selected_category
        ]

    if selected_anomaly != "All":
        filtered_data = filtered_data[
            filtered_data["Anomaly_Status"].astype(str) == selected_anomaly
        ]

    # SEARCH
    st.markdown("### Ticket Search")

    search_text = st.text_input(
        "Search by Ticket ID, Team or Category",
        key="ticket_search"
    ).strip()

    if search_text:
        search_value = search_text.upper()

        search_mask = (
            filtered_data["Ticket_ID"].astype(str).str.strip().str.upper().str.contains(
                search_value, regex=False, na=False
            )
            | filtered_data["Team"].astype(str).str.strip().str.upper().str.contains(
                search_value, regex=False, na=False
            )
            | filtered_data["Category"].astype(str).str.strip().str.upper().str.contains(
                search_value, regex=False, na=False
            )
        )

        filtered_data = filtered_data[search_mask]

    st.divider()

    # FILTERED KPI CARDS
    st.markdown("### Filtered Dataset Overview")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Filtered Records", len(filtered_data))
    c2.metric("Total Columns", filtered_data.shape[1])
    c3.metric(
        "Missing Values",
        int(filtered_data.isnull().sum().sum())
    )

    if "Resolution_Hours" in filtered_data.columns and not filtered_data.empty:
        avg_hours = filtered_data["Resolution_Hours"].mean()
        c4.metric("Avg Resolution", f"{avg_hours:.2f} hrs")
    else:
        c4.metric("Avg Resolution", "N/A")

    st.divider()

    # DATA TABLE
    st.markdown("### Filtered Ticket Records")
    st.dataframe(filtered_data, use_container_width=True)

    # DATASET STATISTICS
    st.markdown("### Dataset Statistics")

    if not filtered_data.empty:
        st.dataframe(
            filtered_data.describe(include="all").transpose(),
            use_container_width=True
        )
    else:
        st.info("No records match the selected filters.")

    # DOWNLOAD
    st.markdown("### Export Filtered Dataset")

    csv_data = filtered_data.to_csv(index=False).encode("utf-8")

    st.download_button(
        "Download Filtered Dataset CSV",
        data=csv_data,
        file_name="Filtered_IT_Operations_Dataset.csv",
        mime="text/csv"
    )

# REPORTS

elif page == "Reports":

    st.header("IT Operations Reporting Centre")
    st.write("Generate professional business and operational analytics reports.")

    # EXECUTIVE SUMMARY
    st.markdown("### Executive Project Summary")

    total_records = len(df)
    total_columns = len(df.columns)
    missing_values = int(df.isnull().sum().sum())
    duplicate_records = int(df.duplicated().sum())

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Records", total_records)
    c2.metric("Total Columns", total_columns)
    c3.metric("Missing Values", missing_values)
    c4.metric("Duplicate Records", duplicate_records)

    st.divider()

    # DATA QUALITY REPORT
    st.markdown("### Dataset Quality Report")

    quality_report = pd.DataFrame({
        "Column": df.columns,
        "Data Type": df.dtypes.astype(str).values,
        "Missing Values": df.isnull().sum().values,
        "Unique Values": df.nunique().values
    })

    st.dataframe(quality_report, use_container_width=True)

    st.divider()

    # TEAM PERFORMANCE REPORT
    st.markdown("### Team Performance Report")

    if "Team" in df.columns:
        team_report = df.groupby("Team").agg(
            Total_Tickets=("Ticket_ID", "count"),
            Average_Resolution=("Resolution_Hours", "mean"),
            Average_Satisfaction=("Satisfaction_Score", "mean")
        ).reset_index()

        team_report["Average_Resolution"] = (
            team_report["Average_Resolution"].round(2)
        )

        team_report["Average_Satisfaction"] = (
            team_report["Average_Satisfaction"].round(2)
        )

        st.dataframe(team_report, use_container_width=True)

        st.download_button(
            "Download Team Report",
            team_report.to_csv(index=False).encode("utf-8"),
            "Team_Performance_Report.csv",
            "text/csv"
        )

    st.divider()

    # PRIORITY AND CATEGORY REPORT
    st.markdown("### Priority Analysis")

    priority_report = df["Priority"].value_counts().reset_index()
    priority_report.columns = ["Priority", "Total_Tickets"]

    st.dataframe(priority_report, use_container_width=True)

    st.markdown("### Category Analysis")

    category_report = df["Category"].value_counts().reset_index()
    category_report.columns = ["Category", "Total_Tickets"]

    st.dataframe(category_report, use_container_width=True)

    st.divider()

    # ANOMALY REPORT
    st.markdown("### Anomaly Detection Report")

    if "Anomaly_Status" in df.columns:

        anomaly_report = df["Anomaly_Status"].value_counts().reset_index()
        anomaly_report.columns = ["Status", "Total_Records"]

        st.dataframe(anomaly_report, use_container_width=True)

        st.download_button(
            "Download Anomaly Report",
            anomaly_report.to_csv(index=False).encode("utf-8"),
            "Anomaly_Report.csv",
            "text/csv"
        )

    st.divider()

    # COMPLETE DATASET EXPORT
    st.markdown("### Complete Dataset Export")

    csv_report = df.to_csv(index=False).encode("utf-8")

    st.download_button(
        "Download Complete Dataset Report",
        csv_report,
        "IT_Operations_Complete_Report.csv",
        "text/csv"
    )

    # TEXT REPORT
    report_text = f"""
AI IT OPERATIONS INTELLIGENCE PLATFORM
PROJECT REPORT - 2027
========================================

EXECUTIVE SUMMARY

Total Records: {total_records}
Total Columns: {total_columns}
Missing Values: {missing_values}
Duplicate Records: {duplicate_records}

TEAM PERFORMANCE

{team_report.to_string(index=False) if "Team" in df.columns else "Not Available"}

PRIORITY ANALYSIS

{priority_report.to_string(index=False)}

CATEGORY ANALYSIS

{category_report.to_string(index=False)}

DATASET STATISTICS

{df.describe(include="all").to_string()}

========================================
END OF REPORT
"""

    st.download_button(
        "Download Professional Text Report",
        report_text,
        "AI_IT_Operations_Professional_Report.txt",
        "text/plain"
    )


# UNIVERSAL DATA ENGINE

elif page == "Universal Data Engine":

    st.header("Universal Data Engine")
    st.write(
        "Upload, validate, clean and analyze multiple data formats."
    )

    st.divider()

    uploaded_file = st.file_uploader(
        "Upload Your Dataset",
        type=[
            "csv", "xlsx", "xls", "json",
            "txt", "xml", "parquet",
            "db", "sqlite", "sqlite3", "zip"
        ]
    )

    if uploaded_file is not None:

        import tempfile
        import sqlite3
        import os

        file_extension = Path(uploaded_file.name).suffix.lower()

        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=file_extension
        ) as temp_file:

            temp_file.write(uploaded_file.getvalue())
            temp_path = temp_file.name

        try:

            if file_extension == ".zip":

                zip_result = ude.master_zip_loader(temp_path)
                datasets = zip_result["datasets"]

                if not datasets:
                    st.error("No supported datasets found in ZIP.")
                    st.stop()

                selected_dataset = st.selectbox(
                    "Select Dataset from ZIP",
                    list(datasets.keys())
                )

                data = datasets[selected_dataset]

                if zip_result["errors"]:
                    st.warning(
                        f"{len(zip_result['errors'])} file(s) could not be loaded."
                    )

            elif file_extension in [".db", ".sqlite", ".sqlite3"]:

                connection = sqlite3.connect(temp_path)

                tables = pd.read_sql_query(
                    "SELECT name FROM sqlite_master WHERE type='table'",
                    connection
                )["name"].tolist()

                connection.close()

                if not tables:
                    st.error("No tables found in database.")
                    st.stop()

                selected_table = st.selectbox(
                    "Select Database Table",
                    tables
                )

                data = ude.load_dataset(
                    temp_path,
                    table_name=selected_table
                )

            else:
                data = ude.load_dataset(temp_path)

            st.session_state.global_dataset = data.copy()
            st.session_state.global_dataset_name = uploaded_file.name
            st.success("Dataset Loaded Successfully!")

            st.subheader("Original Dataset")
            st.dataframe(data, use_container_width=True)

            st.write("Rows:", len(data))
            st.write("Columns:", len(data.columns))

            st.divider()

            if st.button(
                "Run Universal Data Engine",
                type="primary"
            ):

                with st.spinner("Analyzing and cleaning dataset..."):

                    result = ude.run_universal_data_engine(data)

                st.success("Analysis Completed Successfully!")

                st.subheader("Dataset Quality Report")
                st.dataframe(
                    result["quality_result"]["validation_report"],
                    use_container_width=True
                )

                st.subheader("Advanced Validation")
                st.dataframe(
                    result["advanced_validation"]["validation_report"],
                    use_container_width=True
                )

                st.subheader("Cleaned Dataset")
                cleaned = result["cleaning_result"]["cleaned_data"]

                st.dataframe(
                    cleaned,
                    use_container_width=True
                )

                st.subheader("Cleaning Audit Report")
                st.dataframe(
                    result["audit_report"],
                    use_container_width=True
                )

                st.subheader("Verified Business Insights")

                for insight in result["analysis"]["business_insights"]:
                    st.write("•", insight)

                st.subheader("Numeric Summary")
                st.dataframe(
                    result["analysis"]["numeric_summary"],
                    use_container_width=True
                )

                st.subheader("Missing Values Summary")
                st.dataframe(
                    result["analysis"]["missing_summary"],
                    use_container_width=True
                )

                st.download_button(
                    "Download Cleaned Dataset CSV",
                    cleaned.to_csv(index=False).encode("utf-8"),
                    "Cleaned_Dataset.csv",
                    "text/csv"
                )

                st.download_button(
                    "Download Cleaning Audit CSV",
                    result["audit_report"].to_csv(index=False).encode("utf-8"),
                    "Cleaning_Audit_Report.csv",
                    "text/csv"
                )

        except Exception as error:
            st.error(f"Engine Error: {error}")

        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)
# FOOTER
st.divider()

st.caption(
    "AI IT OPERATIONS INTELLIGENCE PLATFORM | 2027 | "
    "DATA SCIENCE PROJECT"
)
