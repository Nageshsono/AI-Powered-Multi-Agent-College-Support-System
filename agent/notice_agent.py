
import re
from pathlib import Path
from datetime import datetime

from rag.retriever import search_documents


# =========================================================
# GENERAL NOTICE AGENT
# JNTUH COLLEGE OF ENGINEERING WANAPARTHY
# =========================================================


# =========================================================
# 1. NOTICE KNOWLEDGE FILE
# =========================================================

NOTICE_FILE = (
    Path(__file__).resolve().parent.parent
    / "documents"
    / "officials"
    / "notice"
    / "1.txt"
)


# =========================================================
# 2. NOTICE TOPICS
# =========================================================

NOTICE_TOPICS = {

    "college_notice": [
        "college notice", "college notices",
        "college announcement", "college announcements",
        "college update", "college updates",
        "general notice", "general notices",
    ],

    "university_notice": [
        "university notice", "university notices",
        "university notification", "university notifications",
        "jntuh notification", "jntuh circular",
    ],

    "workshop": [
        "workshop", "workshops",
        "technical workshop", "training workshop",
    ],

    "seminar": [
        "seminar", "seminars",
        "guest lecture", "guest lectures",
    ],

    "events": [
        "college events", "upcoming events",
        "cultural events", "technical events",
        "college fest", "fest",
    ],

    "scholarship": [
        "scholarship", "scholarships",
        "scholarship notification",
        "scholarship application",
    ],

    "holiday": [
        "holiday", "holidays",
        "college holiday", "university holiday",
    ],

    "sports": [
        "sports", "sports event", "sports events",
        "sports competition", "sports competitions",
        "tournament", "tournaments",
    ],

    "administrative": [
        "administrative notice", "administrative notices",
        "administrative circular", "administrative circulars",
        "office circular", "office circulars",
    ],

    "deadline": [
        "notice deadline", "application deadline",
        "last date to apply", "registration deadline",
        "submission deadline", "last date",
    ],

    "latest": [
        "latest notice", "latest notices",
        "latest college notice", "latest college notices",
        "recent notice", "recent notices",
        "recent college notices",
        "new notice", "new notices",
        "latest notification", "latest notifications",
        "recent notifications",
    ],
}


# =========================================================
# 3. TOPIC SEARCH CONFIGURATION
# =========================================================

NOTICE_RETRIEVAL_QUERIES = {

    "college_notice":
        "college general notices and announcements",

    "university_notice":
        "JNTUH university notifications and circulars",

    "workshop":
        "workshops and technical training programs",

    "seminar":
        "seminars and guest lectures",

    "events":
        "college events festivals and celebrations",

    "scholarship":
        "scholarship notifications and student financial assistance",

    "holiday":
        "holidays college working days and academic announcements",

    "sports":
        "sports cultural activities and student programs",

    "administrative":
        "administrative circulars and office notices",

    "deadline":
        "notice deadlines registration and applications",

    "latest":
        "college general notices and official announcements",
}


NOTICE_SECTION_HEADINGS = {

    "college_notice": [
        "college general notices",
        "college notices and announcements",
    ],

    "university_notice": [
        "university notices",
        "university notifications",
    ],

    "workshop": [
        "workshops and technical training",
        "technical training programs",
    ],

    "seminar": [
        "seminars and guest lectures",
    ],

    "events": [
        "college events festivals",
        "college events",
    ],

    "scholarship": [
        "scholarship notifications",
        "student financial assistance",
    ],

    "holiday": [
        "holidays college working days",
        "academic announcements",
    ],

    "sports": [
        "sports cultural activities",
        "student activities",
    ],

    "administrative": [
        "administrative circulars",
        "office notices",
    ],

    "deadline": [
        "notice deadlines",
        "registration and applications",
    ],

    "latest": [
        "college general notices",
        "college notices and announcements",
    ],
}


