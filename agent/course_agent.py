
from pathlib import Path
import re

from rag.retriever import search_documents


# =====================================================
# 1. CONFIGURATION
# =====================================================

BRANCH_FILES = {
    "cse": "cse.txt",
    "aiml": "aiml.txt",
    "ece": "ece.txt",
    "mechanical": "mechanical.txt",
    "civil": "civil.txt"
}

BRANCH_NAMES = {
    "cse": "Computer Science and Engineering",
    "aiml": "Computer Science and Engineering (AI & ML)",
    "ece": "Electronics and Communication Engineering",
    "mechanical": "Mechanical Engineering",
    "civil": "Civil Engineering"
}

COMPARISON_KEYS = {
    frozenset(["cse", "aiml"]): "CSE_VS_AIML",
    frozenset(["cse", "ece"]): "CSE_VS_ECE",
    frozenset(["cse", "mechanical"]): "CSE_VS_MECHANICAL",
    frozenset(["cse", "civil"]): "CSE_VS_CIVIL",
    frozenset(["aiml", "ece"]): "AIML_VS_ECE",
    frozenset(["aiml", "mechanical"]): "AIML_VS_MECHANICAL",
    frozenset(["aiml", "civil"]): "AIML_VS_CIVIL",
    frozenset(["ece", "mechanical"]): "ECE_VS_MECHANICAL",
    frozenset(["ece", "civil"]): "ECE_VS_CIVIL",
    frozenset(["mechanical", "civil"]): "MECHANICAL_VS_CIVIL"
}


# =====================================================
# 2. TEXT NORMALIZATION
# =====================================================

def normalize_text(text):

    text = str(text).lower()
    text = text.replace("&", " and ")
    text = re.sub(r"[^a-z0-9]+", " ", text)
    text = re.sub(r"\s+", " ", text)

    return text.strip()


# =====================================================
# 3. FORMAT SEARCH RESULTS
# =====================================================

def format_search_results(results):
    """
    Converts search results into readable text.
    Handles strings, dictionaries and document objects.
    """

    if not results:
        return ""

    if isinstance(results, (str, dict)):
        results = [results]

    formatted = []

    for item in results:

        if isinstance(item, str):
            answer = item.strip()

        elif isinstance(item, dict):

            answer = ""

            for key in [
                "answer",
                "response",
                "content",
                "text",
                "page_content",
                "document"
            ]:

                value = item.get(key)

                if isinstance(value, str) and value.strip():
                    answer = value.strip()
                    break

                if isinstance(value, dict):

                    nested_text = (
                        value.get("page_content")
                        or value.get("content")
                        or value.get("text")
                    )

                    if isinstance(nested_text, str) and nested_text.strip():
                        answer = nested_text.strip()
                        break

                if hasattr(value, "page_content"):
                    answer = str(value.page_content).strip()
                    break

            if not answer:

                string_values = [
                    str(value).strip()
                    for value in item.values()
                    if isinstance(value, str) and value.strip()
                ]

                answer = "\n".join(string_values)

        elif hasattr(item, "page_content"):
            answer = str(item.page_content).strip()

        else:
            answer = str(item).strip()

        if answer:
            formatted.append(answer)

    return "\n\n".join(formatted)


# =====================================================
# 4. EXTRACT ACTUAL USER QUESTION
# =====================================================

def extract_actual_question(question):

    lines = str(question).splitlines()
    actual_lines = []

    for line in lines:

        line = line.strip()

        if not line:
            continue

        if line.startswith("#"):
            continue

        actual_lines.append(line)

    return " ".join(actual_lines).strip()


# =====================================================
# 5. SEMESTER-WISE SUBJECT RETRIEVAL
# =====================================================

ROMAN_NUMERALS = {
    1: "I",
    2: "II",
    3: "III",
    4: "IV"
}

ORDINAL_WORDS = {
    "first": 1,
    "second": 2,
    "third": 3,
    "fourth": 4,
    "fifth": 5,
    "sixth": 6,
    "seventh": 7,
    "eighth": 8
}


