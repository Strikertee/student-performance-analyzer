# 🎓 Student Performance Analyzer

A practice project covering Python fundamentals, OOP, NumPy, and Pandas.

## Project Structure

```
student_analyzer/
│
├── data/
│   └── students.csv          ← Raw student score data
│
├── models/
│   └── student.py            ← OOP: Student + Classroom classes
│
├── utils/
│   ├── data_loader.py        ← Pandas: loading, cleaning, aggregation
│   └── report.py             ← Functions: formatting and output
│
├── reports/
│   └── report.csv            ← Generated after running main.py
│
├── main.py                   ← Entry point — run this
└── README.md
```

## How to Run

```bash
cd student_analyzer
python main.py
```

## What You're Practicing

| File | Concepts |
|---|---|
| `models/student.py` | Classes, `__init__`, properties, methods, `@property` |
| `utils/data_loader.py` | `pd.read_csv`, `.apply()`, `.groupby()`, `.agg()`, NumPy on DataFrames |
| `utils/report.py` | Functions, f-strings, string formatting |
| `main.py` | Putting it all together, program flow |

## Extension Challenges (do these after the basics work)

1. **Add a search function** — find a student by name or ID
2. **Add a `Teacher` class** — with methods to add/remove students
3. **Filter by grade** — show all students who got grade A
4. **Load multiple CSVs** — merge JSS3 and SSS1 into one DataFrame using `pd.concat()`
5. **Add Matplotlib** — plot subject averages as a bar chart
6. **Build a Streamlit UI** — turn this into a web dashboard (your next step!)

## Next Step → Streamlit

Once this works, your Streamlit version will just be:
- A file uploader for the CSV
- Dropdowns to filter by class/grade
- Tables from your existing Pandas functions
- Charts from Matplotlib/Seaborn

Most of the hard work is already done here.