TOPIC_PRIORITY = [
    "workshop",
    "seminar",
    "scholarship",
    "sports",
    "holiday",
    "administrative",
    "deadline",
    "university_notice",
    "events",
    "college_notice",
    "latest",
]


# =========================================================
# 4. NORMALIZATION
# =========================================================

def normalize_notice_question(question):

    text = str(question or "").lower()

    text = text.replace("&", " and ")

    text = re.sub(r"[^a-z0-9\s]", " ", text)

    text = re.sub(r"\s+", " ", text).strip()

    return text


def contains_phrase(text, phrase):

    text = " " + normalize_notice_question(text) + " "

    phrase = " " + normalize_notice_question(phrase) + " "

    return phrase in text


# =========================================================
# 5. TOPIC DETECTION
# =========================================================

def detect_notice_topics(question):

    detected = []

    for topic, keywords in NOTICE_TOPICS.items():

        if any(
            contains_phrase(question, keyword)
            for keyword in keywords
        ):

            detected.append(topic)

    return detected


def get_primary_topic(topics):

    for topic in TOPIC_PRIORITY:

        if topic in topics and topic != "latest":
            return topic

    if "latest" in topics:
        return "latest"

    return None


# =========================================================
# 6. NOTICE QUESTION VALIDATION
# =========================================================

def is_notice_question(question, topics):

    if topics:
        return True

    general_keywords = [
        "notice",
        "notices",
        "notification",
        "notifications",
        "circular",
        "circulars",
        "announcement",
        "announcements",
    ]

    return any(
        contains_phrase(question, keyword)
        for keyword in general_keywords
    )


# =========================================================
# 7. CLEAN NOTICE TEXT
# =========================================================

def clean_notice_text(text):

    lines = []

    for line in str(text).splitlines():

        line = line.replace("**", "")

        line = re.sub(
            r"^\s*#{1,6}\s*",
            "",
            line
        )

        if line.strip() in ["---", "***", "___"]:
            continue

        lines.append(line.rstrip())

    return "\n".join(lines).strip()


# =========================================================
# 8. FIND SECTION 15
# =========================================================

def extract_actual_notice_section(content):

    lines = content.splitlines()

    section_start = None

    for index, line in enumerate(lines):

        cleaned = line.strip()

        if re.match(
            r"^#{0,6}\s*15\s*[\.\)]\s*",
            cleaned
        ):

            section_start = index
            break

    if section_start is None:

        for index, line in enumerate(lines):

            normalized = normalize_notice_question(line)

            if (
                "manually maintained actual college notice"
                in normalized
                or "manual actual notice records"
                in normalized
            ):

                section_start = index
                break

    if section_start is None:
        return ""

    return "\n".join(lines[section_start:])


# =========================================================
# 9. PLACEHOLDER VALIDATION
# =========================================================

def is_placeholder_value(value):

    if not value:
        return True

    value = str(value).strip()

    normalized = value.lower()

    invalid_values = {
        "",
        "unknown",
        "not specified",
        "not available",
        "n/a",
        "na",
        "none",
        "null",
        "as specified in announcement",
        "enter actual notice details",
    }

    if normalized in invalid_values:
        return True

    # Reject instructional placeholder text.
    if re.search(
        r"\[.*\]|<.*>|enter actual|enter the actual|"
        r"replace this|placeholder",
        value,
        re.IGNORECASE
    ):
        return True

    return False


# =========================================================
# 10. PARSE ACTUAL NOTICE RECORDS
# =========================================================

