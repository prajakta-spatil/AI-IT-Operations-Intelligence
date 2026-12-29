import os
import json
import sqlite3
import zipfile
import warnings
from pathlib import Path
from io import BytesIO

import pandas as pd
import numpy as np

warnings.filterwarnings("ignore")

SUPPORTED_FORMATS = [
    ".csv", ".xlsx", ".xls", ".json",
    ".txt", ".xml", ".parquet",
    ".db", ".sqlite", ".sqlite3", ".zip"
]


def validate_dataframe(data):
    if not isinstance(data, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    if data.empty:
        raise ValueError("Dataset is empty.")

    data = data.copy(deep=True)
    data.columns = [str(col).strip() for col in data.columns]

    if data.columns.duplicated().any():
        raise ValueError("Duplicate column names detected.")

    return data


def load_dataset(file_path, table_name=None):

    file_path = Path(file_path)
    extension = file_path.suffix.lower()

    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    if extension == ".csv":
        data = pd.read_csv(file_path)

    elif extension in [".xlsx", ".xls"]:
        data = pd.read_excel(file_path)

    elif extension == ".json":
        data = pd.read_json(file_path)

    elif extension == ".txt":
        try:
            data = pd.read_csv(
                file_path,
                sep=None,
                engine="python"
            )
        except Exception:
            data = pd.read_csv(
                file_path,
                header=None
            )

    elif extension == ".xml":
        data = pd.read_xml(file_path)

    elif extension == ".parquet":
        data = pd.read_parquet(file_path)

    elif extension in [".db", ".sqlite", ".sqlite3"]:

        connection = sqlite3.connect(str(file_path))

        try:
            tables = pd.read_sql_query(
                "SELECT name FROM sqlite_master WHERE type='table'",
                connection
            )["name"].tolist()

            if not tables:
                raise ValueError("No tables found in database.")

            if table_name is None:
                raise ValueError(
                    f"Database tables: {tables}. Please provide table_name."
                )

            if table_name not in tables:
                raise ValueError(
                    f"Table '{table_name}' not found. Available: {tables}"
                )

            data = pd.read_sql_query(
                f'SELECT * FROM "{table_name}"',
                connection
            )

        finally:
            connection.close()

    elif extension == ".zip":
        raise ValueError(
            "Use master_zip_loader() for ZIP files."
        )

    else:
        raise ValueError(
            f"Unsupported file format: {extension}"
        )

    data = validate_dataframe(data)

    print("DATASET LOADED SUCCESSFULLY")
    print("Rows:", len(data))
    print("Columns:", len(data.columns))
    print("Column Names:", list(data.columns))

    return data


def master_zip_loader(zip_path):

    all_datasets = {}
    failed_files = []

    supported = [
        ".csv", ".xlsx", ".xls", ".json",
        ".txt", ".xml", ".parquet",
        ".db", ".sqlite", ".sqlite3"
    ]

    with zipfile.ZipFile(zip_path, "r") as archive:

        for file_name in archive.namelist():

            if file_name.endswith("/"):
                continue

            if "__MACOSX" in file_name or Path(file_name).name.startswith("."):
                continue

            extension = Path(file_name).suffix.lower()

            if extension not in supported:
                continue

            try:
                file_bytes = archive.read(file_name)
                buffer = BytesIO(file_bytes)

                if extension == ".csv":
                    data = pd.read_csv(buffer)

                elif extension in [".xlsx", ".xls"]:
                    data = pd.read_excel(buffer)

                elif extension == ".json":
                    data = pd.read_json(buffer)

                elif extension == ".txt":
                    try:
                        data = pd.read_csv(
                            buffer,
                            sep=None,
                            engine="python"
                        )
                    except Exception:
                        buffer.seek(0)
                        data = pd.read_csv(
                            buffer,
                            header=None
                        )

                elif extension == ".xml":
                    data = pd.read_xml(buffer)

                elif extension == ".parquet":
                    data = pd.read_parquet(buffer)

                elif extension in [".db", ".sqlite", ".sqlite3"]:

                    connection = sqlite3.connect(":memory:")

                    try:
                        connection.deserialize(file_bytes)

                        tables = pd.read_sql_query(
                            "SELECT name FROM sqlite_master WHERE type='table'",
                            connection
                        )["name"].tolist()

                        for table in tables:
                            table_data = pd.read_sql_query(
                                f'SELECT * FROM "{table}"',
                                connection
                            )

                            if not table_data.empty:
                                key = f"{file_name}::{table}"
                                all_datasets[key] = validate_dataframe(
                                    table_data
                                )

                    finally:
                        connection.close()

                    continue

                data = validate_dataframe(data)
                all_datasets[file_name] = data

            except Exception as error:
                failed_files.append({
                    "file": file_name,
                    "error": str(error)
                })

    return {
        "datasets": all_datasets,
        "errors": failed_files
    }


def smart_column_intelligence_v2(data):

    data = validate_dataframe(data)

    result = {
        "identifiers": [],
        "numeric": [],
        "categorical": [],
        "datetime": [],
        "empty": []
    }

    for column in data.columns:

        series = data[column]
        name = str(column).lower()

        if series.isna().all():
            result["empty"].append(column)

        elif any(word in name for word in [
            "id", "_id", "code",
            "ticket_no", "employee_no"
        ]):
            result["identifiers"].append(column)

        elif (
            pd.api.types.is_datetime64_any_dtype(series)
            or any(word in name for word in [
                "date", "time", "timestamp"
            ])
        ):
            result["datetime"].append(column)

        elif pd.api.types.is_numeric_dtype(series):
            result["numeric"].append(column)

        else:
            result["categorical"].append(column)

    return result


print("UNIVERSAL DATA ENGINE - PART 1 LOADED")
def universal_data_quality_engine_v4(data):

    data = validate_dataframe(data)
    column_info = smart_column_intelligence_v2(data)

    issues = []

    for column in data.columns:

        series = data[column]
        missing = int(series.isna().sum())

        if missing > 0:
            issues.append({
                "Column": column,
                "Issue": "Missing Values",
                "Count": missing,
                "Affected Rows": missing,
                "Severity": "Medium"
            })

        if series.nunique(dropna=True) == 0:
            issues.append({
                "Column": column,
                "Issue": "Empty Column",
                "Count": len(series),
                "Affected Rows": len(series),
                "Severity": "High"
            })

        elif series.nunique(dropna=True) == 1:
            issues.append({
                "Column": column,
                "Issue": "Constant Column",
                "Count": 1,
                "Affected Rows": len(series),
                "Severity": "Low"
            })

        if column in column_info["identifiers"]:
            duplicates = int(series.duplicated().sum())

            if duplicates > 0:
                issues.append({
                    "Column": column,
                    "Issue": "Duplicate Identifier Values",
                    "Count": duplicates,
                    "Affected Rows": duplicates,
                    "Severity": "High"
                })

        if column in column_info["numeric"]:
            negative = int((series < 0).sum())

            if negative > 0:
                issues.append({
                    "Column": column,
                    "Issue": "Negative Numeric Values",
                    "Count": negative,
                    "Affected Rows": negative,
                    "Severity": "Low"
                })

    duplicate_rows = int(data.duplicated().sum())

    if duplicate_rows > 0:
        issues.append({
            "Column": "ALL",
            "Issue": "Duplicate Rows",
            "Count": duplicate_rows,
            "Affected Rows": duplicate_rows,
            "Severity": "Medium"
        })

    validation_report = pd.DataFrame(
        issues,
        columns=[
            "Column", "Issue", "Count",
            "Affected Rows", "Severity"
        ]
    )

    return {
        "column_info": column_info,
        "validation_report": validation_report,
        "total_issues": len(issues)
    }


def advanced_data_validation_engine_v2(data):

    if not isinstance(data, pd.DataFrame):
        raise TypeError("Input must be a DataFrame.")

    if data.empty:
        raise ValueError("Dataset is empty.")

    issues = []

    duplicate_columns = (
        pd.Index([str(c).strip() for c in data.columns]).duplicated()
    )

    if duplicate_columns.any():
        issues.append({
            "Column": "ALL",
            "Issue": "Duplicate Column Names",
            "Count": int(duplicate_columns.sum()),
            "Affected Rows": 0,
            "Severity": "High"
        })

    for column in data.columns:

        series = data[column]
        name = str(column).lower()

        if pd.api.types.is_numeric_dtype(series):
            try:
                infinite_count = int(
                    np.isinf(series).sum()
                )

                if infinite_count > 0:
                    issues.append({
                        "Column": column,
                        "Issue": "Infinite Values",
                        "Count": infinite_count,
                        "Affected Rows": infinite_count,
                        "Severity": "High"
                    })
            except Exception:
                pass

        if any(word in name for word in [
            "date", "time", "timestamp"
        ]):
            converted = pd.to_datetime(
                series,
                errors="coerce"
            )

            invalid = int(
                (series.notna() & converted.isna()).sum()
            )

            if invalid > 0:
                issues.append({
                    "Column": column,
                    "Issue": "Invalid Date Values",
                    "Count": invalid,
                    "Affected Rows": invalid,
                    "Severity": "Medium"
                })

        if (
            pd.api.types.is_object_dtype(series)
            or pd.api.types.is_string_dtype(series)
        ):
            whitespace = int(
                series.astype("string").str.fullmatch(r"\s*").fillna(False).sum()
            )

            if whitespace > 0:
                issues.append({
                    "Column": column,
                    "Issue": "Whitespace Only Values",
                    "Count": whitespace,
                    "Affected Rows": whitespace,
                    "Severity": "Low"
                })

            numeric_keywords = [
                "salary", "price", "income",
                "amount", "quantity", "age", "score"
            ]

            if any(word in name for word in numeric_keywords):
                converted = pd.to_numeric(
                    series,
                    errors="coerce"
                )

                invalid = int(
                    (series.notna() & converted.isna()).sum()
                )

                if invalid > 0:
                    issues.append({
                        "Column": column,
                        "Issue": "Invalid Numeric Text",
                        "Count": invalid,
                        "Affected Rows": invalid,
                        "Severity": "Medium"
                    })

    report = pd.DataFrame(
        issues,
        columns=[
            "Column", "Issue", "Count",
            "Affected Rows", "Severity"
        ]
    )

    return {
        "validation_report": report,
        "total_issues": len(issues)
    }


def create_cleaning_policy(
    fill_numeric="median",
    fill_categorical="mode",
    remove_duplicates=True,
    remove_empty_columns=False,
    remove_constant_columns=False,
    convert_dates=True,
    handle_invalid_numeric="coerce",
    handle_infinite="missing"
):

    if fill_numeric not in ["median", "mean", "none"]:
        raise ValueError("Invalid numeric fill method.")

    if fill_categorical not in ["mode", "unknown", "none"]:
        raise ValueError("Invalid categorical fill method.")

    if handle_invalid_numeric not in ["coerce", "keep"]:
        raise ValueError("Invalid numeric handling method.")

    if handle_infinite not in ["missing", "keep"]:
        raise ValueError("Invalid infinite handling method.")

    return {
        "fill_numeric": fill_numeric,
        "fill_categorical": fill_categorical,
        "remove_duplicates": remove_duplicates,
        "remove_empty_columns": remove_empty_columns,
        "remove_constant_columns": remove_constant_columns,
        "convert_dates": convert_dates,
        "handle_invalid_numeric": handle_invalid_numeric,
        "handle_infinite": handle_infinite
    }


default_cleaning_policy = create_cleaning_policy()


def validate_cleaning_policy(policy):

    if not isinstance(policy, dict):
        raise TypeError("Policy must be a dictionary.")

    required = set(default_cleaning_policy.keys())

    if set(policy.keys()) != required:
        raise ValueError("Policy keys do not match the required keys.")

    if policy["fill_numeric"] not in ["median", "mean"]:
        raise ValueError("Invalid numeric fill method.")

    if policy["fill_categorical"] not in ["mode", "unknown"]:
        raise ValueError("Invalid categorical fill method.")

    boolean_keys = [
        "remove_duplicates",
        "remove_empty_columns",
        "remove_constant_columns",
        "convert_dates"
    ]

    for key in boolean_keys:
        if not isinstance(policy[key], bool):
            raise ValueError(f"{key} must be True or False.")

    if policy["handle_invalid_numeric"] != "coerce":
        raise ValueError("Invalid numeric handling policy.")

    if policy["handle_infinite"] != "missing":
        raise ValueError("Invalid infinite handling policy.")

    return True


def smart_data_cleaning_engine_v5(data, policy):

    data = validate_dataframe(data)
    validate_cleaning_policy(policy)

    original = data.copy(deep=True)
    cleaned = data.copy(deep=True)
    audit = []

    # 1. Convert whitespace-only values to missing
    for column in cleaned.select_dtypes(
        include=["object", "string"]
    ).columns:

        mask = cleaned[column].astype("string").str.fullmatch(
            r"\s*"
        ).fillna(False)

        count = int(mask.sum())

        if count:
            cleaned.loc[mask, column] = np.nan

            audit.append({
                "Column": column,
                "Action": "Whitespace to Missing",
                "Affected Values": count,
                "Reason": "Whitespace-only values converted to missing."
            })

    # 2. Remove exact duplicate rows
    if policy["remove_duplicates"]:

        duplicate_count = int(cleaned.duplicated().sum())

        if duplicate_count:
            cleaned = cleaned.drop_duplicates().copy()

            audit.append({
                "Column": "ALL",
                "Action": "Remove Duplicates",
                "Affected Values": duplicate_count,
                "Reason": "Exact duplicate rows removed."
            })

    # 3. Handle infinite numeric values
    if policy["handle_infinite"] == "missing":

        for column in cleaned.select_dtypes(
            include=[np.number]
        ).columns:

            mask = pd.Series(
                np.isinf(cleaned[column].to_numpy(dtype=float)),
                index=cleaned.index
            )

            count = int(mask.sum())

            if count:
                cleaned.loc[mask, column] = np.nan

                audit.append({
                    "Column": column,
                    "Action": "Infinite to Missing",
                    "Affected Values": count,
                    "Reason": "Infinite values converted to missing."
                })

    # 4. Convert invalid numeric text
    info = smart_column_intelligence_v2(cleaned)

    numeric_keywords = [
        "salary", "price", "income",
        "amount", "quantity", "age", "score"
    ]

    for column in cleaned.columns:

        name = str(column).lower()

        if (
            any(word in name for word in numeric_keywords)
            and column not in info["identifiers"]
            and not pd.api.types.is_numeric_dtype(cleaned[column])
            and policy["handle_invalid_numeric"] == "coerce"
        ):

            converted = pd.to_numeric(
                cleaned[column],
                errors="coerce"
            )

            count = int(
                (cleaned[column].notna() & converted.isna()).sum()
            )

            cleaned[column] = converted

            if count:
                audit.append({
                    "Column": column,
                    "Action": "Invalid Numeric to Missing",
                    "Affected Values": count,
                    "Reason": "Invalid numeric text converted to missing."
                })

    # 5. Convert date columns
    if policy["convert_dates"]:

        for column in cleaned.columns:

            name = str(column).lower()

            if any(word in name for word in [
                "date", "time", "timestamp"
            ]):

                before = cleaned[column].copy()

                converted = pd.to_datetime(
                    before,
                    errors="coerce"
                )

                count = int(
                    (before.notna() & converted.isna()).sum()
                )

                cleaned[column] = converted

                if count:
                    audit.append({
                        "Column": column,
                        "Action": "Invalid Date to NaT",
                        "Affected Values": count,
                        "Reason": "Invalid dates converted to NaT."
                    })

    # 6. Fill numeric missing values
    info = smart_column_intelligence_v2(cleaned)

    for column in info["numeric"]:

        missing = int(cleaned[column].isna().sum())

        if missing == 0 or policy["fill_numeric"] == "none":
            continue

        if policy["fill_numeric"] == "median":
            fill_value = cleaned[column].median()
        else:
            fill_value = cleaned[column].mean()

        if pd.notna(fill_value):
            cleaned[column] = cleaned[column].fillna(fill_value)

            audit.append({
                "Column": column,
                "Action": "Fill Numeric Missing",
                "Affected Values": missing,
                "Reason": f"Missing values filled using {policy['fill_numeric']}."
            })

    # 7. Fill categorical missing values
    info = smart_column_intelligence_v2(cleaned)

    for column in info["categorical"]:

        missing = int(cleaned[column].isna().sum())

        if missing == 0:
            continue

        if policy["fill_categorical"] == "none":
            continue

        if policy["fill_categorical"] == "unknown":
            fill_value = "Unknown"
        else:
            modes = cleaned[column].mode(dropna=True)

            if len(modes) != 1:
                continue

            fill_value = modes.iloc[0]

        cleaned[column] = cleaned[column].fillna(fill_value)

        audit.append({
            "Column": column,
            "Action": "Fill Categorical Missing",
            "Affected Values": missing,
            "Reason": f"Missing values filled using {policy['fill_categorical']}."
        })

    audit_report = pd.DataFrame(
        audit,
        columns=[
            "Column", "Action",
            "Affected Values", "Reason"
        ]
    )

    return {
        "original_data": original,
        "cleaned_data": cleaned,
        "audit_report": audit_report,
        "missing_before": int(original.isna().sum().sum()),
        "missing_after": int(cleaned.isna().sum().sum())
    }


print("UNIVERSAL DATA ENGINE - PART 2 LOADED")
def generate_cleaning_audit_v5(
    original_data,
    cleaning_result,
    policy
):

    cleaned = cleaning_result["cleaned_data"]
    actions = cleaning_result["audit_report"]

    normalized = original_data.copy(deep=True)

    whitespace_masks = {}

    for column in normalized.select_dtypes(
        include=["object", "string"]
    ).columns:

        whitespace_masks[column] = (
            normalized[column]
            .astype("string")
            .str.fullmatch(r"\s*")
            .fillna(False)
        )

        normalized.loc[
            whitespace_masks[column], column
        ] = np.nan

    if policy["remove_duplicates"]:
        duplicate_mask = normalized.duplicated(keep="first")
    else:
        duplicate_mask = pd.Series(
            False,
            index=normalized.index
        )

    dropped_rows = normalized.loc[duplicate_mask]

    report = []

    for column in original_data.columns:

        missing_before = int(
            original_data[column].isna().sum()
        )

        missing_removed_duplicates = int(
            dropped_rows[column].isna().sum()
        )

        column_actions = actions[
            actions["Column"] == column
        ]

        invalid_converted = int(
            column_actions[
                column_actions["Action"].isin([
                    "Whitespace to Missing",
                    "Invalid Numeric to Missing",
                    "Invalid Date to NaT",
                    "Infinite to Missing"
                ])
            ]["Affected Values"].sum()
        )

        values_filled = int(
            column_actions[
                column_actions["Action"].isin([
                    "Fill Numeric Missing",
                    "Fill Categorical Missing"
                ])
            ]["Affected Values"].sum()
        )

        dropped_whitespace = 0

        if column in whitespace_masks:
            dropped_whitespace = int(
                whitespace_masks[column][duplicate_mask].sum()
            )

        invalid_converted = max(
            0,
            invalid_converted - dropped_whitespace
        )

        missing_after = (
            int(cleaned[column].isna().sum())
            if column in cleaned.columns
            else 0
        )

        report.append({
            "Column": column,
            "Missing Before": missing_before,
            "Missing Removed with Duplicates": missing_removed_duplicates,
            "Invalid Values Converted": invalid_converted,
            "Values Actually Filled": values_filled,
            "Missing After": missing_after
        })

    return pd.DataFrame(report)


def generate_verified_business_insights(data):

    data = validate_dataframe(data)

    insights = []

    insights.append(
        f"Dataset contains {len(data)} rows and {len(data.columns)} columns."
    )

    missing = int(data.isnull().sum().sum())
    duplicates = int(data.duplicated().sum())

    insights.append(
        f"Total missing values: {missing}."
    )

    insights.append(
        f"Total duplicate rows: {duplicates}."
    )

    column_info = smart_column_intelligence_v2(data)

    insights.append(
        f"Identifier columns: {len(column_info['identifiers'])}."
    )

    insights.append(
        f"Numeric columns: {len(column_info['numeric'])}."
    )

    insights.append(
        f"Categorical columns: {len(column_info['categorical'])}."
    )

    insights.append(
        f"Datetime columns: {len(column_info['datetime'])}."
    )

    for column in column_info["numeric"]:

        series = data[column].dropna()

        if len(series) == 0:
            continue

        insights.append(
            f"{column}: Minimum = {series.min()}, "
            f"Maximum = {series.max()}, "
            f"Average = {series.mean():.2f}."
        )

    return insights


def generate_verified_analysis(data):

    data = validate_dataframe(data)
    numeric_columns = data.select_dtypes(include=[np.number]).columns

    if len(numeric_columns) > 0:
        numeric_summary = data[numeric_columns].describe().T
    else:
        numeric_summary = pd.DataFrame()

    categorical_columns = data.select_dtypes(
        include=["object", "category", "string"]
    ).columns

    if len(categorical_columns) > 0:
        categorical_summary = data[categorical_columns].describe().T
    else:
        categorical_summary = pd.DataFrame()
    missing_summary = pd.DataFrame({
        "Column": data.columns,
        "Missing Values": data.isna().sum().values,
        "Missing Percentage": (
            data.isna().mean().values * 100
        ).round(2)
    })

    return {
        "dataset_shape": data.shape,
        "column_intelligence": smart_column_intelligence_v2(data),
        "numeric_summary": numeric_summary,
        "categorical_summary": categorical_summary,
        "missing_summary": missing_summary,
        "business_insights": generate_verified_business_insights(data)
    }


def run_universal_data_engine(data, policy=None):

    data = validate_dataframe(data)

    if policy is None:
        policy = create_cleaning_policy()

    validate_cleaning_policy(policy)

    quality_result = universal_data_quality_engine_v4(data)

    advanced_validation = advanced_data_validation_engine_v2(data)

    cleaning_result = smart_data_cleaning_engine_v5(
        data,
        policy
    )

    audit_report = generate_cleaning_audit_v5(
        data,
        cleaning_result,
        policy
    )

    analysis = generate_verified_analysis(
        cleaning_result["cleaned_data"]
    )

    return {
        "original_data": data,
        "quality_result": quality_result,
        "advanced_validation": advanced_validation,
        "cleaning_result": cleaning_result,
        "audit_report": audit_report,
        "analysis": analysis
    }


print("UNIVERSAL DATA ENGINE - PART 3 LOADED")
print("ALL ENGINE FUNCTIONS ARE READY")