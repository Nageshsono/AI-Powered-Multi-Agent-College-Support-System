
from pathlib import Path
import re

from rag.retriever import search_documents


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
                pattern = r"\bcse\b(?!\s+ai\s+and\s+ml\b)"
            else:
                pattern = r"\b" + re.escape(normalized_alias) + r"\b"

            if re.search(pattern, text):
                detected.append(branch)
                break

    return list(dict.fromkeys(detected))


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


def extract_numbered_section(content, heading_pattern):
    """Extract a numbered section until the next major section heading."""

    lines = content.splitlines()

    for index, line in enumerate(lines):
        if not re.match(heading_pattern, line.strip(), re.IGNORECASE):
            continue

        section_lines = []

        for next_line in lines[index + 1:]:
            # Only stop at an uppercase major heading.
            if re.match(
                r"^\s*\d+\.\s+[A-Z][A-Z\s()&-]{5,}$",
                next_line.strip()
            ):
                break

            if "END OF COMMON SUBJECTS KNOWLEDGE BASE" in next_line.upper():
                break

            section_lines.append(next_line)

        return "\n".join(section_lines).strip()

    return None


def extract_all_five_section(content):
    """
    Extract the complete exact common-subject section
    across all five engineering branches.

    Numbered subject entries such as:
    1. MA101BS - Matrices and Calculus

    must NOT be treated as major section headings.
    """

    lines = content.splitlines()

    accepted_headings = [
        r"^\s*1\.\s*EXACT COMMON SUBJECTS "
        r"ACROSS ALL FIVE BRANCHES\s*$",

        r"^\s*1\.\s*EXACT COMMON SUBJECTS "
        r"COMMON TO ALL FIVE BRANCHES\s*$",

        r"^\s*1\.\s*COMMON SUBJECTS "
        r"ACROSS ALL FIVE BRANCHES\s*$",
    ]

    start_index = None

    for index, line in enumerate(lines):
        heading = line.strip()

        if any(
            re.match(pattern, heading, re.IGNORECASE)
            for pattern in accepted_headings
        ):
            start_index = index + 1
            break

    if start_index is None:
        return None

    section_lines = []

    for line in lines[start_index:]:

        # The next major heading must be numbered and uppercase.
        # This preserves numbered subject entries.
        if re.match(
            r"^\s*2\.\s+[A-Z][A-Z\s()&-]{5,}$",
            line.strip()
        ):
            break

        if "END OF COMMON SUBJECTS KNOWLEDGE BASE" in line.upper():
            break

        section_lines.append(line)

    section = "\n".join(section_lines).strip()

    return section if section else None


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
        "**Note:** These are the subjects explicitly identified "
        "as common across all five branches in the knowledge base. "
        "Course codes, credits and semester details are shown "
        "as recorded in that source."
    )


def extract_pair_section(content, first_branch, second_branch):
    requested_pair = {first_branch, second_branch}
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
        heading_branches = detect_common_branches(heading_text)

        if len(heading_branches) != 2:
            continue

        if set(heading_branches) != requested_pair:
            continue

        section_lines = []

        for next_line in lines[index + 1:]:
            # Pair section headings use uppercase titles.
            if re.match(
                r"^\s*\d+\.\s*COMMON SUBJECT AREAS BETWEEN",
                next_line,
                re.IGNORECASE
            ):
                break

            if re.match(
                r"^\s*\d+\.\s+[A-Z][A-Z\s()&-]{5,}$",
                next_line.strip()
            ):
                break

            if "END OF COMMON SUBJECTS KNOWLEDGE BASE" in next_line.upper():
                break

            section_lines.append(next_line)

        return "\n".join(section_lines).strip()

    return None