def parse_notice_records(section_text):

    if not section_text:
        return []

    # Only parse content inside the explicitly marked area.
    begin_match = re.search(
        r"(?im)^\s*[-=* ]*BEGIN ACTUAL NOTICE RECORDS[-=* ]*$",
        section_text
    )

    end_match = re.search(
        r"(?im)^\s*[-=* ]*END ACTUAL NOTICE RECORDS[-=* ]*$",
        section_text
    )

    if not begin_match or not end_match:
        print("Actual notice record boundaries not found.")
        return []

    if end_match.start() <= begin_match.end():
        print("Invalid actual notice record boundaries.")
        return []

    records_text = section_text[
        begin_match.end():end_match.start()
    ]

    # Remove the empty-area message.
    records_text = re.sub(
        r"(?im)^\s*NO ACTUAL NOTICE RECORDS HAVE BEEN ENTERED YET\.?\s*$",
        "",
        records_text
    )

    # Each record starts with a non-empty NOTICE ID.
    matches = list(
        re.finditer(
            r"(?im)^\s*NOTICE\s+ID\s*:\s*(\S.*?)\s*$",
            records_text
        )
    )

    records = []

    seen_ids = set()

    for index, match in enumerate(matches):

        start = match.start()

        if index + 1 < len(matches):
            end = matches[index + 1].start()
        else:
            end = len(records_text)

        block = records_text[start:end].strip()

        record = {}

        for line in block.splitlines():

            field_match = re.match(
                r"^\s*([A-Z][A-Z0-9 _/-]*?)\s*:\s*(.*?)\s*$",
                line
            )

            if not field_match:
                continue

            field = field_match.group(1).strip().upper()

            value = field_match.group(2).strip()

            if value:
                record[field] = value

        notice_id = record.get("NOTICE ID", "").strip()

        title = record.get("NOTICE TITLE", "").strip()

        # Both ID and title are mandatory.
        if is_placeholder_value(notice_id):
            continue

        if is_placeholder_value(title):
            continue

        # Reject instructional or example records.
        if re.search(
            r"example|sample|dummy|test notice",
            notice_id + " " + title,
            re.IGNORECASE
        ):
            continue

        # Prevent duplicate IDs.
        normalized_id = notice_id.upper()

        if normalized_id in seen_ids:
            print("Duplicate notice ID ignored:", notice_id)
            continue

        # Remove placeholder fields instead of displaying them.
        cleaned_record = {}

        for field, value in record.items():

            if is_placeholder_value(value):
                continue

            cleaned_record[field] = value

        # Recheck required fields after cleaning.
        if (
            "NOTICE ID" not in cleaned_record
            or "NOTICE TITLE" not in cleaned_record
        ):
            continue

        seen_ids.add(normalized_id)

        records.append(cleaned_record)

    return records


# =========================================================
# 11. LOAD ACTUAL NOTICES FROM SECTION 15
# =========================================================

def load_actual_notices():

    if not NOTICE_FILE.exists():

        print("Notice file not found:", NOTICE_FILE)

        return []

    try:

        content = NOTICE_FILE.read_text(
            encoding="utf-8-sig"
        )

        section_text = extract_actual_notice_section(
            content
        )

        records = parse_notice_records(
            section_text
        )

        print("Actual notice records loaded:", len(records))

        return records

    except Exception as error:

        print("NOTICE FILE ERROR:", error)

        return []


# =========================================================
# 12. DATE PARSING
# =========================================================

def parse_notice_date(value):

    if not value:
        return None

    value = value.strip()

    formats = [
        "%Y-%m-%d",
        "%d-%m-%Y",
        "%d/%m/%Y",
        "%Y/%m/%d",
        "%d %B %Y",
        "%d %b %Y",
        "%B %d, %Y",
        "%b %d, %Y",
    ]

    for date_format in formats:

        try:

            return datetime.strptime(
                value,
                date_format
            )

        except ValueError:
            continue

    return None


# =========================================================
# 13. MATCH NOTICE CATEGORY
# =========================================================

CATEGORY_KEYWORDS = {

    "workshop": [
        "workshop",
        "training workshop",
        "technical training",
    ],

    "seminar": [
        "seminar",
        "guest lecture",
        "technical talk",
    ],

    "scholarship": [
        "scholarship",
        "financial assistance",
    ],

    "holiday": [
        "holiday",
        "working day",
    ],

    "sports": [
        "sports",
        "tournament",
        "sports competition",
    ],

    "events": [
        "event",
        "festival",
        "celebration",
        "college fest",
    ],

    "administrative": [
        "administrative",
        "office circular",
        "administrative circular",
    ],

    "university_notice": [
        "university",
        "jntuh",
    ],
}


