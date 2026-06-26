import pandas as pd
from models.student import Classroom


def print_separator(char="=", length=60):
    print(char * length)


def print_class_report(classroom: Classroom):
    """Print a full report for one classroom using OOP objects."""
    print_separator()
    print(f"  CLASS REPORT: {classroom.class_name}")
    print_separator()

    avgs = classroom.subject_averages()
    print("\n📊 Subject Averages:")
    for subj, avg in avgs.items():
        bar = "█" * int(avg / 5)  # simple ASCII bar chart
        print(f"  {subj:<15} {avg:>5.1f}  {bar}")

    print(f"\n📈 Class Std Deviation: {classroom.class_std():.2f}")

    print(f"\n🏆 Top 3 Students:")
    for i, student in enumerate(classroom.top_performers(3), 1):
        rank_label = ["🥇", "🥈", "🥉"][i - 1]
        print(f"  {rank_label} {student.name} — Avg: {student.average:.1f} | Grade: {student.grade}")

    failing = classroom.failing_students()
    if failing:
        print(f"\n⚠️  Students Needing Attention ({len(failing)}):")
        for s in failing:
            print(f"  • {s.name} — Failed: {', '.join(s.failed_subjects)}")
    else:
        print("\n✅ All students passed!")

    print_separator()


def print_dataframe_report(df: pd.DataFrame):
    """Print a summary using the Pandas DataFrame."""
    print_separator()
    print("  FULL STUDENT REPORT (Pandas View)")
    print_separator()

    display_cols = ["student_id", "name", "class", "average", "grade", "passed", "rank"]
    print(df[display_cols].to_string(index=False))

    print_separator()


def export_report(df: pd.DataFrame, output_path: str = "reports/report.csv"):
    """Export the processed DataFrame to CSV."""
    df.to_csv(output_path, index=False)
    print(f"✅ Report exported to {output_path}")