def detect_requested_semester(question):
    """
    Detects year and semester from student questions.

    Examples:
    CSE 1-1 subjects
    CSE 2-2 subjects
    CSE first year second semester
    CSE subjects in 5th semester
    """

    raw_text = str(question).lower()
    text = normalize_text(question)

    # Format: 1-1, 2-2, 3-1, 4-2
    # Use raw text because normalize_text removes hyphens.
    match = re.search(
        r"\b([1-4])\s*[-/]\s*([1-2])\b",
        raw_text
    )

    if match:
        return int(match.group(1)), int(match.group(2))

    # Format: 1st year 2nd semester
    match = re.search(
        r"\b([1-4])(?:st|nd|rd|th)\s+year\b.*?"
        r"\b([1-2])(?:st|nd)\s+(?:semester|sem)\b",
        raw_text
    )

    if match:
        return int(match.group(1)), int(match.group(2))

    # Format: first year second semester
    match = re.search(
        r"\b(first|second|third|fourth)\s+year\b.*?"
        r"\b(first|second)\s+(?:semester|sem)\b",
        text
    )

    if match:
        return (
            ORDINAL_WORDS[match.group(1)],
            ORDINAL_WORDS[match.group(2)]
        )

    # Format: 5th semester, semester 5, 5th sem
    match = re.search(
        r"\b([1-8])(?:st|nd|rd|th)?\s+semester\b|"
        r"\bsemester\s+([1-8])\b|"
        r"\b([1-8])(?:st|nd|rd|th)?\s+sem\b",
        raw_text
    )

    if match:

        number = int(
            next(group for group in match.groups() if group)
        )

        return (
            (number - 1) // 2 + 1,
            (number - 1) % 2 + 1
        )

    # Format: fifth semester, eighth semester
    match = re.search(
        r"\b(first|second|third|fourth|fifth|sixth|seventh|eighth)"
        r"\s+(?:semester|sem)\b",
        text
    )

    if match:

        number = ORDINAL_WORDS[match.group(1)]

        return (
            (number - 1) // 2 + 1,
            (number - 1) % 2 + 1
        )

    return None


def get_semester_subjects(branch, year, semester):
    """
    Reads the exact semester section from the selected
    branch knowledge-base file.
    """

    if branch not in BRANCH_FILES:
        return None

    if year not in ROMAN_NUMERALS:
        return None

    if semester not in ROMAN_NUMERALS:
        return None

    filename = BRANCH_FILES[branch]

    file_path = (
        Path(__file__).resolve().parents[1]
        / "documents"
        / "officials"
        / "course"
        / filename
    )

    if not file_path.exists():

        print("COURSE FILE NOT FOUND:", file_path)
        return None

    content = file_path.read_text(encoding="utf-8")

    year_roman = ROMAN_NUMERALS[year]
    semester_roman = ROMAN_NUMERALS[semester]

    heading_pattern = (
        rf"^\s*(?:\d+\s*[\.)]\s*)?{year_roman}\s+YEAR\s*[-–]\s*"
        rf"SEMESTER\s+{semester_roman}\s*$"
    )

    heading_match = re.search(
        heading_pattern,
        content,
        flags=re.IGNORECASE | re.MULTILINE
    )

    if not heading_match:

        print(
            "SEMESTER HEADING NOT FOUND:",
            year_roman,
            semester_roman
        )

        return None

    remaining_content = content[heading_match.end():]

    boundary_pattern = (
        r"^[ \t]*(?:\d+\s*[\.)]\s*)?(?:"
        r"(?:I|II|III|IV)\s+YEAR\s*[-?]\s*SEMESTER\s+(?:I|II)"
        r"|IMPORTANT\s+COURSE\s+STRUCTURE\s+NOTES"
        r"|SOURCE\s+INFORMATION"
        r")"
        r"|^[ \t]*(?:\d+\s*[\.)]\s*)?(?:PROFESSIONAL\s+ELECTIVES|PROFESSIONAL\s+ELECTIVE\s+SUBJECTS)[ \t]*$"
        r"|^[ \t]*(?:PROFESSIONAL\s+ELECTIVE|OPEN\s+ELECTIVE)"
        r"[ \t]*(?:[-?][ \t]*[IVX]+)?[ \t]*$"
    )

    boundary_match = re.search(
        boundary_pattern,
        remaining_content,
        flags=re.IGNORECASE | re.MULTILINE
    )

    if boundary_match:
        section = remaining_content[:boundary_match.start()]
    else:
        section = remaining_content

    subjects = []

    for line in section.splitlines():

        line = line.strip()

        match = re.match(
            r"^\d+\s*[\.)]\s*(.+?)\s*$",
            line
        )

        if match:
            subjects.append(match.group(1).strip())

    print(
        "SEMESTER SUBJECTS FOUND:",
        branch,
        year,
        semester,
        len(subjects)
    )

    return subjects if subjects else None