def notice_matches_topic(record, topic):

    if not topic or topic in ["latest", "college_notice"]:
        return True

    category = normalize_notice_question(
        record.get("NOTICE CATEGORY", "")
    )

    title = normalize_notice_question(
        record.get("NOTICE TITLE", "")
    )

    description = normalize_notice_question(
        record.get("DESCRIPTION", "")
    )

    combined = category + " " + title + " " + description

    keywords = CATEGORY_KEYWORDS.get(topic, [])

    if not keywords:
        return True

    return any(
        contains_phrase(combined, keyword)
        for keyword in keywords
    )


# =========================================================
# 14. FILTER NOTICE RECORDS
# =========================================================

def filter_notice_records(records, question, topic):

    question_normalized = normalize_notice_question(
        question
    )

    wants_all = any(
        contains_phrase(question_normalized, phrase)
        for phrase in [
            "all notices",
            "all college notices",
            "show all notices",
        ]
    )

    wants_expired = any(
        contains_phrase(question_normalized, phrase)
        for phrase in [
            "expired notices",
            "old notices",
            "past notices",
            "completed notices",
            "cancelled notices",
        ]
    )

    filtered = []

    for record in records:

        status = normalize_notice_question(
            record.get("STATUS", "UNKNOWN")
        )

        if not wants_all and not wants_expired:

            if status in [
                "expired",
                "cancelled",
                "completed",
                "superseded",
            ]:
                continue

        if not notice_matches_topic(record, topic):
            continue

        branch = record.get(
            "APPLICABLE BRANCH",
            ""
        )

        branch_normalized = normalize_notice_question(
            branch
        )

        branch_aliases = {
            "cse": ["cse", "computer science"],
            "ece": ["ece", "electronics"],
            "civil": ["civil"],
            "mechanical": ["mechanical"],
            "aiml": [
                "aiml",
                "ai and ml",
                "artificial intelligence"
            ],
        }

        requested_branch = None

        for key, aliases in branch_aliases.items():

            if any(
                contains_phrase(question_normalized, alias)
                for alias in aliases
            ):

                requested_branch = key
                break

        if requested_branch and branch_normalized:

            if branch_normalized not in [
                "all",
                "all branches",
                "all students"
            ]:

                aliases = branch_aliases[requested_branch]

                if not any(
                    normalize_notice_question(alias)
                    in branch_normalized
                    for alias in aliases
                ):
                    continue

        filtered.append(record)

    return filtered


# =========================================================
# 15. SORT NOTICES BY PUBLISHED DATE
# =========================================================

def sort_notice_records(records):

    return sorted(
        records,
        key=lambda record: (
            parse_notice_date(
                record.get("PUBLISHED DATE", "")
            ) or datetime.min
        ),
        reverse=True
    )


# =========================================================
# 16. FORMAT ACTUAL NOTICE RESPONSE
# =========================================================

NOTICE_DISPLAY_FIELDS = [
    ("NOTICE ID", "Notice ID"),
    ("NOTICE CATEGORY", "Category"),
    ("ISSUING AUTHORITY", "Issued By"),
    ("PUBLISHED DATE", "Published Date"),
    ("APPLICABLE BRANCH", "Applicable Branch"),
    ("APPLICABLE YEAR", "Applicable Year"),
    ("APPLICABLE STUDENTS", "Applicable Students"),
    ("DESCRIPTION", "Description"),
    ("IMPORTANT INSTRUCTIONS", "Important Instructions"),
    ("EVENT DATE", "Event Date"),
    ("EVENT TIME", "Event Time"),
    ("VENUE", "Venue"),
    ("APPLICATION START DATE", "Application Start Date"),
    ("LAST DATE", "Last Date"),
    ("REGISTRATION FEE", "Registration Fee"),
    ("REQUIRED DOCUMENTS", "Required Documents"),
    ("CONTACT INFORMATION", "Contact Information"),
    ("OFFICIAL LINK", "Official Link"),
    ("STATUS", "Status"),
]


