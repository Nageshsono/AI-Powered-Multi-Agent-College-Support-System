
import re
from pathlib import Path

from rag.retriever import search_documents


# =========================================================
# LIBRARY AGENT
# HYBRID: DIRECT EXTRACTION + RESTRICTED RAG FALLBACK
# SOURCE: documents/officials/library/1.txt ONLY
# =========================================================

BASE_DIR = Path(__file__).resolve().parents[1]

LIBRARY_FILE = (
    BASE_DIR
    / "documents"
    / "officials"
    / "library"
    / "1.txt"
)


# =========================================================
# TEXT NORMALIZATION
# =========================================================

def normalize_text(text):

    text = str(text or "").lower()
    text = text.replace("&", " and ")
    text = re.sub(r"[^a-z0-9\s]", " ", text)

    return re.sub(r"\s+", " ", text).strip()


# =========================================================
# BRANCH DETECTION
# =========================================================

def detect_branch(question):

    q = normalize_text(question)

    if any(x in q for x in [
        "cse ai and ml",
        "cse aiml",
        "computer science and engineering ai and ml",
        "artificial intelligence and machine learning",
        "aiml"
    ]):
        return "aiml"

    if re.search(r"\bcse\b", q) or (
        "computer science and engineering" in q
    ):
        return "cse"

    if re.search(r"\bece\b", q) or (
        "electronics and communication" in q
    ):
        return "ece"

    if "mechanical engineering" in q or re.search(
        r"\bmechanical\b", q
    ):
        return "mechanical"

    if "civil engineering" in q or re.search(
        r"\bcivil\b", q
    ):
        return "civil"

    return None


def detect_branch_from_heading(heading):

    h = normalize_text(heading)

    if (
        "cse ai and ml" in h
        or "cse aiml" in h
        or "aiml" in h
        or (
            "artificial intelligence" in h
            and "machine learning" in h
        )
    ):
        return "aiml"

    if "cse" in h or (
        "computer science and engineering" in h
    ):
        return "cse"

    if "ece" in h or (
        "electronics and communication" in h
    ):
        return "ece"

    if "mechanical" in h:
        return "mechanical"

    if "civil" in h:
        return "civil"

    return None


# =========================================================
# SUBJECT ALIASES
# =========================================================

SUBJECT_ALIASES = {

    "c programming": [
        "c programming",
        "programming in c"
    ],

    "operating systems": [
        "operating systems",
        "operating system",
        "os books"
    ],

    "database management systems": [
        "database management systems",
        "database management system",
        "dbms",
        "database systems"
    ],

    "cryptography and network security": [
        "cryptography and network security",
        "network security",
        "cryptography"
    ],

    "software engineering": [
        "software engineering",
        "uml"
    ],

    "engineering mathematics": [
        "engineering mathematics"
    ],

    "probability and statistics": [
        "probability and statistics",
        "probability",
        "statistics"
    ],

    "python programming": [
        "python programming",
        "python"
    ],

    "computer organization": [
        "computer organization",
        "computer architecture"
    ],

    "software engineering and uml": [
        "software engineering and uml",
        "uml"
    ],

    "network analysis": [
        "network analysis"
    ],

    "digital electronics": [
        "digital electronics",
        "digital fundamentals"
    ],

    "linear integrated circuits": [
        "linear integrated circuits",
        "linear integrated circuit",
        "op amps",
        "operational amplifiers"
    ],

    "basic electrical engineering": [
        "basic electrical engineering"
    ],

    "engineering mechanics": [
        "engineering mechanics",
        "mechanics"
    ],

    "renewable and non conventional energy": [
        "renewable and non conventional energy",
        "renewable energy",
        "non conventional energy"
    ],

    "highway engineering": [
        "highway engineering"
    ],

    "engineering hydrology": [
        "engineering hydrology",
        "hydrology"
    ],

    "irrigation engineering": [
        "irrigation engineering",
        "hydraulic structures"
    ],

    "earth": [
        "earth",
        "earthquake",
        "earthquake resistant design",
        "earthquake engineering"
    ],

    "earthquake resistant design of structures": [
        "earth",
        "earthquake",
        "earthquake resistant design",
        "earthquake engineering"
    ],

    "data structures": [
        "data structures",
        "data structure"
    ]
}


# =========================================================
# SUBJECT MATCHING
# =========================================================

def subject_matches(subject, question):

    q = normalize_text(question)
    s = normalize_text(subject)

    if s and s in q:
        return True

    aliases = SUBJECT_ALIASES.get(s, [])

    return any(
        normalize_text(alias) in q
        for alias in aliases
    )


def requested_subject_is_known(question):

    q = normalize_text(question)

    return any(
        normalize_text(alias) in q
        for aliases in SUBJECT_ALIASES.values()
        for alias in aliases
    )


def book_title_matches_request(book, question):

    q = normalize_text(question)
    title = normalize_text(book["title"])

    # Supports a book whose title contains the requested
    # subject, even if its library heading is broader.
    aliases = [
        normalize_text(alias)
        for aliases in SUBJECT_ALIASES.values()
        for alias in aliases
    ]

    return any(
        alias in q and alias in title
        for alias in aliases
        if len(alias) > 3
    )