def format_semester_answer(branch, year, semester, subjects):

    branch_name = BRANCH_NAMES[branch]

    year_name = {
        1: "First",
        2: "Second",
        3: "Third",
        4: "Fourth"
    }[year]

    semester_name = ROMAN_NUMERALS[semester]

    answer = (
        f"### {branch_name} - {year_name} Year, "
        f"Semester {semester_name}\n\n"
        f"**Subjects and practical courses:**\n\n"
    )

    for index, subject in enumerate(subjects, start=1):
        answer += f"{index}. {subject}\n"

    answer += (
        f"\n**Total listed entries: {len(subjects)}**\n\n"
        "Source: Branch-specific JNTUH R22 course structure."
    )

    return answer


# =====================================================
# 6. DETECT ENGINEERING BRANCHES
# =====================================================

def detect_branches(query):

    text = normalize_text(query)

    branch_patterns = {
        "aiml": [
            r"\bartificial intelligence and machine learning\b",
            r"\bai and ml\b",
            r"\baiml\b"
        ],

        "cse": [
            r"\bcomputer science and engineering\b",
            r"\bcomputer science\b",
            r"\bcse\b"
        ],

        "ece": [
            r"\belectronics and communication engineering\b",
            r"\belectronics and communication\b",
            r"\bece\b"
        ],

        "mechanical": [
            r"\bmechanical engineering\b",
            r"\bmechanical\b",
            r"\bmech\b"
        ],

        "civil": [
            r"\bcivil engineering\b",
            r"\bcivil\b"
        ]
    }

    combined_patterns = [
        r"\bcse\s+ai and ml\b",
        r"\bcse\s+aiml\b",
        r"\bcse\s+artificial intelligence and machine learning\b",
        r"\bcomputer science and engineering\s+ai and ml\b",
        r"\bcomputer science and engineering\s+artificial intelligence and machine learning\b"
    ]

    combined_positions = []

    for pattern in combined_patterns:

        match = re.search(pattern, text)

        if match:
            combined_positions.append(
                (match.start(), match.end())
            )

    found = []

    for branch, patterns in branch_patterns.items():

        for pattern in patterns:

            for match in re.finditer(pattern, text):

                start = match.start()

                if branch == "cse":

                    inside_combined = any(
                        start == combined_start
                        for combined_start, combined_end
                        in combined_positions
                    )

                    if inside_combined:
                        continue

                found.append((start, branch))

    found.sort(key=lambda item: item[0])

    result = []

    for _, branch in found:

        if branch not in result:
            result.append(branch)

    return result


# =====================================================
# 7. GET EXACT COMPARISON SECTION
# =====================================================

def get_comparison_section(branches):

    comparison_file = (
        Path(__file__).resolve().parents[1]
        / "documents"
        / "officials"
        / "course"
        / "branch_comparison.txt"
    )

    if not comparison_file.exists():

        print("COMPARISON FILE NOT FOUND:", comparison_file)
        return None

    content = comparison_file.read_text(encoding="utf-8")

    target_key = COMPARISON_KEYS.get(
        frozenset(branches[:2])
    )

    if not target_key:

        print("NO COMPARISON KEY FOR:", branches)
        return None

    print("SEARCHING COMPARISON KEY:", target_key)

    sections = re.split(
        r"(?m)^SECTION\s+\d+\s*:\s*",
        content
    )

    for section in sections:

        match = re.search(
            r"(?m)^COMPARISON_KEY:\s*([A-Z_]+)\s*$",
            section
        )

        if match and match.group(1).strip() == target_key:

            print("EXACT COMPARISON SECTION FOUND:", target_key)

            return section.strip()

    print("COMPARISON KEY NOT FOUND:", target_key)

    return None


# =====================================================
# 8. SOURCE BRANCH LABEL
# =====================================================

