"""
models/student.py
-----------------
OOP Practice: Student and Classroom classes.
This is the core of the project — study how __init__, methods,
properties, and class methods work here.
"""

import numpy as np


class Student:
    """Represents a single student and their scores."""

    # NOTE: Subjects are no longer hardcoded here. Each Student's
    # subjects come from whatever keys exist in their `scores` dict,
    # so this class works with ANY set of subjects from any CSV.
    PASS_MARK = 50  # Class-level constant

    def __init__(self, student_id: str, name: str, class_name: str, scores: dict):
        """
        Args:
            student_id: e.g. "S001"
            name: Full name
            class_name: e.g. "JSS3"
            scores: dict of {subject: score}
        """
        self.student_id = student_id
        self.name = name
        self.class_name = class_name
        self.scores = scores  # {"math": 78, "english": 65, ...}

    # ---- Properties (computed attributes) ----

    @property
    def score_values(self) -> np.ndarray:
        """Return scores as a NumPy array for fast computation."""
        return np.array(list(self.scores.values()))

    @property
    def average(self) -> float:
        """Mean score across all subjects."""
        return float(np.mean(self.score_values))

    @property
    def highest(self) -> float:
        return float(np.max(self.score_values))

    @property
    def lowest(self) -> float:
        return float(np.min(self.score_values))

    @property
    def grade(self) -> str:
        """Return letter grade based on average."""
        avg = self.average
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

    @property
    def passed(self) -> bool:
        """True if student passed ALL subjects."""
        return all(score >= self.PASS_MARK for score in self.scores.values())

    @property
    def failed_subjects(self) -> list:
        """List of subjects the student failed."""
        return [subj for subj, score in self.scores.items() if score < self.PASS_MARK]

    # ---- Methods ----

    def subject_score(self, subject: str) -> int:
        """Get score for a specific subject."""
        if subject not in self.scores:
            raise ValueError(f"Subject '{subject}' not found. Valid: {list(self.scores.keys())}")
        return self.scores[subject]

    def performance_summary(self) -> str:
        """Return a readable summary string for this student."""
        status = "PASSED" if self.passed else f"FAILED ({', '.join(self.failed_subjects)})"
        return (
            f"[{self.student_id}] {self.name} | Class: {self.class_name} | "
            f"Avg: {self.average:.1f} | Grade: {self.grade} | {status}"
        )

    def __repr__(self):
        return f"Student(id={self.student_id}, name={self.name}, avg={self.average:.1f})"


# ============================================================

class Classroom:
    """
    Represents a collection of students (a class arm).
    Shows how OOP works at a higher level — a class that
    contains and manages other objects.
    """

    def __init__(self, class_name: str, students: list[Student]):
        self.class_name = class_name
        self.students = students  # List of Student objects

    # ---- Class stats using NumPy ----

    def class_averages(self) -> np.ndarray:
        """Return array of each student's average."""
        return np.array([s.average for s in self.students])

    def subject_averages(self) -> dict:
        """Return mean score per subject across all students.
        Uses the actual subject keys present in the data (from the
        first student) instead of a hardcoded list — this way it
        works with any set of subjects the user's CSV contains."""
        if not self.students:
            return {}
        all_scores = np.array([list(s.scores.values()) for s in self.students])
        subjects = list(self.students[0].scores.keys())
        return {subj: float(np.mean(all_scores[:, i])) for i, subj in enumerate(subjects)}

    def class_std(self) -> float:
        """Standard deviation of class averages."""
        return float(np.std(self.class_averages()))

    # ---- Filtering methods ----

    def top_performers(self, n: int = 3) -> list[Student]:
        """Return top N students by average score."""
        return sorted(self.students, key=lambda s: s.average, reverse=True)[:n]

    def failing_students(self) -> list[Student]:
        """Return students who failed at least one subject."""
        return [s for s in self.students if not s.passed]

    def students_by_grade(self, grade: str) -> list[Student]:
        """Filter students by letter grade."""
        return [s for s in self.students if s.grade == grade]

    # ---- Ranking ----

    def rank(self, student: Student) -> int:
        """Return a student's rank in the class (1 = best)."""
        sorted_students = sorted(self.students, key=lambda s: s.average, reverse=True)
        return sorted_students.index(student) + 1

    def __repr__(self):
        return f"Classroom(class={self.class_name}, students={len(self.students)})"