# =========================================================
# EXTRACT BOOK RECORDS
# =========================================================

def extract_books(text):

    book_pattern = re.compile(
        r"^\s*BOOK\s+\d+\s*:\s*(?:\n|$)"
        r"(.*?)"
        r"(?=^\s*BOOK\s+\d+\s*:|\Z)",
        re.IGNORECASE | re.MULTILINE | re.DOTALL
    )

    books = []

    for match in book_pattern.finditer(text):

        block = match.group(1)

        title = re.search(
            r"^\s*(?:[-*]\s*)?(?:\*\*)?Title(?:\*\*)?\s*:\s*(.+?)\s*$",
            block,
            re.IGNORECASE | re.MULTILINE
        )

        author = re.search(
            r"^\s*(?:[-*]\s*)?(?:\*\*)?Authors?(?:\*\*)?\s*:\s*(.+?)\s*$",
            block,
            re.IGNORECASE | re.MULTILINE
        )

        book_type = re.search(
            r"^\s*(?:[-*]\s*)?(?:\*\*)?Type(?:\*\*)?\s*:\s*(.+?)\s*$",
            block,
            re.IGNORECASE | re.MULTILINE
        )

        if not title:
            continue

        books.append({
            "title": title.group(1).strip(),
            "authors": (
                author.group(1).strip()
                if author
                else "Not specified in the file"
            ),
            "type": (
                book_type.group(1).strip()
                if book_type
                else "Not specified in the file"
            )
        })

    return books


# =========================================================
# PARSE ORIGINAL LIBRARY FILE
# =========================================================

def parse_library_file():

    if not LIBRARY_FILE.is_file():

        raise FileNotFoundError(
            f"Library file not found: {LIBRARY_FILE}"
        )

    text = LIBRARY_FILE.read_text(
        encoding="utf-8"
    )

    sections = []

    section_pattern = re.compile(
        r"^\s*##\s*SECTION\s+\d+\s*:\s*(.*?)\s*$",
        re.IGNORECASE | re.MULTILINE
    )

    section_headers = list(
        section_pattern.finditer(text)
    )

    if not section_headers:

        raise ValueError(
            "No SECTION headings found in library/1.txt."
        )

    subject_pattern = re.compile(
        r"^\s*###\s*\d+\.\s*(.*?)\s*$",
        re.IGNORECASE | re.MULTILINE
    )

    for section_index, section_match in enumerate(
        section_headers
    ):

        section_start = section_match.end()

        section_end = (
            section_headers[section_index + 1].start()
            if section_index + 1 < len(section_headers)
            else len(text)
        )

        section_text = text[
            section_start:section_end
        ]

        branch_name = section_match.group(1).strip()

        branch = detect_branch_from_heading(
            branch_name
        )

        subject_headers = list(
            subject_pattern.finditer(section_text)
        )

        for subject_index, subject_match in enumerate(
            subject_headers
        ):

            subject_start = subject_match.end()

            subject_end = (
                subject_headers[subject_index + 1].start()
                if subject_index + 1 < len(subject_headers)
                else len(section_text)
            )

            subject_text = section_text[
                subject_start:subject_end
            ]

            subject_name = subject_match.group(1).strip()

            books = extract_books(subject_text)

            if books:

                sections.append({
                    "branch": branch,
                    "branch_name": branch_name,
                    "subject": subject_name,
                    "books": books
                })

    return sections


# =========================================================
# DUPLICATE REMOVAL
# =========================================================

def remove_duplicates(books):

    unique_books = []
    seen = set()

    for book in books:

        key = (
            normalize_text(book["title"]),
            normalize_text(book["authors"])
        )

        if key not in seen:

            seen.add(key)
            unique_books.append(book)

    return unique_books


# =========================================================
# FORMAT BOOKS
# =========================================================

def format_books(books):

    output = []

    for index, book in enumerate(books, 1):

        output.append(
            f"**{index}. {book['title']}**\n"
            f"- Author(s): {book['authors']}\n"
            f"- Type: {book['type']}"
        )

    return "\n\n".join(output)


# =========================================================
# QUERY TYPE DETECTION
# =========================================================

def is_author_question(question):

    q = normalize_text(question)

    return any(
        phrase in q
        for phrase in [
            "who wrote",
            "who is the author",
            "who are the authors",
            "author of",
            "authors of",
            "written by",
            "who has written"
        ]
    )


def is_availability_question(question):

    q = normalize_text(question)

    phrases = [
        "available in the library",
        "available in college library",
        "books available",
        "book availability",
        "is this book available",
        "is the book available",
        "do you have this book",
        "does the library have",
        "can i borrow",
        "is it available"
    ]

    return any(
        phrase in q for phrase in phrases
    )


# =========================================================
# RESTRICTED RAG FALLBACK
# =========================================================

