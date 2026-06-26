"""
utils/data_loader.py
--------------------
Pandas Practice: Loading, cleaning, and transforming data.

UPDATED: Subjects are now detected dynamically from the CSV instead
of being hardcoded. Any column that is NOT one of the fixed metadata
columns (student_id, name, class) is treated as a subject. This means
users can upload a CSV with completely different subjects — e.g.
history, geography, fine_arts — and the app still works.
"""

import pandas as pd
import numpy as np
from models.student import Student, Classroom

# These are the only columns we require by name.
# Everything else in the CSV is assumed to be a subject score column.
METADATA_COLUMNS = {"student_id", "name", "class"}

# Columns added later by add_computed_columns() — must be excluded from
# subject detection, otherwise calling get_subject_columns() AFTER
# add_computed_columns() would mistake "average", "rank", etc. for subjects.
COMPUTED_COLUMNS = {"average", "grade", "passed", "failed_count", "rank"}

PASS_MARK = 50


# ============================================================
# SECTION 0: Detect subjects dynamically
# ============================================================

def get_subject_columns(df: pd.DataFrame) -> list:
    """
    Return the list of subject column names found in this DataFrame.
    Any column NOT in METADATA_COLUMNS or COMPUTED_COLUMNS is treated
    as a subject, as long as it actually contains numeric data.
    """
    excluded = METADATA_COLUMNS | COMPUTED_COLUMNS
    candidate_cols = [col for col in df.columns if col not in excluded]

    # Keep only columns that are (or can be converted to) numeric —
    # this protects against stray text columns being misread as subjects.
    subject_cols = []
    for col in candidate_cols:
        numeric_version = pd.to_numeric(df[col], errors="coerce")
        if numeric_version.notna().sum() > 0:  # at least some valid numbers
            subject_cols.append(col)

    return subject_cols


# ============================================================
# SECTION 1: Raw Data Loading & Cleaning
# ============================================================

def load_data(filepath: str) -> pd.DataFrame:
    """
    Load student CSV and clean it up.
    Works with ANY subject columns — only student_id, name, class
    are required to exist.
    """
    df = pd.read_csv(filepath)
    return clean_dataframe(df)


def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """
    Shared cleaning logic, used by both load_data() (file path version)
    and the Streamlit app (which reads an uploaded file directly).
    """
    # Strip whitespace from string columns
    df["name"] = df["name"].astype(str).str.strip()
    df["class"] = df["class"].astype(str).str.strip()

    # Drop rows where student_id or name is missing
    df.dropna(subset=["student_id", "name"], inplace=True)

    # Detect subject columns dynamically
    subject_cols = get_subject_columns(df)
    if not subject_cols:
        raise ValueError("No numeric subject columns found in this file.")

    # Coerce subject columns to numeric, fill missing with 0, cast to int
    for col in subject_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0).astype(int)

    return df


# ============================================================
# SECTION 2: Pandas Transformations
# ============================================================

def add_computed_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Add average, grade, and pass/fail columns using Pandas.
    Automatically uses whichever subject columns are present.
    """
    subject_cols = get_subject_columns(df)

    # Average score per student (NumPy mean along axis=1)
    df["average"] = df[subject_cols].mean(axis=1).round(2)

    # Grade using apply + custom function
    df["grade"] = df["average"].apply(assign_grade)

    # Pass/Fail: passed if ALL subjects >= PASS_MARK
    df["passed"] = df[subject_cols].apply(lambda row: all(row >= PASS_MARK), axis=1)

    # Number of failed subjects
    df["failed_count"] = df[subject_cols].apply(lambda row: sum(row < PASS_MARK), axis=1)

    # Rank within class (higher average = better rank)
    df["rank"] = df.groupby("class")["average"].rank(ascending=False, method="min").astype(int)

    return df


def assign_grade(avg: float) -> str:
    """Map average score to letter grade."""
    if avg >= 70:
        return "A"
    elif avg >= 60:
        return "B"
    elif avg >= 50:
        return "C"
    elif avg >= 40:
        return "D"
    else:
        return "F"


# ============================================================
# SECTION 3: Aggregation & GroupBy
# ============================================================

def class_summary(df: pd.DataFrame) -> pd.DataFrame:
    """
    GroupBy practice: summarize stats per class.
    """
    summary = df.groupby("class").agg(
        total_students=("student_id", "count"),
        class_average=("average", "mean"),
        highest_score=("average", "max"),
        lowest_score=("average", "min"),
        std_deviation=("average", "std"),
        pass_count=("passed", "sum"),
    ).round(2)

    summary["fail_count"] = summary["total_students"] - summary["pass_count"]
    summary["pass_rate_%"] = ((summary["pass_count"] / summary["total_students"]) * 100).round(1)

    return summary


def subject_summary(df: pd.DataFrame) -> pd.DataFrame:
    """
    Per-subject statistics across all students.
    Automatically adapts to whichever subjects are present in df.
    """
    subject_cols = get_subject_columns(df)
    summary = df[subject_cols].agg(["mean", "std", "min", "max"]).round(2)
    summary.loc["pass_rate_%"] = (df[subject_cols] >= PASS_MARK).mean() * 100
    return summary


def top_students(df: pd.DataFrame, n: int = 5) -> pd.DataFrame:
    """Return top N students overall by average."""
    return df.nlargest(n, "average")[["student_id", "name", "class", "average", "grade", "rank"]]


def failing_students(df: pd.DataFrame) -> pd.DataFrame:
    """Return all students who failed at least one subject."""
    return df[df["passed"] == False][["student_id", "name", "class", "average", "grade", "failed_count"]]


# ============================================================
# SECTION 4: Bridge to OOP — Build Student/Classroom Objects
# ============================================================

def build_classrooms(df: pd.DataFrame) -> dict:
    """
    Convert Pandas DataFrame rows → Student objects → Classroom objects.
    Uses whichever subject columns are present in this DataFrame.
    """
    subject_cols = get_subject_columns(df)
    classrooms = {}

    for class_name, group in df.groupby("class"):
        students = []
        for _, row in group.iterrows():
            scores = {col: int(row[col]) for col in subject_cols}
            student = Student(
                student_id=row["student_id"],
                name=row["name"],
                class_name=class_name,
                scores=scores
            )
            students.append(student)

        classrooms[class_name] = Classroom(class_name=class_name, students=students)

    return classrooms
