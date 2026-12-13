
from agent.course_agent import (
    detect_requested_semester,
    get_semester_subjects,
    format_semester_answer,
)

tests = [
    ("CSE 1-1 subjects", (1, 1)),
    ("CSE 1st year 2nd semester subjects", (1, 2)),
    ("CSE subjects in 3rd semester", (2, 1)),
    ("CSE 5th semester subjects", (3, 1)),
    ("CSE semester 8 subjects", (4, 2)),
    ("CSE eighth semester subjects", (4, 2)),
]

print("\n========== SEMESTER DETECTION TESTS ==========\n")

for question, expected in tests:
    actual = detect_requested_semester(question)
    status = "PASS" if actual == expected else "FAIL"

    print(f"{status}: {question}")
    print(f"Expected: {expected} | Actual: {actual}\n")

print("\n========== CSE SUBJECT RETRIEVAL TESTS ==========\n")

for year, semester in [
    (1, 1), (1, 2),
    (2, 1), (2, 2),
    (3, 1), (3, 2),
    (4, 1), (4, 2),
]:
    subjects = get_semester_subjects("cse", year, semester)

    if subjects:
        print(f"PASS: CSE {year}-{semester}")
        print(f"Total subjects: {len(subjects)}")
        print(format_semester_answer(
            "cse", year, semester, subjects
        ))
    else:
        print(f"FAIL: CSE {year}-{semester} - No subjects found")

    print("-" * 60)
