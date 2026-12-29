
import sqlite3
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt


def render_generic_dashboard(page, df, dataset_name="Uploaded Dataset"):

    numeric_cols = df.select_dtypes(include="number").columns.tolist()
    categorical_cols = df.select_dtypes(
        include=["object", "category", "string"]
    ).columns.tolist()

    st.header(f"{page} – Universal Data Analytics")
    st.caption(f"Current Dataset: {dataset_name}")

    if page == "Executive Overview":
        st.subheader("Dataset Overview")

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Total Records", len(df))
        c2.metric("Total Columns", len(df.columns))
        c3.metric("Missing Values", int(df.isna().sum().sum()))
        c4.metric("Duplicate Rows", int(df.duplicated().sum()))

        st.subheader("Dataset Preview")
        st.dataframe(df.head(10), use_container_width=True)

        st.subheader("Column Information")
        info = pd.DataFrame({
            "Column": df.columns,
            "Data Type": df.dtypes.astype(str).values,
            "Missing Values": df.isna().sum().values
        })
        st.dataframe(info, use_container_width=True)

    elif page == "Ticket Analytics":
        st.subheader("Numeric Data Analysis")

        if numeric_cols:
            selected = st.selectbox("Select Numeric Column", numeric_cols)
            series = pd.to_numeric(df[selected], errors="coerce").dropna()

            if not series.empty:
                a, b, c = st.columns(3)
                a.metric("Average", f"{series.mean():.2f}")
                b.metric("Minimum", f"{series.min():.2f}")
                c.metric("Maximum", f"{series.max():.2f}")

                fig, ax = plt.subplots()
                ax.hist(series, bins=20)
                ax.set_title(f"Distribution of {selected}")
                st.pyplot(fig)
                plt.close(fig)

                st.subheader("Statistical Summary")
                st.dataframe(series.describe().to_frame(), use_container_width=True)
            else:
                st.info("No valid numeric values in this column.")
        else:
            st.info("This dataset has no numeric columns.")

        if categorical_cols:
            category = st.selectbox(
                "Select Category Column",
                categorical_cols,
                key="ticket_category"
            )
            st.subheader(f"Top Values: {category}")
            st.bar_chart(df[category].astype(str).value_counts().head(15))

    elif page == "Team Performance":
        st.subheader("Category-wise Performance")

        if categorical_cols and numeric_cols:
            group_col = st.selectbox(
                "Select Group Column", categorical_cols
            )
            value_col = st.selectbox(
                "Select Numeric Column", numeric_cols,
                key="team_numeric"
            )

            summary = df.groupby(group_col, dropna=False)[value_col].agg(
                ["count", "mean", "sum", "min", "max"]
            ).round(2).reset_index()

            st.dataframe(summary, use_container_width=True)
            st.bar_chart(summary.set_index(group_col)["mean"])
        else:
            st.info("Grouping analysis requires categorical and numeric columns.")

    elif page == "Anomaly Detection":
        st.subheader("Statistical Outlier Analysis (IQR Method)")

        if numeric_cols:
            selected = st.selectbox(
                "Select Numeric Column", numeric_cols,
                key="anomaly_numeric"
            )
            values = pd.to_numeric(df[selected], errors="coerce")
            valid = values.dropna()

            if len(valid) >= 4:
                q1 = valid.quantile(0.25)
                q3 = valid.quantile(0.75)
                iqr = q3 - q1
                lower = q1 - 1.5 * iqr
                upper = q3 + 1.5 * iqr

                outliers = df[
                    values.notna() & ((values < lower) | (values > upper))
                ]

                a, b = st.columns(2)
                a.metric("Outlier Records", len(outliers))
                b.metric("Normal Records", len(df) - len(outliers))

                st.write(f"Lower Boundary: {lower:.2f}")
                st.write(f"Upper Boundary: {upper:.2f}")
                st.dataframe(outliers, use_container_width=True)
            else:
                st.info("At least four valid numeric values are needed.")
        else:
            st.info("No numeric columns available for outlier analysis.")

    elif page == "SQL Insights":
        st.subheader("SQL Analysis of Current Dataset")

        query = st.text_area(
            "Enter a SELECT query",
            value="SELECT * FROM uploaded_dataset LIMIT 10"
        )

        if st.button("Run SQL Query"):
            try:
                if not query.strip().lower().startswith("select"):
                    st.error("Only SELECT queries are allowed.")
                else:
                    connection = sqlite3.connect(":memory:")
                    df.to_sql(
                        "uploaded_dataset",
                        connection,
                        index=False,
                        if_exists="replace"
                    )
                    result = pd.read_sql_query(query, connection)
                    st.dataframe(result, use_container_width=True)
                    connection.close()
            except Exception as error:
                st.error(f"SQL Error: {error}")

    elif page == "Data Explorer":
        st.subheader("Explore and Filter Dataset")

        filtered = df.copy()

        search_text = st.text_input("Search across all columns")
        if search_text:
            mask = filtered.astype(str).apply(
                lambda col: col.str.contains(
                    search_text, case=False, na=False
                )
            ).any(axis=1)
            filtered = filtered[mask]

        for column in categorical_cols:
            options = filtered[column].dropna().astype(str).unique().tolist()
            if 0 < len(options) <= 100:
                selected_values = st.multiselect(
                    f"Filter {column}", sorted(options), key=f"filter_{column}"
                )
                if selected_values:
                    filtered = filtered[
                        filtered[column].astype(str).isin(selected_values)
                    ]

        st.write(f"Filtered Records: {len(filtered)}")
        st.dataframe(filtered, use_container_width=True)

        st.download_button(
            "Download Filtered CSV",
            filtered.to_csv(index=False).encode("utf-8"),
            file_name="filtered_dataset.csv",
            mime="text/csv"
        )

    elif page == "Reports":
        st.subheader("Dataset Quality Report")

        report = pd.DataFrame({
            "Column": df.columns,
            "Data Type": df.dtypes.astype(str).values,
            "Missing Values": df.isna().sum().values,
            "Unique Values": df.nunique(dropna=True).values
        })

        st.dataframe(report, use_container_width=True)

        st.subheader("Statistical Summary")
        st.dataframe(
            df.describe(include="all").transpose(),
            use_container_width=True
        )

        st.download_button(
            "Download Complete Dataset",
            df.to_csv(index=False).encode("utf-8"),
            file_name="dataset_report.csv",
            mime="text/csv"
        )