def get_source_branch_label(branch):

    return {
        "cse": "CSE",
        "aiml": "CSE (AI & ML)",
        "ece": "ECE",
        "mechanical": "MECHANICAL",
        "civil": "CIVIL"
    }.get(branch)


# =====================================================
# 9. EXTRACT MAIN DIFFERENCE
# =====================================================

def extract_main_difference(section):

    match = re.search(
        r"(?ms)^MAIN DIFFERENCE:\s*(.*?)"
        r"(?=^ACADEMIC DIFFERENCES:)",
        section
    )

    if not match:
        return ""

    return " ".join(
        line.strip()
        for line in match.group(1).splitlines()
        if line.strip()
    )


# =====================================================
# 10. EXTRACT ACADEMIC TOPICS
# =====================================================

def extract_academic_topics(section):

    match = re.search(
        r"(?ms)^ACADEMIC DIFFERENCES:\s*(.*?)"
        r"(?=^SUMMARY:|\Z)",
        section
    )

    if not match:
        return []

    academic_text = match.group(1)

    topic_matches = list(
        re.finditer(
            r"(?m)^\s*\d+\.\s+(.+?)\s*$",
            academic_text
        )
    )

    topics = []

    for index, topic_match in enumerate(topic_matches):

        start = topic_match.end()

        if index + 1 < len(topic_matches):
            end = topic_matches[index + 1].start()
        else:
            end = len(academic_text)

        topics.append({
            "name": topic_match.group(1).strip(),
            "content": academic_text[start:end].strip()
        })

    return topics


# =====================================================
# 11. EXTRACT BRANCH BULLETS
# =====================================================

def extract_branch_bullets(block, branch):

    label = get_source_branch_label(branch)

    if not label:
        return []

    lines = block.splitlines()

    collecting = False
    items = []

    for line in lines:

        stripped = line.strip()

        if re.fullmatch(
            re.escape(label) + r"\s*:",
            stripped,
            flags=re.IGNORECASE
        ):

            collecting = True
            continue

        if collecting and re.fullmatch(
            r"[A-Z][A-Z &()]*\s*:",
            stripped,
            flags=re.IGNORECASE
        ):
            break

        if collecting and stripped.startswith(("-", "•")):

            item = stripped.lstrip("-• ").strip()

            if item:
                items.append(item)

    return items


# =====================================================
# 12. EXTRACT SUMMARY
# =====================================================

def extract_comparison_summary(section):

    match = re.search(
        r"(?ms)^SUMMARY:\s*(.*?)"
        r"(?=^={5,}|\Z)",
        section
    )

    if not match:
        return ""

    return "\n".join(
        line.strip()
        for line in match.group(1).splitlines()
        if line.strip()
    )


# =====================================================
# 13. EXTRACT EXPLICIT SIMILARITIES
# =====================================================

def extract_similarities(section):
    """
    Extracts only explicitly documented similarities
    from the selected branch-pair comparison section.

    Supports:
        SIMILARITIES:
        SIMILARITIES
        ### SIMILARITIES
        **SIMILARITIES:**

    Stops before SUMMARY, ACADEMIC DIFFERENCES,
    or the next section separator.
    """

    if not section:
        return ""

    lines = section.splitlines()

    start_index = None
    end_index = len(lines)

    for index, line in enumerate(lines):

        clean = line.strip()

        clean = re.sub(
            r"^#{1,6}\s*",
            "",
            clean
        )

        clean = clean.strip("*_ ")
        clean = clean.rstrip(":：").strip()

        heading = normalize_text(clean)

        if heading in [
            "similarities",
            "similarity",
            "common features",
            "common points",
            "shared features"
        ]:

            start_index = index + 1
            continue

        if start_index is not None:

            if heading in [
                "summary",
                "academic differences",
                "academic difference",
                "main difference",
                "key difference",
                "differences",
                "conclusion"
            ]:

                end_index = index
                break

            if re.match(r"^={5,}$", clean):
                end_index = index
                break

            if re.match(
                r"^SECTION\s+\d+\s*:",
                clean,
                re.IGNORECASE
            ):
                end_index = index
                break

    if start_index is None:
        print("NO EXPLICIT SIMILARITIES SECTION FOUND")
        return ""

    similarities = "\n".join(
        line.rstrip()
        for line in lines[start_index:end_index]
    ).strip()

    if not similarities:
        print("SIMILARITIES SECTION IS EMPTY")
        return ""

    print("EXPLICIT SIMILARITIES FOUND")
    print("SIMILARITIES LENGTH:", len(similarities))

    return similarities