def format_common_section(section, first_branch, second_branch):
    shared = []
    applications = []
    current_section = None

    for line in section.splitlines():
        stripped = line.strip()

        if not stripped:
            continue

        upper_line = stripped.upper()

        if upper_line.startswith("SHARED ACADEMIC AREAS INCLUDE"):
            current_section = "shared"
            continue

        if upper_line.startswith("INTERDISCIPLINARY APPLICATIONS"):
            current_section = "applications"
            continue

        if upper_line.startswith("DIFFERENCE"):
            current_section = None
            continue

        if upper_line.startswith("SUMMARY"):
            current_section = None
            continue

        if stripped.startswith(("Ã¢â‚¬Â¢", "-", "*")):
            item = stripped.lstrip("Ã¢â‚¬Â¢-* ").strip()

            if current_section == "shared":
                shared.append(item)
            elif current_section == "applications":
                applications.append(item)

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
        output.extend(["**Shared academic areas:**", ""])
        output.extend(f"- {item}" for item in shared)

    if applications:
        output.extend([
            "",
            "**Interdisciplinary applications "
            "(not necessarily compulsory subjects):**",
            "",
        ])
        output.extend(f"- {item}" for item in applications)

    output.extend([
        "",
        "**Note:** Shared academic areas do not prove "
        "that both branches have identical course codes, "
        "credits, semester placement or syllabi."
    ])

    return "\n".join(output)



def answer_common_subjects(question):
    path = get_common_knowledge_path()

    # Step 1: Check whether the knowledge file exists.
    if not path.exists():
        return (
            f"The common-subject knowledge file was not found: {path}"
        )

    # Step 2: Read the knowledge file.
    try:
        content = path.read_text(encoding="utf-8")

    except Exception as error:
        print("COMMON SUBJECT FILE ERROR:", error)
        return "Unable to read the common-subject knowledge file."

    # CASE 1: Common subjects across all five branches.
    if is_all_five_request(question):

        print("ALL-FIVE REQUEST DETECTED")

        section = extract_all_five_section(content)

        if not section:
            print("ALL-FIVE COMMON SUBJECT SECTION NOT FOUND")

            return (
                "The exact common-subject section for all five "
                "branches was not found in the knowledge base."
            )

        print("ALL-FIVE COMMON SUBJECT SECTION FOUND")

        return format_all_five_section(section)

    # CASE 2: Common academic areas between exactly two branches.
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
            "section for the requested branch pair. "
            "Exact common-subject information is unavailable "
            "in the knowledge base."
        )

    print("COMMON SUBJECT SECTION FOUND:", branches)

    return format_common_section(
        section,
        branches[0],
        branches[1]
    )


def answer_from_category(question, category, top_k=3):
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
        excerpts.append(item["text"][:3500])

    return "\n\n---\n\n".join(excerpts)

# ============================================================
# CENTRAL MULTI-AGENT QUERY ROUTER
# ============================================================

from agent.daily_agent import daily_agent
from agent.course_agent import course_agent
from agent.common import answer_common_subjects as common_subjects_agent
from agent.career_agent import career_agent
from agent.exam_notice_agent import exam_notice_agent
from agent.notice_agent import notice_agent
from agent.library_agent import library_agent
from agent.service_agent import service_agent
from agent.study_agent import study_agent


def _has_keyword(question, keywords):
    text = question.lower()
    return any(keyword in text for keyword in keywords)


# MARKS DETECTION
# ============================================================

def has_marks_reference(question):

    q = normalize_branch_text(question)

    return bool(
        re.search(
            r"\b(?:2|5|10|15)\s*marks?\b",
            q
        )
    )


# ============================================================
# EXAM ANSWER-WRITING GUIDANCE DETECTION
# ============================================================

def is_exam_writing_guidance(question):

    q = normalize_branch_text(question)

    guidance_patterns = [

        r"\bhow many pages\b",
        r"\bhow much should i write\b",
        r"\bhow many words\b",
        r"\bhow to write\b",
        r"\banswer format\b",
        r"\bwriting format\b",
        r"\bcorrect answer format\b",
        r"\bscore maximum marks\b",
        r"\bmaximize marks\b",
        r"\bmaximum marks\b",
        r"\bhow can i score\b",
        r"\bexam answer\b",
        r"\banswer presentation\b",
        r"\bhow to present\b",
        r"\bpage length\b",
        r"\banswer length\b",
        r"\bhow should i write\b",
        r"\bexam writing\b",
        r"\banswer writing\b",
        r"\bmarks question\b",
    ]

    return any(
        re.search(pattern, q)
        for pattern in guidance_patterns
    )


