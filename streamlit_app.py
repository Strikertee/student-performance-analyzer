"""
streamlit_app.py
-----------------
Web dashboard version of the Student Performance Analyzer.
Run with: streamlit run streamlit_app.py

Reuses the exact same functions from utils/data_loader.py and
models/student.py — no duplicate logic, just a new interface.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import streamlit as st
import pandas as pd
import plotly.express as px

from utils.data_loader import (
    clean_dataframe,
    get_subject_columns,
    add_computed_columns,
    class_summary,
    subject_summary,
    top_students,
    failing_students,
    build_classrooms,
)

# Only these 3 columns are strictly required by name.
# Any other numeric column is automatically treated as a subject —
# users can upload CSVs with completely different subjects.
REQUIRED_METADATA_COLUMNS = {"student_id", "name", "class"}

# ──────────────────────────────────────────────────────────────
# Page config — must be the first Streamlit call
# ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Student Performance Analyzer",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.title("🎓 Student Performance Analyzer")
st.caption("Upload a CSV of student scores to generate a full performance dashboard.")

# ──────────────────────────────────────────────────────────────
# Sidebar — file upload + sample template
# ──────────────────────────────────────────────────────────────
with st.sidebar:
    st.header("📁 Data")
    uploaded_file = st.file_uploader("Upload student CSV", type=["csv"])

    st.divider()
    st.caption("Don't have a file ready?")
    try:
        with open("data/students.csv", "rb") as f:
            st.download_button(
                "⬇️ Download sample template",
                f,
                file_name="students_template.csv",
                use_container_width=True,
            )
    except FileNotFoundError:
        st.caption("(Sample template not found in data/)")

# ──────────────────────────────────────────────────────────────
# Main logic — only runs once a file is uploaded
# ──────────────────────────────────────────────────────────────
if uploaded_file is None:
    st.info("👆 Upload a CSV file using the sidebar to get started.")
    st.markdown("""
    **Required columns:** `student_id, name, class`

    Plus **any number of subject columns** with numeric scores —
    e.g. `math, english, science` or `history, geography, fine_arts`.
    Whatever subjects your CSV has, the app will detect and use them.
    """)
    st.stop()  # halts execution here until a file is uploaded

# Load the uploaded file
try:
    df = pd.read_csv(uploaded_file)
except Exception as e:
    st.error(f"Could not read this file: {e}")
    st.stop()

# Validate required metadata columns
missing = REQUIRED_METADATA_COLUMNS - set(df.columns)
if missing:
    st.error(f"Your CSV is missing required columns: {', '.join(missing)}")
    st.stop()

# Clean + detect subjects dynamically, then process
try:
    df = clean_dataframe(df)
except ValueError as e:
    st.error(str(e))
    st.stop()

subject_cols = get_subject_columns(df)
df = add_computed_columns(df)

st.success(
    f"✅ Loaded {len(df)} students across {df['class'].nunique()} class(es) "
    f"with {len(subject_cols)} subject(s): {', '.join(subject_cols)}"
)

# ──────────────────────────────────────────────────────────────
# Sidebar filters (now that data is loaded)
# ──────────────────────────────────────────────────────────────
with st.sidebar:
    st.divider()
    st.header("🔍 Filters")
    class_options = sorted(df["class"].unique())
    selected_classes = st.multiselect("Class", class_options, default=class_options)
    min_avg = st.slider("Minimum average", 0, 100, 0)

filtered = df[df["class"].isin(selected_classes) & (df["average"] >= min_avg)]

if filtered.empty:
    st.warning("No students match the current filters.")
    st.stop()

# ──────────────────────────────────────────────────────────────
# KPI row
# ──────────────────────────────────────────────────────────────
k1, k2, k3, k4 = st.columns(4)
k1.metric("Total Students", len(filtered))
k2.metric("Class Average", f"{filtered['average'].mean():.1f}")
pass_rate = (filtered["passed"].sum() / len(filtered)) * 100
k3.metric("Pass Rate", f"{pass_rate:.0f}%")
k4.metric("Top Score", f"{filtered['average'].max():.1f}")

st.divider()

# ──────────────────────────────────────────────────────────────
# Tabs — Overview / By Class / Individual Students
# ──────────────────────────────────────────────────────────────
tab1, tab2, tab3 = st.tabs(["📊 Overview", "🏫 By Class", "👤 Students"])

with tab1:
    c1, c2 = st.columns(2)
    with c1:
        fig = px.histogram(filtered, x="average", nbins=10, title="Score Distribution")
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        fig2 = px.box(filtered, x="class", y="average", title="Scores by Class")
        st.plotly_chart(fig2, use_container_width=True)

    st.subheader("Subject Averages")
    subj_avg = subject_summary(filtered).loc["mean"].drop("pass_rate_%", errors="ignore")
    fig3 = px.bar(x=subj_avg.index, y=subj_avg.values, labels={"x": "Subject", "y": "Average Score"})
    st.plotly_chart(fig3, use_container_width=True)

with tab2:
    st.subheader("Class Summary")
    st.dataframe(class_summary(filtered), use_container_width=True)

    classrooms = build_classrooms(filtered)
    for class_name, classroom in classrooms.items():
        with st.expander(f"📋 {class_name} — Detailed Report"):
            avgs = classroom.subject_averages()
            avg_df = pd.DataFrame(avgs.items(), columns=["Subject", "Average"])
            fig4 = px.bar(avg_df, x="Subject", y="Average", title=f"{class_name} Subject Averages")
            st.plotly_chart(fig4, use_container_width=True)

            st.write(f"**Standard Deviation:** {classroom.class_std():.2f}")

            st.write("**🏆 Top 3 Performers:**")
            for i, student in enumerate(classroom.top_performers(3), 1):
                medal = ["🥇", "🥈", "🥉"][i - 1]
                st.write(f"{medal} {student.name} — Avg: {student.average:.1f} ({student.grade})")

            failing = classroom.failing_students()
            if failing:
                st.write(f"**⚠️ Needs Attention ({len(failing)}):**")
                for s in failing:
                    st.write(f"• {s.name} — Failed: {', '.join(s.failed_subjects)}")
            else:
                st.write("✅ All students passed!")

with tab3:
    sub1, sub2 = st.tabs(["Top Students", "Failing Students"])
    with sub1:
        n = st.slider("Show top N students", 1, min(20, len(filtered)), 5)
        st.dataframe(top_students(filtered, n=n), use_container_width=True, hide_index=True)
    with sub2:
        fail_df = failing_students(filtered)
        if fail_df.empty:
            st.success("🎉 No students are failing!")
        else:
            st.dataframe(fail_df, use_container_width=True, hide_index=True)

st.divider()

# ──────────────────────────────────────────────────────────────
# Full data table + export
# ──────────────────────────────────────────────────────────────
st.subheader("📋 Full Student Records")
st.dataframe(filtered, use_container_width=True, hide_index=True)

csv_data = filtered.to_csv(index=False).encode("utf-8")
st.download_button(
    "⬇️ Download processed report as CSV",
    csv_data,
    file_name="student_report.csv",
    mime="text/csv",
)