# =====================================================
# 14. REORDER MAIN DIFFERENCE
# =====================================================

def reorder_main_difference(
    main_difference,
    first_branch,
    second_branch
):

    if not main_difference:
        return main_difference

    parts = re.split(
        r",\s*(?:while|whereas)\s+|\.\s+",
        main_difference.strip()
    )

    if len(parts) != 2:
        return main_difference

    first_clause = parts[0].strip().rstrip(".")
    second_clause = parts[1].strip().rstrip(".")

    branch_patterns = {
        "cse": r"\bcse\b(?!\s+ai and ml)",

        "aiml": (
            r"\bcse\s+ai and ml\b|"
            r"\bartificial intelligence and machine learning\b|"
            r"\bai and ml\b|\baiml\b"
        ),

        "ece": (
            r"\belectronics and communication\b|"
            r"\bece\b"
        ),

        "mechanical": (
            r"\bmechanical engineering\b|"
            r"\bmechanical\b"
        ),

        "civil": (
            r"\bcivil engineering\b|"
            r"\bcivil\b"
        )
    }

    def clause_branch(clause):

        normalized = normalize_text(clause)

        matches = [
            branch
            for branch, pattern in branch_patterns.items()
            if re.search(pattern, normalized)
        ]

        return matches[0] if len(matches) == 1 else None

    first_clause_branch = clause_branch(first_clause)
    second_clause_branch = clause_branch(second_clause)

    if (
        first_clause_branch == second_branch
        and second_clause_branch == first_branch
    ):

        first_clause, second_clause = (
            second_clause,
            first_clause
        )

    return first_clause + ", while " + second_clause + "."


# =====================================================
# 15. FORMAT COMPARISON ANSWER
# =====================================================


# =====================================================
# 15. FORMAT COMPARISON ANSWER
# =====================================================

def filter_comparison_answer(section, question, branches):

    if len(branches) < 2:
        return "Please mention two branches to compare."

    first_branch = branches[0]
    second_branch = branches[1]

    first_name = BRANCH_NAMES[first_branch]
    second_name = BRANCH_NAMES[second_branch]

    text = normalize_text(question)

    asks_similarity = any(
        word in text.split()
        for word in [
            "similarity",
            "similarities",
            "similar"
        ]
    )

    asks_difference = any(
        word in text.split()
        for word in [
            "difference",
            "differences",
            "different",
            "distinguish"
        ]
    )

    # -------------------------------------------------
    # SIMILARITY-ONLY QUESTIONS
    # -------------------------------------------------

    if asks_similarity and not asks_difference:

        similarities = extract_similarities(section)

        if not similarities:

            return (
                f"### Similarities: {first_name} and {second_name}\n\n"
                "Explicit similarities are not available for this "
                "branch pair in branch_comparison.txt. "
                "Please add a verified SIMILARITIES section "
                "to the corresponding comparison entry."
            )

        return (
            f"### Similarities: {first_name} and {second_name}\n\n"
            f"{similarities}"
        )

    # -------------------------------------------------
    # DIFFERENCES
    # -------------------------------------------------

    main_difference = reorder_main_difference(
        extract_main_difference(section),
        first_branch,
        second_branch
    )

    topics = extract_academic_topics(section)
    summary = extract_comparison_summary(section)

    print("\n========== COMPARISON FORMATTER ==========")
    print("FIRST BRANCH:", first_branch)
    print("SECOND BRANCH:", second_branch)
    print("TOPICS FOUND:", len(topics))

    rows = []

    for topic in topics:

        first_items = extract_branch_bullets(
            topic["content"],
            first_branch
        )

        second_items = extract_branch_bullets(
            topic["content"],
            second_branch
        )

        print(
            "TOPIC:", topic["name"],
            "| FIRST:", len(first_items),
            "| SECOND:", len(second_items)
        )

        if not first_items or not second_items:
            continue

        first_value = ".".join(first_items)
        second_value = ".".join(second_items)

        rows.append(
            f"| **{topic['name']}** | "
            f"{first_value} | {second_value} |"
        )

    print("VALID TABLE ROWS:", len(rows))

    if not rows:

        return (
            f"### {first_name} vs {second_name}\n\n"
            f"**Main Difference:**\n\n"
            f"{main_difference}\n\n"
            "I found the main difference, but could not extract "
            "the academic comparison rows. Please check the branch "
            "labels in branch_comparison.txt."
        )

    output = [
        f"### {first_name} vs {second_name}",
        "",
        "**Main Difference:**",
        "",
        main_difference,
        "",
        "### Academic Comparison",
        "",
        f"| Comparison Area | {first_name} | {second_name} |",
        "|---|---|---|"
    ]

    output.extend(rows)

    # -------------------------------------------------
    # BOTH SIMILARITIES AND DIFFERENCES
    # -------------------------------------------------

    if asks_similarity and asks_difference:

        similarities = extract_similarities(section)

        output.extend([
            "",
            "### Similarities",
            "",
            similarities if similarities else (
                "Verified similarities are not available "
                "in this branch-pair knowledge-base section."
            )
        ])

    if summary:

        output.extend([
            "",
            "### Conclusion",
            "",
            summary
        ])

    final_answer = "\n".join(output).strip()

    print("FINAL ANSWER LENGTH:", len(final_answer))
    print("==========================================\n")

    return final_answer