# ============================================================

def route_query(question):

    question = (question or "").strip()

    if not question:
        return "Please enter a question."

    print("\n========== CENTRAL QUERY ROUTER ==========")
    print("USER QUESTION:", question)

    # --------------------------------------------------------
    # 1. DAILY CONVERSATION AGENT
    # --------------------------------------------------------

    print("\nROUTER: Checking Daily Agent")

    answer = daily_agent(question)

    if answer:
        print("ROUTER: Daily Agent selected")
        return answer

    # --------------------------------------------------------
    # 2. COMMON SUBJECTS AGENT
    # --------------------------------------------------------

    common_keywords = [
        "common subjects",
        "subjects common",
        "common between",
        "shared subjects",
        "subjects shared",
        "common in all",
        "common across",
        "subjects across all"
    ]

    if _has_keyword(question, common_keywords):

        print("ROUTER: Common Subjects Agent selected")

        return common_subjects_agent(question)

    # --------------------------------------------------------
    # --------------------------------------------------------
    # 3. CAREER AGENT
    # --------------------------------------------------------

    career_keywords = [
        "career",
        "careers",
        "career guidance",
        "career opportunities",
        "job",
        "jobs",
        "placement",
        "placements",
        "interview",
        "interviews",
        "resume",
        "salary",
        "internship",
        "internships",
        "higher studies",
        "government jobs",
        "private jobs",
        "aptitude preparation",
        "company preparation",
        "software engineer",
        "software developer",
        "web developer"
    ]

    if _has_keyword(question, career_keywords):
        print("\nROUTER: Checking Career Agent")

        answer = career_agent(question)

        if answer:
            print("ROUTER: Career Agent selected")
            return answer
    # 4. EXAM NOTICE AGENT
    # --------------------------------------------------------

    exam_keywords = [
        "exam notification",
        "exam notifications",
        "exam notice",
        "examination notice",
        "examination notification",
        "exam timetable",
        "examination timetable",
        "exam time table",
        "exam schedule",
        "examination schedule",
        "exam dates",
        "exam date",
        "hall ticket",
        "halltickets",
        "hall tickets",
        "download hall ticket",
        "exam result",
        "exam results",
        "examination result",
        "examination results",
        "jntuh result",
        "jntuh results",
        "jntuh examination results",
        "check result",
        "check results",
        "result announcement",
        "result announcements",
        "results",
        "revaluation",
        "revaluation results",
        "recounting",
        "recounting results",
        "apply for revaluation",
        "supplementary exam",
        "supplementary exams",
        "supplementary examination",
        "supplementary examinations",
        "supply exam",
        "supply exams"
    ]

    if _has_keyword(question, exam_keywords):
        print("ROUTER: Exam Notice Agent selected")
        return exam_notice_agent(question)

    # --------------------------------------------------------
    # 5. GENERAL COLLEGE NOTICE AGENT
    # --------------------------------------------------------

    notice_keywords = [
        "college notice",
        "college notification",
        "latest notices",
        "latest notifications",
        "official notice",
        "official notification",
        "circular",
        "college circular",
        "announcement",
        "college announcement"
    ]

    if _has_keyword(question, notice_keywords):

        print("ROUTER: Notice Agent selected")

        return notice_agent(question)

    # --------------------------------------------------------
    # 6. LIBRARY AGENT
    # --------------------------------------------------------

    library_keywords = [
        "library",
        "book availability",
        "library books",
        "borrow books",
        "return books",
        "library timings",
        "library timing",
        "reading room",
        "library rules"
    ]

    if _has_keyword(question, library_keywords):

        print("ROUTER: Library Agent selected")

        return library_agent(question)

    # --------------------------------------------------------
    # 7. COLLEGE SERVICE AGENT
    # --------------------------------------------------------

    service_keywords = [
    # College-issued certificates
    "bonafide",
    "bona fide",
    "study certificate",
    "transfer certificate",
    "tc application",
    "college certificate",
    "character certificate",

    # University-issued certificates
    "migration certificate",
    "medium of instruction",
    "original degree",
    "od certificate",
    "transcript",
    "transcripts",
    "wes",
    "academic verification",
    "university certificate",
    "student services portal",

    # Student records and identity
    "college id",
    "college id card",
    "lost id card",
    "duplicate id card",
    "student records",
    "document verification",

    # Fees and scholarships
    "scholarship",
    "fee payment",
    "tuition fee",
    "fee receipt",
    "payment receipt",
    "fee reimbursement",

    # Administration and grievances
    "administration office",
    "administrative office",
    "college office",
    "office timings",
    "student service",
    "student services",
    "college services",
    "college grievance",
    "student grievance",
    "grievance",
    "student complaint",

    # Campus facilities
    "hostel",
    "transport",
    "bus facility",
    "bus route",
    "college bus",
    "canteen",
    "wifi",
    "internet facility",
    "laboratory",
    "computer centre",
    "sports facility",
    "nss",
    "college facilities",
    "facilities"
]

    if _has_keyword(question, service_keywords):

        print("ROUTER: Service Agent selected")

        return service_agent(question)

    # --------------------------------------------------------
    # 8. STUDY AGENT
    # --------------------------------------------------------

    # Route marks-based academic questions.
    if has_marks_reference(question):

        print("ROUTER: Marks-based Study Agent selected")

        return study_agent(question)

    # Route examination-writing guidance.
    if is_exam_writing_guidance(question):

        print("ROUTER: Exam Writing Guidance - Study Agent selected")

        return study_agent(question)

    study_keywords = [
        "study notes",
        "explain this topic",
        "explain the concept",
        "important questions",
        "short notes",
        "long answer",
        "definition of",
        "advantages and disadvantages",
        "working principle",
        "how does it work",
        "study material",
        "unit wise questions",
        "unit-wise questions",
        "explain deadlock",
        "explain artificial intelligence",
        "explain database",
        "explain algorithm",
        "explain operating system",
        "explain machine learning",
        "explain computer networks",
        "explain programming",
        "write an algorithm",
        "write pseudocode",
        "solve this numerical",
        "step by step solution"
    ]

    if _has_keyword(question, study_keywords):

        print("ROUTER: Study Agent selected")

        return study_agent(question)
    # 9. COURSE AGENT
    # --------------------------------------------------------

    course_keywords = [
        "course",
        "courses",
        "branch",
        "branches",
        "semester",
        "syllabus",
        "curriculum",
        "subjects",
        "subject",
        "b.tech",
        "btech",
        "cse",
        "ai & ml",
        "aiml",
        "ece",
        "mechanical",
        "civil",
        "engineering",
        "credits",
        "credit",
        "difference between",
        "compare",
        "comparison",
        "versus"
    ]

    if _has_keyword(question, course_keywords):

        print("ROUTER: Course Agent selected")

        return course_agent(question)

    # --------------------------------------------------------
    # 10. GENERAL RAG FALLBACK
    # --------------------------------------------------------

    print("ROUTER: No specific agent matched")
    print("ROUTER: Trying general RAG retrieval")

    try:
        results = search_documents(
            question,
            top_k=3
        )

        if results:

            excerpts = []

            for item in results:
                text = item.get("text", "").strip()

                if text:
                    excerpts.append(text[:3500])

            if excerpts:
                print("ROUTER: General RAG results found")
                return "\n\n---\n\n".join(excerpts)

    except Exception as error:

        print("GENERAL RAG ERROR:", error)

    print("ROUTER: No relevant information found")

    return (
        "I'm sorry, I couldn't find verified information "
        "for your question in the available college knowledge base. "
        "Please try asking in another way."
    )