def format_actual_notice(record):

    title = record.get(
        "NOTICE TITLE",
        "Untitled Notice"
    )

    lines = [
        f"### {title}",
        ""
    ]

    for field, display_name in NOTICE_DISPLAY_FIELDS:

        value = record.get(field, "").strip()

        if not value:
            continue

        lines.append(f"**{display_name}:** {value}")
        lines.append("")

    return "\n".join(lines).strip()


def format_notice_response(records, question):

    if not records:

        return (
            "I couldn't find any matching actual college "
            "notices in Section 15 of my notice knowledge file.\n\n"
            "The notice file currently contains general notice "
            "guidance, but no matching published notice records "
            "are available."
        )

    records = sort_notice_records(records)

    records = records[:10]

    question_normalized = normalize_notice_question(
        question
    )

    if "latest" in question_normalized or "recent" in question_normalized:

        heading = "## Latest College Notices"

    else:

        heading = "## Matching College Notices"

    response_parts = [
        heading,
        "",
        f"Found {len(records)} matching notice(s).",
        ""
    ]

    for index, record in enumerate(records, 1):

        response_parts.append(
            f"### Notice {index}"
        )

        response_parts.append(
            format_actual_notice(record)
        )

        response_parts.append("")
        response_parts.append("---")
        response_parts.append("")

    return "\n".join(response_parts).strip()


# =========================================================
# 17. GENERAL NOTICE RAG RETRIEVAL
# =========================================================

def retrieve_general_notice_information(question, topic):

    retrieval_query = NOTICE_RETRIEVAL_QUERIES.get(
        topic,
        question
    )

    if question.lower() not in retrieval_query.lower():

        retrieval_query = question + " " + retrieval_query

    results = search_documents(
        retrieval_query,
        category="notice",
        top_k=12
    )

    if not results:
        return None

    expected_headings = NOTICE_SECTION_HEADINGS.get(
        topic,
        []
    )

    for result in results:

        text = result.get("text", "")

        heading = normalize_notice_question(
            " ".join(text.splitlines()[:4])
        )

        if any(
            normalize_notice_question(expected) in heading
            for expected in expected_headings
        ):

            return clean_notice_text(text)

    return None


# =========================================================
# 18. MAIN NOTICE AGENT
# =========================================================

def notice_agent(question):

    if not question or not str(question).strip():
        return None

    question = str(question).strip()

    topics = detect_notice_topics(question)

    primary_topic = get_primary_topic(topics)

    print("\n========== GENERAL NOTICE AGENT ==========")

    print("Question:", question)

    print("Detected topics:", topics)

    print("Primary topic:", primary_topic)

    if not is_notice_question(question, topics):

        print("Not a general notice question.")

        return None

    try:

        actual_records = load_actual_notices()

        print(
            "Actual notice records:",
            len(actual_records)
        )

        matching_records = filter_notice_records(
            actual_records,
            question,
            primary_topic
        )

        print(
            "Matching actual notices:",
            len(matching_records)
        )

        if actual_records:

            return format_notice_response(
                matching_records,
                question
            )

        print("No actual notice records are available.")

        return (
            "I couldn't find any actual published college "
            "notice records in Section 15 of my notice "
            "knowledge file.\n\n"
            "The knowledge file contains notice guidelines, "
            "but actual notice records have not been added yet. "
            "Please check the official college announcements."
        )

    except Exception as error:

        print("NOTICE AGENT ERROR:", error)

        return (
            "I encountered a problem while retrieving college "
            "notices. Please try again."
        )

    finally:

        print("==========================================\n")