def library_rag_fallback(question, branch):

    print("LIBRARY AGENT: Trying restricted RAG fallback")

    try:

        results = search_documents(
            question=question,
            category="library",
            filename="1.txt",
            exact_path=str(LIBRARY_FILE),
            top_k=10
        )

    except Exception as error:

        print("LIBRARY RAG ERROR:", error)
        return []

    valid_books = []

    for result in results:

        # Reject chunks from another branch.
        if branch and result.get("branch") != branch:
            continue

        retrieved_subject = result.get("subject", "")

        # Reject chunks whose subject does not match
        # the requested subject.
        if not subject_matches(
            retrieved_subject,
            question
        ):
            continue

        books = extract_books(
            result.get("text", "")
        )

        valid_books.extend(books)

    return remove_duplicates(valid_books)


# =========================================================
# MAIN LIBRARY AGENT
# =========================================================

def library_agent(question):

    print("\n========== LIBRARY AGENT ==========")
    print("Question:", question)
    print("Direct source:", LIBRARY_FILE)

    # -----------------------------------------------------
    # READ SOURCE
    # -----------------------------------------------------

    try:

        sections = parse_library_file()

    except FileNotFoundError:

        return (
            "The library knowledge file could not be found. "
            "Please check documents/officials/library/1.txt."
        )

    except (
        OSError,
        UnicodeDecodeError,
        ValueError
    ) as error:

        print("LIBRARY FILE ERROR:", error)

        return (
            "I could not read the library knowledge file "
            "correctly. Please check library/1.txt."
        )

    print("Library sections parsed:", len(sections))

    if not sections:

        return (
            "No structured book records were found "
            "in library/1.txt."
        )

    # -----------------------------------------------------
    # AVAILABILITY QUESTIONS
    # -----------------------------------------------------

    if is_availability_question(question):

        return (
            "The library knowledge file provides book "
            "recommendations, but it does not contain verified "
            "current inventory information. I cannot confirm "
            "whether a book is physically available."
        )

    # -----------------------------------------------------
    # BRANCH FILTER
    # -----------------------------------------------------

    branch = detect_branch(question)

    print("Detected branch:", branch)

    matching_sections = sections

    if branch:

        matching_sections = [
            section
            for section in sections
            if section["branch"] == branch
        ]

        if not matching_sections:

            return (
                f"I couldn't find book information for "
                f"{branch.upper()} in library/1.txt."
            )

    # -----------------------------------------------------
    # SUBJECT FILTER
    # -----------------------------------------------------

    matched_subjects = [
        section
        for section in matching_sections
        if subject_matches(
            section["subject"],
            question
        )
    ]

    # Direct subject match.
    if matched_subjects:

        matching_sections = matched_subjects

    else:

        # Check whether the requested subject appears
        # in an actual book title.
        title_matches = []

        if requested_subject_is_known(question):

            for section in matching_sections:

                matching_books = [
                    book
                    for book in section["books"]
                    if book_title_matches_request(
                        book,
                        question
                    )
                ]

                if matching_books:

                    title_matches.append({
                        **section,
                        "books": matching_books
                    })

            if title_matches:
                matching_sections = title_matches

            else:

                # Use RAG only for a recognized subject
                # that direct extraction could not resolve.
                rag_books = library_rag_fallback(
                    question,
                    branch
                )

                if rag_books:

                    print(
                        "LIBRARY AGENT: RAG fallback successful"
                    )

                    return (
                        "## Library Book Recommendations\n\n"
                        + format_books(rag_books)
                        + "\n\n**Source:** library/1.txt"
                        + "\n\nPhysical availability has not been verified."
                    )

                return (
                    "I couldn't find book recommendations for "
                    "this subject in the specified branch of "
                    "library/1.txt. Please check the subject name "
                    "or applicable JNTUH syllabus."
                )

        else:

            # No recognized subject was requested.
            # Branch-only queries may return all books for
            # that branch. Without a branch, ask for one.
            if not branch:

                return (
                    "Please mention your branch or subject so I "
                    "can retrieve the correct books from "
                    "library/1.txt."
                )

    # -----------------------------------------------------
    # AUTHOR QUESTIONS
    # -----------------------------------------------------

    if is_author_question(question):

        all_books = [
            book
            for section in matching_sections
            for book in section["books"]
        ]

        q = normalize_text(question)

        matching_books = [
            book
            for book in all_books
            if normalize_text(book["title"]) in q
        ]

        if not matching_books:
            matching_books = all_books

        return (
            "## Book Author Information\n\n"
            + format_books(
                remove_duplicates(matching_books)
            )
            + "\n\n**Source:** library/1.txt"
        )

    # -----------------------------------------------------
    # FORMAT FINAL RESPONSE
    # -----------------------------------------------------

    output = []

    for section in matching_sections:

        books = remove_duplicates(
            section["books"]
        )

        if not books:
            continue

        output.append(
            f"### {section['subject']}\n\n"
            + format_books(books)
        )

    if not output:

        return (
            "I couldn't find matching book records in "
            "documents/officials/library/1.txt."
        )

    print(
        "LIBRARY AGENT: Direct extraction successful"
    )

    return (
        "## Library Book Recommendations\n\n"
        + "\n\n".join(output)
        + "\n\n**Source:** library/1.txt"
        + "\n\nPhysical availability has not been verified."
    )
