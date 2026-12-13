
from pathlib import Path
import re

from rag.retriever import search_documents


# =========================================================
# 1. BRANCH INFORMATION
# =========================================================

BRANCH_NAMES = {
    "cse": "Computer Science and Engineering",
    "aiml": "Computer Science and Engineering (AI & ML)",
    "ece": "Electronics and Communication Engineering",
    "mechanical": "Mechanical Engineering",
    "civil": "Civil Engineering",
}


BRANCH_ALIASES = {
    "aiml": [
        "cse (ai & ml)",
        "cse ai and ml",
        "cse aiml",
        "ai and ml",
        "aiml",
    ],
    "cse": [
        "cse",
        "computer science and engineering",
    ],
    "ece": [
        "ece",
        "electronics and communication",
    ],
    "mechanical": [
        "mechanical",
        "me",
    ],
    "civil": [
        "civil",
        "ce",
    ],
}


# =========================================================
# 2. BRANCH DETECTION
# =========================================================

def normalize_branch_text(text):
    text = str(text).lower()
    text = text.replace("&", " and ")
    text = re.sub(r"[^a-z0-9]+", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def detect_common_branches(question):
    text = normalize_branch_text(question)

    detected = []

    # Detect AI & ML before plain CSE.
    for branch in ["aiml", "cse", "ece", "mechanical", "civil"]:

        for alias in BRANCH_ALIASES[branch]:

            normalized_alias = normalize_branch_text(alias)

            if branch == "cse" and normalized_alias == "cse":
                # Do not detect the CSE inside CSE (AI & ML).
                pattern = r"\bcse\b(?!\s+ai\s+and\s+ml\b)"
            else:
                pattern = (
                    r"\b"
                    + re.escape(normalized_alias)
                    + r"\b"
                )

            if re.search(pattern, text):
                detected.append(branch)
                break

    return list(dict.fromkeys(detected))


# =========================================================
# 3. KNOWLEDGE BASE PATH
# =========================================================


def is_all_five_request(question):
    text = normalize_branch_text(question)

    patterns = [
        r"\ball five branches\b",
        r"\ball five engineering branches\b",
        r"\ball five\b",
        r"\bevery branch\b",
        r"\ball branches\b",
        r"\bacross five branches\b",
        r"\bacross all branches\b",
        r"\bcommon to all branches\b",
        r"\bcommon across branches\b",
        r"\bcommon among all branches\b",
    ]

    return any(re.search(pattern, text) for pattern in patterns)


def get_common_knowledge_path():
    return (
        Path(__file__).resolve().parents[1]
        / "documents"
        / "officials"
        / "course"
        / "common_subjects.txt"
    )


# =========================================================
# 4. EXTRACT EXACT BRANCH-PAIR SECTION
# =========================================================




def extract_all_five_section(content):
    """Extract all exact common subjects across five branches."""

    lines = content.splitlines()

    patterns = [
        r"^\s*1\.\s*EXACT COMMON SUBJECTS ACROSS ALL FIVE BRANCHES\s*$",
        r"^\s*1\.\s*EXACT COMMON SUBJECTS COMMON TO ALL FIVE BRANCHES\s*$",
        r"^\s*1\.\s*COMMON SUBJECTS ACROSS ALL FIVE BRANCHES\s*$",
    ]

    start_index = None

    for index, line in enumerate(lines):
        if any(
            re.match(pattern, line.strip(), re.IGNORECASE)
            for pattern in patterns
        ):
            start_index = index + 1
            break

    if start_index is None:
        return None

    section_lines = []

    for line in lines[start_index:]:

        # Stop only at the next major uppercase section heading.
        # Numbered subject entries must remain in the section.
        if re.match(
            r"^\s*2\.\s+[A-Z][A-Z0-9\s()&/-]{5,}\s*$",
            line.strip()
        ):
            break

        if "END OF COMMON SUBJECTS KNOWLEDGE BASE" in line.upper():
            break

        section_lines.append(line)

    result = "\n".join(section_lines).strip()

    return result if result else None


def format_all_five_section(section):
    if not section:
        return (
            "Exact common subjects across all five branches "
            "are unavailable in the knowledge base."
        )

    lines = [
        line.rstrip()
        for line in section.splitlines()
        if line.strip()
    ]

    if not lines:
        return (
            "The all-five-branches section exists, "
            "but it contains no subject information."
        )

    return (
        "### Exact Common Subjects Across All Five Branches\n\n"
        "**Branches:** CSE, CSE (AI & ML), ECE, Mechanical "
        "Engineering and Civil Engineering.\n\n"
        + "\n".join(lines)
        + "\n\n"
        "**Note:** These subjects are explicitly identified "
        "as common across all five branches in the knowledge base. "
        "Course codes, credits and semester details are shown "
        "as recorded in that source."
    )


def extract_pair_section(content, first_branch, second_branch):

    requested_pair = {
        first_branch,
        second_branch
    }

    lines = content.splitlines()

    for index, line in enumerate(lines):

        heading_match = re.match(
            r"^\s*\d+\.\s*COMMON SUBJECT AREAS BETWEEN\s+(.+?)\s*$",
            line,
            re.IGNORECASE
        )

        if not heading_match:
            continue

        heading_text = heading_match.group(1)

        heading_branches = detect_common_branches(
            heading_text
        )

        # A valid pair heading must identify exactly two branches.
        if len(heading_branches) != 2:
            continue

        # Match the requested pair regardless of heading order.
        if set(heading_branches) != requested_pair:
            continue

        section_lines = []

        for next_line in lines[index + 1:]:

            # Stop at the next numbered major section.
            next_section = re.match(
                r"^\s*\d+\.\s*",
                next_line
            )

            if next_section:
                break

            if "END OF COMMON SUBJECTS KNOWLEDGE BASE" in next_line.upper():
                break

            section_lines.append(next_line)

        return "\n".join(section_lines).strip()

    return None


# =========================================================
# 5. FORMAT EXTRACTED COMMON SUBJECT INFORMATION
# =========================================================

def format_common_section(
    section,
    first_branch,
    second_branch
):

    shared = []
    applications = []

    current_section = None

    for line in section.splitlines():

        stripped = line.strip()

        if not stripped:
            continue

        upper_line = stripped.upper()

        if upper_line.startswith(
            "SHARED ACADEMIC AREAS INCLUDE"
        ):
            current_section = "shared"
            continue

        if upper_line.startswith(
            "INTERDISCIPLINARY APPLICATIONS"
        ):
            current_section = "applications"
            continue

        if upper_line.startswith("DIFFERENCE"):
            current_section = None
            continue

        if upper_line.startswith("SUMMARY"):
            current_section = None
            continue

        if stripped.startswith(("•", "-", "*")):

            item = stripped.lstrip("•-* ").strip()

            if current_section == "shared":
                shared.append(item)

            elif current_section == "applications":
                applications.append(item)

    # Avoid returning fabricated or unrelated information.
    if not shared and not applications:
        return (
            "The requested branch-pair section was found, "
            "but no shared academic areas could be extracted. "
            "Please check the section formatting in "
            "common_subjects.txt."
        )

    output = [
        "### Common Academic Areas",
        "",
        f"**{BRANCH_NAMES[first_branch]}**",
        "and",
        f"**{BRANCH_NAMES[second_branch]}**",
        "",
    ]

    if shared:

        output.extend([
            "**Shared academic areas:**",
            "",
        ])

        output.extend(
            f"- {item}" for item in shared
        )

    if applications:

        output.extend([
            "",
            "**Interdisciplinary applications "
            "(not necessarily compulsory subjects):**",
            "",
        ])

        output.extend(
            f"- {item}" for item in applications
        )

    output.extend([
        "",
        "**Note:** Shared academic areas do not prove "
        "that both branches have identical course codes, "
        "credits, semester placement or syllabi."
    ])

    return "\n".join(output)


# =========================================================
# 6. COMMON SUBJECTS ANSWER
# =========================================================



def answer_common_subjects(question):
    path = get_common_knowledge_path()

    if not path.exists():
        return f"The common-subject knowledge file was not found: {path}"

    try:
        content = path.read_text(encoding="utf-8")
    except Exception as error:
        print("COMMON SUBJECT FILE ERROR:", error)
        return "Unable to read the common-subject knowledge file."

    # CASE 1: All five branches.
    if is_all_five_request(question):
        print("ALL-FIVE REQUEST DETECTED")

        section = extract_all_five_section(content)

        if not section:
            print("ALL-FIVE COMMON SUBJECT SECTION NOT FOUND")
            return "The exact all-five common-subject section was not found."

        print("ALL-FIVE COMMON SUBJECT SECTION FOUND")
        return format_all_five_section(section)

    # CASE 2: Exactly two branches.
    branches = detect_common_branches(question)

    if len(branches) != 2:
        return (
            "Please mention exactly two engineering branches, "
            "or ask for common subjects across all five branches."
        )

    section = extract_pair_section(
        content,
        branches[0],
        branches[1]
    )

    if not section:
        print("COMMON SUBJECT SECTION NOT FOUND:", branches)
        return (
            "I could not find a dedicated common-subject "
            "section for the requested branch pair."
        )

    print("COMMON SUBJECT SECTION FOUND:", branches)

    return format_common_section(
        section,
        branches[0],
        branches[1]
    )


def answer_from_category(
    question,
    category,
    top_k=3
):

    results = search_documents(
        question,
        category=category,
        top_k=top_k
    )

    if not results:

        return (
            f"I couldn't find verified information about this "
            f"in the current {category} knowledge files. "
            "Please check the official college/JNTUH website "
            "or provide the relevant document."
        )

    excerpts = []

    for item in results:

        excerpts.append(
            item["text"][:3500]
        )

    return "\n\n---\n\n".join(excerpts)