# =====================================================
# 16. COURSE AGENT
# =====================================================



def detect_requested_year(question):
    """Detect first, second, third or fourth year requests."""

    raw_text = str(question).lower()

    numeric_match = re.search(
        r"\b([1-4])(?:st|nd|rd|th)?"
        r"(?:\s*[-/]\s*[1-4])?\s+year\b",
        raw_text
    )

    if numeric_match:
        return int(numeric_match.group(1))

    word_match = re.search(
        r"\b(first|second|third|fourth)"
        r"(?:\s*[-/]\s*[1-4])?\s+year\b",
        raw_text
    )

    if word_match:
        return {
            "first": 1,
            "second": 2,
            "third": 3,
            "fourth": 4
        }[word_match.group(1)]

    reverse_match = re.search(
        r"\byear\s*[-:]?\s*([1-4])\b",
        raw_text
    )

    if reverse_match:
        return int(reverse_match.group(1))

    return None


def course_agent(question):

    print("\n========== COURSE AGENT CALLED ==========")
    print("RECEIVED QUESTION:", repr(question))

    actual_question = extract_actual_question(question)

    text = normalize_text(actual_question)
    branches = detect_branches(actual_question)

    print("ACTUAL QUESTION:", actual_question)
    print("DETECTED BRANCHES:", branches)

    # -------------------------------------------------
    # 1. AVAILABLE B.TECH BRANCHES
    # -------------------------------------------------

    branch_list_phrases = [
        "what courses",
        "which courses",
        "courses available",
        "available courses",
        "what are the courses",
        "what courses are offered",
        "which courses are offered",
        "what branches are available",
        "which branches are available",
        "list all branches",
        "list of branches",
        "how many branches are available",
        "what are the btech branches",
        "what are the b tech branches",
        "what are the available b tech branches",
        "available b tech branches",
        "which btech branches are offered",
        "available branches"
    ]

    if any(
        phrase in text
        for phrase in branch_list_phrases
    ):

        return (
            "The five B.Tech branches are:\n\n"
            "1. Computer Science and Engineering (CSE)\n"
            "2. Computer Science and Engineering (AI & ML)\n"
            "3. Electronics and Communication Engineering (ECE)\n"
            "4. Mechanical Engineering (ME)\n"
            "5. Civil Engineering (CE)\n\n"
            "**Total: 5 branches.**"
        )

    # -------------------------------------------------
    # 2. COMMON SUBJECTS
    # -------------------------------------------------

    common_keywords = [
        "common subjects",
        "subjects common",
        "common between",
        "shared subjects",
        "subjects shared",
        "common in all"
    ]

    if any(
        keyword in text
        for keyword in common_keywords
    ):

        results = search_documents(
            actual_question,
            category="course",
            filename="common_subjects.txt",
            top_k=2
        )

        answer = format_search_results(results)

        if answer:
            return answer

    # -------------------------------------------------
    # 3. COMPARISON QUESTIONS
    # -------------------------------------------------

    comparison_words = [
        "difference",
        "differences",
        "different",
        "compare",
        "comparison",
        "similarities",
        "similarity",
        "similar",
        "compared to",
        "compare with",
        "which is better",
        "distinguish between",
        "versus",
        " vs "
    ]

    is_comparison = any(
        word in text
        for word in comparison_words
    )

    if is_comparison and len(branches) >= 2:

        result = get_comparison_section(branches)

        if not result:

            return (
                "I could not find an exact comparison section "
                "for these branches in branch_comparison.txt."
            )

        print("\nEXACT COMPARISON SECTION RETRIEVED")

        final_result = filter_comparison_answer(
            result,
            actual_question,
            branches
        )

        print("FINAL RESULT LENGTH:", len(final_result))

        return final_result

    # -------------------------------------------------
    # 4. EXACT SEMESTER-WISE SUBJECT RETRIEVAL
    # -------------------------------------------------

    requested_semester = detect_requested_semester(
        actual_question
    )

    if requested_semester:

        year, semester = requested_semester

        if len(branches) == 0:

            return (
                "Please mention your engineering branch "
                "to retrieve semester-wise subjects."
            )

        if len(branches) > 1:

            return (
                "Please mention only one engineering branch "
                "for semester-wise subject retrieval."
            )

        branch = branches[0]

        print("REQUESTED YEAR:", year)
        print("REQUESTED SEMESTER:", semester)
        print("REQUESTED BRANCH:", branch)

        subjects = get_semester_subjects(
            branch,
            year,
            semester
        )

        if not subjects:

            return (
                f"I could not find the requested semester "
                f"in the {BRANCH_NAMES[branch]} course structure."
            )

        return format_semester_answer(
            branch,
            year,
            semester,
            subjects
        )

    # -------------------------------------------------
    # -------------------------------------------------
    # 5. YEAR-WISE SUBJECT RETRIEVAL
    # -------------------------------------------------

    requested_year = detect_requested_year(actual_question)

    if requested_year:

        if len(branches) == 0:
            return (
                "Please mention your engineering branch "
                "to retrieve year-wise subjects."
            )

        if len(branches) > 1:
            return (
                "Please mention only one engineering branch "
                "for year-wise subject retrieval."
            )

        branch = branches[0]

        print("REQUESTED YEAR:", requested_year)
        print("REQUESTED BRANCH:", branch)

        year_answers = []
        unavailable_semesters = []

        for semester in (1, 2):

            subjects = get_semester_subjects(
                branch,
                requested_year,
                semester
            )

            if subjects:
                year_answers.append(
                    format_semester_answer(
                        branch,
                        requested_year,
                        semester,
                        subjects
                    )
                )
            else:
                unavailable_semesters.append(semester)

        if year_answers:

            answer = "\n\n".join(year_answers)

            if unavailable_semesters:
                missing = ", ".join(
                    f"Semester {number}"
                    for number in unavailable_semesters
                )

                answer += (
                    f"\n\nNote: Verified subject information "
                    f"was not found for {missing}."
                )

            return answer

        return (
            f"I could not find verified subject information "
            f"for Year {requested_year} of "
            f"{BRANCH_NAMES[branch]}."
        )

    # 5. INDIVIDUAL BRANCH INFORMATION
    # -------------------------------------------------

    if len(branches) == 1:

        branch = branches[0]
        filename = BRANCH_FILES[branch]

        results = search_documents(
            actual_question,
            category="course",
            filename=filename,
            top_k=3
        )

        answer = format_search_results(results)

        if answer:
            return answer

    # -------------------------------------------------
    # 6. MULTIPLE BRANCH INFORMATION
    # -------------------------------------------------

    if len(branches) >= 2:

        results = search_documents(
            actual_question,
            category="course",
            filename="branch_comparison.txt",
            top_k=2
        )

        answer = format_search_results(results)

        if answer:
            return answer

    # -------------------------------------------------
    # 7. GENERAL COURSE INFORMATION
    # -------------------------------------------------

    results = search_documents(
        actual_question,
        category="course",
        top_k=3
    )

    answer = format_search_results(results)

    if answer:
        return answer

    return (
        "I could not find relevant course information. "
        "Please ask about branches, subjects, syllabus "
        "or branch comparisons."
    )
