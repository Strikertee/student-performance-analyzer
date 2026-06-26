from utils.data_loader import (
    load_data,
    add_computed_columns,
    class_summary,
    subject_summary,
    top_students,
    failing_students,
    build_classrooms,
)
from utils.report import print_class_report, print_dataframe_report, export_report


def main():
    print("\n🎓 STUDENT PERFORMANCE ANALYZER")
    print("=" * 60)


    print("\n[1] Loading data...")
    df = load_data("data/students.csv")
    print(f"    Loaded {len(df)} students.")


    print("[2] Computing averages, grades, ranks...")
    df = add_computed_columns(df)


    print("\n[3] CLASS SUMMARY (GroupBy)")
    print(class_summary(df).to_string())

    print("\n[4] SUBJECT SUMMARY")
    print(subject_summary(df).to_string())

    print("\n[5] TOP 5 STUDENTS OVERALL")
    print(top_students(df, n=5).to_string(index=False))

    print("\n[6] STUDENTS NEEDING ATTENTION")
    failing = failing_students(df)
    if failing.empty:
        print("    All students passed every subject! 🎉")
    else:
        print(failing.to_string(index=False))

   
    print()
    print_dataframe_report(df)

   
    print("\n[7] OOP-BASED CLASS REPORTS")
    classrooms = build_classrooms(df)
    for class_name, classroom in classrooms.items():
        print_class_report(classroom)


    print("\n[8] Exporting report...")
    export_report(df, output_path="reports/report.csv")


if __name__ == "__main__":
    main()
