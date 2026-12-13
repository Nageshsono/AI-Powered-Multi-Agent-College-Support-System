
import re
from pathlib import Path


CAREER_FILE = "1.txt"

BRANCHES = {
    "cse": "Computer Science and Engineering",
    "aiml": "CSE (Artificial Intelligence and Machine Learning)",
    "ece": "Electronics and Communication Engineering",
    "mechanical": "Mechanical Engineering",
    "civil": "Civil Engineering"
}


# ==================================================
# 1. TEXT NORMALIZATION
# ==================================================

def normalize_text(text):
    text = (text or "").lower()
    text = text.replace("&", " and ")
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


# ==================================================
# 2. LOAD CAREER KNOWLEDGE
# ==================================================

def load_career_knowledge():

    project_root = Path(__file__).resolve().parent.parent

    file_path = (
        project_root
        / "documents"
        / "officials"
        / "career"
        / CAREER_FILE
    )

    try:
        content = file_path.read_text(encoding="utf-8")

        print("Career knowledge loaded successfully.")
        print("Career file:", file_path)
        print("Characters loaded:", len(content))

        return content

    except (OSError, UnicodeDecodeError) as error:

        print("Career knowledge loading error:", error)
        return ""


# ==================================================
# 3. BRANCH DETECTION
# ==================================================

def detect_branch(question):

    q = normalize_text(question)

    aiml_keywords = [
        "aiml",
        "ai and ml",
        "ai ml",
        "artificial intelligence",
        "machine learning",
        "cse ai",
        "cse and ai",
        "cse artificial intelligence"
    ]

    if any(keyword in q for keyword in aiml_keywords):
        return "aiml"

    if any(keyword in q for keyword in [
        "cse",
        "computer science",
        "computer engineering"
    ]):
        return "cse"

    if any(keyword in q for keyword in [
        "ece",
        "electronics",
        "communication engineering"
    ]):
        return "ece"

    if "mechanical" in q:
        return "mechanical"

    if "civil" in q:
        return "civil"

    return None


# ==================================================
# 4. YEAR DETECTION
# ==================================================

def detect_year(question):

    q = normalize_text(question)

    # Detect complete year ranges first.
    range_patterns = [
        r"\bfrom\s+1st\s+year\s+to\s+4th\s+year\b",
        r"\b1st\s+year\s+to\s+4th\s+year\b",
        r"\bfirst\s+year\s+to\s+fourth\s+year\b",
        r"\b1st\s+to\s+4th\s+year\b",
        r"\bfirst\s+to\s+fourth\s+year\b",
        r"\ball\s+four\s+years\b",
        r"\bfour\s+year\s+roadmap\b",
        r"\byear\s+wise\s+roadmap\b",
        r"\byearly\s+roadmap\b"
    ]

    for pattern in range_patterns:

        if re.search(pattern, q):
            return "All Years"

    patterns = {
        "first": "1st Year",
        "1st": "1st Year",
        "second": "2nd Year",
        "2nd": "2nd Year",
        "third": "3rd Year",
        "3rd": "3rd Year",
        "fourth": "4th Year",
        "4th": "4th Year"
    }

    for pattern, year in patterns.items():

        if re.search(r"\b" + pattern + r"\s+year\b", q):
            return year

    return None


# ==================================================
# 5. CAREER QUESTION DETECTION
# ==================================================

def is_career_question(question):

    q = normalize_text(question)

    keywords = [
        "career",
        "job",
        "jobs",
        "placement",
        "placements",
        "internship",
        "internships",
        "salary",
        "resume",
        "cv",
        "interview",
        "higher education",
        "higher studies",
        "government job",
        "government jobs",
        "gate",
        "upsc",
        "ssc",
        "certification",
        "certifications",
        "skills",
        "skill",
        "career path",
        "roadmap",
        "projects",
        "project ideas",
        "entrepreneurship",
        "freelancing",
        "software developer",
        "data scientist",
        "machine learning engineer",
        "ai engineer",
        "career opportunities",
        "what should i learn",
        "what to learn",
        "how to prepare",
        "technical knowledge",
        "programming language",
        "programming languages",
        "coding language",
        "coding languages",
        "which language",
        "what language",
        "languages should",
        "technical skills",
        "skills to learn",
        "tools to learn"
    ]

    if any(keyword in q for keyword in keywords):
        return True

    if re.search(r"\bwhat should\b.*\blearn\b", q):
        return True

    if re.search(r"\bwhat can\b.*\blearn\b", q):
        return True

    if re.search(
        r"\bwhat\b.*\b(software|tools|languages|programming|skills)\b.*\b(learn|use|know|should)\b",
        q
    ):
        return True

    return False


# ==================================================
# 6. TOPIC DETECTION
# ==================================================

TOPIC_KEYWORDS = {

    "roadmap": [
        "roadmap",
        "career path",
        "learning path",
        "step by step",
        "how to become"
    ],

    "projects": [
        "project",
        "projects",
        "project ideas",
        "mini project",
        "major project"
    ],

    "internship": [
        "internship",
        "internships",
        "intern"
    ],

    "government": [
        "government",
        "upsc",
        "ssc",
        "gate",
        "government exam",
        "government job"
    ],

    "resume": [
        "resume",
        "cv",
        "curriculum vitae"
    ],

    "interview": [
        "interview",
        "technical interview",
        "hr interview",
        "interview questions"
    ],

    "salary": [
        "salary",
        "package",
        "pay scale",
        "income"
    ],

    "certifications": [
        "certification",
        "certifications",
        "certificate",
        "online courses"
    ],

    "higher_education": [
        "higher education",
        "higher studies",
        "mtech",
        "ms",
        "mba",
        "research",
        "phd"
    ],

    "skills": [
        "skill",
        "skills",
        "what should i learn",
        "what to learn",
        "technical knowledge",
        "technical skills",
        "programming language",
        "programming languages",
        "coding language",
        "coding languages",
        "which language",
        "what language",
        "languages should",
        "language should",
        "software tools",
        "tools to learn",
        "tools should i learn",
        "what software",
        "software should",
        "software to learn",
        "software"
    ],

    "jobs": [
        "jobs",
        "what jobs",
        "jobs can",
        "jobs for",
        "job opportunities",
        "job roles",
        "career opportunities",
        "career options",
        "employment opportunities"
    ]
}


def detect_topic(question):

    q = normalize_text(question)

    priority = [
        "roadmap",
        "projects",
        "internship",
        "government",
        "resume",
        "interview",
        "salary",
        "certifications",
        "higher_education",
        "skills",
        "jobs"
    ]

    for topic in priority:

        keywords = TOPIC_KEYWORDS.get(topic, [])

        for keyword in keywords:

            keyword = normalize_text(keyword)

            if re.search(
                r"\b" + re.escape(keyword) + r"\b",
                q
            ):
                return topic

    if re.search(r"\bwhat should\b.*\blearn\b", q):
        return "skills"

    if re.search(r"\bwhat can\b.*\blearn\b", q):
        return "skills"

    return "general"


# ==================================================
# 7. BRANCH SECTION HEADINGS
# ==================================================

BRANCH_MARKERS = {

    "aiml": [
        "career opportunities and skills for cse ai and ml students",
        "career opportunities and skills for cse artificial intelligence and machine learning students"
    ],

    "cse": [
        "career opportunities for cse students",
        "career opportunities for computer science students"
    ],

    "ece": [
        "career opportunities for ece students",
        "career opportunities for electronics and communication engineering students"
    ],

    "mechanical": [
        "career opportunities for mechanical engineering",
        "career opportunities for mechanical students"
    ],

    "civil": [
        "career opportunities for civil engineering",
        "career opportunities for civil students"
    ]
}


def is_branch_heading(line):

    normalized = normalize_text(line)

    for markers in BRANCH_MARKERS.values():

        for marker in markers:

            if normalize_text(marker) in normalized:
                return True

    return False


def extract_branch_section(context, branch):

    if not context or not branch:
        return ""

    markers = BRANCH_MARKERS.get(branch, [])
    lines = context.splitlines()

    start_index = -1

    for i, line in enumerate(lines):

        normalized = normalize_text(line)

        if any(
            normalize_text(marker) in normalized
            for marker in markers
        ):
            start_index = i
            break

    if start_index == -1:

        print("CAREER AGENT: Branch heading not found:", branch)
        return ""

    end_index = len(lines)

    for i in range(start_index + 1, len(lines)):

        if is_branch_heading(lines[i]):
            end_index = i
            break

    extracted = "\n".join(
        lines[start_index:end_index]
    ).strip()

    print("CAREER AGENT: Branch section found:", branch)
    print("CAREER AGENT: Extracted characters:", len(extracted))

    return extracted


# ==================================================
# 8. BRANCH-WISE ROADMAP EXTRACTION
# ==================================================

ROADMAP_MARKERS = {

    "cse": [
        "cse career roadmap year wise learning plan"
    ],

    "aiml": [
        "cse ai and ml career roadmap year wise learning plan"
    ],

    "ece": [
        "ece career roadmap year wise learning plan"
    ],

    "mechanical": [
        "mechanical engineering career roadmap year wise learning plan"
    ],

    "civil": [
        "civil engineering career roadmap year wise learning plan"
    ]
}


def is_roadmap_heading(line):

    normalized = normalize_text(line)

    for markers in ROADMAP_MARKERS.values():

        for marker in markers:

            if normalize_text(marker) in normalized:
                return True

    return False


def extract_branch_roadmap(full_context, branch):

    if not full_context or not branch:
        return ""

    markers = ROADMAP_MARKERS.get(branch, [])
    lines = full_context.splitlines()

    start_index = -1

    for i, line in enumerate(lines):

        normalized = normalize_text(line)

        if any(
            normalize_text(marker) in normalized
            for marker in markers
        ):
            start_index = i
            break

    if start_index == -1:

        print("CAREER AGENT: Roadmap not found:", branch)
        return ""

    end_index = len(lines)

    for i in range(start_index + 1, len(lines)):

        normalized = normalize_text(lines[i])

        # Stop when another branch roadmap begins.
        if is_roadmap_heading(lines[i]):
            end_index = i
            break

        # Stop before common roadmap guidelines.
        if normalized.startswith(
            "common roadmap guidelines"
        ):
            end_index = i
            break

        if normalized.startswith(
            "end of career guidance knowledge base"
        ):
            end_index = i
            break

    roadmap = "\n".join(
        lines[start_index:end_index]
    ).strip()

    print("CAREER AGENT: Branch roadmap found:", branch)
    print("CAREER AGENT: Roadmap characters:", len(roadmap))

    return roadmap


# ==================================================
# 9. YEAR-WISE ROADMAP EXTRACTION
# ==================================================

YEAR_HEADINGS = {
    "1st Year": [
        "first year",
        "1st year"
    ],
    "2nd Year": [
        "second year",
        "2nd year"
    ],
    "3rd Year": [
        "third year",
        "3rd year"
    ],
    "4th Year": [
        "fourth year",
        "4th year"
    ]
}


def detect_year_heading(line):

    normalized = normalize_text(line)

    for year, headings in YEAR_HEADINGS.items():

        for heading in headings:

            if normalized.startswith(heading):
                return year

    return None


def extract_requested_year(roadmap, year):

    if not roadmap:
        return ""

    if not year or year == "All Years":
        return roadmap

    lines = roadmap.splitlines()

    start_index = -1

    for i, line in enumerate(lines):

        if detect_year_heading(line) == year:
            start_index = i
            break

    if start_index == -1:

        print("CAREER AGENT: Requested year not found:", year)
        return ""

    end_index = len(lines)

    for i in range(start_index + 1, len(lines)):

        detected = detect_year_heading(lines[i])

        if detected and detected != year:
            end_index = i
            break

        normalized = normalize_text(lines[i])

        if normalized.startswith("career specialization options"):
            end_index = i
            break

    return "\n".join(
        lines[start_index:end_index]
    ).strip()


# ==================================================
# 10. TOPIC SECTION HEADINGS
# ==================================================

SECTION_STARTS = {

    "skills": [
        "important technical skills",
        "technical skills",
        "skills required",
        "skills to learn",
        "required skills",
        "essential skills"
    ],

    "projects": [
        "suggested projects",
        "project ideas",
        "recommended projects",
        "projects for students"
    ],

    "roadmap": [
        "recommended learning roadmap",
        "career roadmap",
        "learning roadmap",
        "career preparation roadmap",
        "year wise roadmap"
    ],

    "jobs": [
        "job roles",
        "job opportunities",
        "employment opportunities"
    ],

    "internship": [
        "internship opportunities",
        "internship guidance",
        "internship preparation",
        "internships"
    ],

    "government": [
        "government jobs",
        "government career opportunities",
        "competitive examinations"
    ],

    "higher_education": [
        "higher education",
        "higher studies",
        "postgraduate opportunities"
    ],

    "resume": [
        "resume preparation",
        "resume building",
        "resume tips"
    ],

    "interview": [
        "interview preparation",
        "interview tips",
        "technical interview"
    ],

    "salary": [
        "salary information",
        "salary expectations",
        "salary"
    ],

    "certifications": [
        "certifications and learning",
        "recommended certifications",
        "certification courses",
        "learning platforms"
    ]
}


# ==================================================
# 11. TOPIC EXTRACTION
# ==================================================

def is_topic_heading(line):

    normalized = normalize_text(line)

    for headings in SECTION_STARTS.values():

        for heading in headings:

            heading = normalize_text(heading)

            if normalized.startswith(heading):
                return True

    return False


def extract_topic_section(context, topic):

    if not context:
        return ""

    keywords = SECTION_STARTS.get(topic, [])

    if not keywords:
        return ""

    lines = context.splitlines()

    start_index = -1

    for i, line in enumerate(lines):

        normalized = normalize_text(line)

        for keyword in keywords:

            if normalize_text(keyword) in normalized:

                start_index = i
                break

        if start_index != -1:
            break

    if start_index == -1:
        return ""

    selected_lines = []

    for i in range(start_index, len(lines)):

        line = lines[i].strip()

        if i > start_index:

            if is_branch_heading(line):
                break

            if is_topic_heading(line):
                break

            if line.startswith("==="):
                break

        selected_lines.append(line)

    return "\n".join(selected_lines).strip()


# ==================================================
# 12. CLEAN CONTENT
# ==================================================

def clean_line(line):

    line = line.strip()

    line = re.sub(r"^#{1,6}\s*", "", line)

    line = re.sub(r"\*\*(.*?)\*\*", r"\1", line)
    line = re.sub(r"\*(.*?)\*", r"\1", line)
    line = re.sub(r"__(.*?)__", r"\1", line)
    line = re.sub(r"_(.*?)_", r"\1", line)

    line = re.sub(r"`([^`]+)`", r"\1", line)

    line = re.sub(r"^\s*[-*•]+\s*", "", line)
    line = re.sub(r"^\s*\d+[\.\)]\s*", "", line)

    line = re.sub(
        r"^\s*[A-Z][\.\)]\s*",
        "",
        line,
        flags=re.IGNORECASE
    )

    return line.strip()


def get_content_lines(section):

    result = []

    ignored_headings = {
        "suggested projects",
        "recommended projects",
        "project ideas",
        "projects for students",
        "important technical skills",
        "essential technical skills",
        "technical skills",
        "skills to learn",
        "job roles",
        "career opportunities",
        "job opportunities",
        "employment opportunities",
        "learning tip",
        "career guidance"
    }

    for line in section.splitlines():

        line = clean_line(line)

        if not line:
            continue

        normalized = normalize_text(line)

        if normalized in ignored_headings:
            continue

        if set(line) <= {"=", "-", "_", " "}:
            continue

        if is_branch_heading(line):
            continue

        if line not in result:
            result.append(line)

    return result


# ==================================================
# 13. ROADMAP FORMATTER
# ==================================================

def format_roadmap(roadmap):

    if not roadmap:
        return ""

    output = [
        "🗺️ Year-Wise Career Roadmap",
        ""
    ]

    for raw_line in roadmap.splitlines():

        line = raw_line.strip()

        if not line:
            output.append("")
            continue

        normalized = normalize_text(line)

        # Remove separator lines.
        if set(line) <= {"=", "-", "_", " "}:
            continue

        # Remove the main roadmap title.
        if "career roadmap" in normalized and "year wise" in normalized:
            continue

        # Keep the branch name.
        if normalized.startswith("branch "):
            output.append(f"**{line}**")
            output.append("")
            continue

        year_heading = detect_year_heading(line)

        if year_heading:
            output.append(f"### 📅 {line}")
            output.append("")
            continue

        if normalized.startswith("learning goals"):
            output.append("**🎯 Learning Goals**")
            continue

        if normalized.startswith("recommended activities"):
            output.append("")
            output.append("**🛠️ Recommended Activities**")
            continue

        if normalized.startswith("suggested projects"):
            output.append("")
            output.append("**🚀 Suggested Projects**")
            continue

        if normalized.startswith("career specialization options"):
            output.append("")
            output.append("**💼 Career Specialization Options**")
            continue

        if normalized.startswith("important roadmap guidelines"):
            output.append("")
            output.append("**📌 Important Roadmap Guidelines**")
            continue

        if normalized.startswith("end of"):
            continue

        output.append(line)

    return "\n".join(output).strip()


# ==================================================
# 14. SKILLS FORMATTER
# ==================================================

def format_skills_table(section):

    lines = get_content_lines(section)

    if not lines:
        return ""

    output = [
        "🎯 Essential Technical Skills",
        ""
    ]

    for index, line in enumerate(lines[:30], start=1):
        output.append(f"{index}. {line}")

    return "\n".join(output)


# ==================================================
# 15. TOPIC TITLES
# ==================================================

TOPIC_TITLES = {

    "skills": "🎯 Skills to Learn",
    "projects": "🚀 Recommended Projects",
    "roadmap": "🗺️ Learning Roadmap",
    "jobs": "💼 Career Opportunities",
    "internship": "🏢 Internship Guidance",
    "government": "🏛️ Government Job Opportunities",
    "higher_education": "🎓 Higher Education",
    "resume": "📄 Resume Preparation",
    "interview": "🗣️ Interview Preparation",
    "salary": "💰 Salary Information",
    "certifications": "📚 Certifications and Learning",
    "general": "🌟 Career Guidance"
}


# ==================================================
# 16. GENERAL RESPONSE FORMATTER
# ==================================================

def format_general_section(section, topic):

    if not section:
        return ""

    lines = get_content_lines(section)

    if not lines:
        return ""

    title = TOPIC_TITLES.get(
        topic,
        "🌟 Career Guidance"
    )

    output = [
        title,
        ""
    ]

    for index, line in enumerate(lines, start=1):

        if topic == "roadmap":
            output.append(f"Step {index}: {line}")
        else:
            output.append(f"{index}. {line}")

    return "\n".join(output)


# ==================================================
# 17. PROJECT FORMATTER
# ==================================================

def format_projects(section):

    if not section:
        return ""

    lines = get_content_lines(section)

    if not lines:
        return ""

    output = [
        "🚀 Recommended Projects",
        ""
    ]

    for index, line in enumerate(lines[:20], start=1):
        output.append(f"{index}. {line}")

    return "\n".join(output)


# ==================================================
# 18. CAREER FLOWCHART
# ==================================================

def generate_career_flowchart(branch, year=None):

    branch_name = BRANCHES.get(
        branch,
        "Engineering"
    )

    if branch == "aiml":
        specialization = "AI and ML Skills"
        career = "AI Engineer / ML Engineer"

    elif branch == "cse":
        specialization = "Programming and DSA"
        career = "Software Developer"

    elif branch == "ece":
        specialization = "Electronics and Embedded Systems"
        career = "Electronics Engineer"

    elif branch == "mechanical":
        specialization = "Design and Manufacturing"
        career = "Mechanical Engineer"

    elif branch == "civil":
        specialization = "Construction and Structural Skills"
        career = "Civil Engineer"

    else:
        specialization = "Core Engineering Skills"
        career = "Engineering Professional"

    return (
        f"1. Start with {branch_name} fundamentals\n"
        f"2. Develop {specialization}\n"
        f"3. Build practical projects\n"
        f"4. Learn industry tools\n"
        f"5. Gain internship experience\n"
        f"6. Prepare your resume and interview skills\n"
        f"7. Apply for {career} roles"
    )


# ==================================================
# 19. MULTI-SECTION BRANCH RESPONSE
# ==================================================

def format_multi_section_branch_response(context, branch):

    output = []

    jobs_section = extract_topic_section(
        context,
        "jobs"
    )

    skills_section = extract_topic_section(
        context,
        "skills"
    )

    projects_section = extract_topic_section(
        context,
        "projects"
    )

    if jobs_section:

        output.append(
            format_general_section(
                jobs_section,
                "jobs"
            )
        )

    else:
        print("CAREER AGENT: Job roles section not found")

    if skills_section:

        output.append(
            format_skills_table(
                skills_section
            )
        )

    else:
        print("CAREER AGENT: Technical skills section not found")

    if projects_section:

        output.append(
            format_projects(
                projects_section
            )
        )

    else:
        print("CAREER AGENT: Projects section not found")

    output = [
        section for section in output
        if section
    ]

    if not output:
        return ""

    return "\n\n".join(output)


# ==================================================
# 20. MAIN RESPONSE FORMATTER
# ==================================================

def format_career_response(
    question,
    context,
    branch=None,
    year=None
):

    topic = detect_topic(question)

    branch_name = BRANCHES.get(branch)

    output = []

    if branch_name:
        output.append(f"🎓 Branch: {branch_name}")

    if year:
        output.append(f"📅 Academic Year: {year}")

    q = normalize_text(question)

    complete_request = any(
        keyword in q
        for keyword in [
            "complete",
            "comprehensive",
            "full"
        ]
    )

    # --------------------------------------------------
    # COMPLETE BRANCH CAREER GUIDANCE
    # --------------------------------------------------

    if branch and complete_request:

        print("CAREER AGENT: Complete branch response selected")

        sections = []

        branch_response = format_multi_section_branch_response(
            context,
            branch
        )

        if branch_response:
            sections.append(branch_response)

        full_context = load_career_knowledge()

        roadmap = extract_branch_roadmap(
            full_context,
            branch
        )

        if roadmap:
            sections.append(format_roadmap(roadmap))

        if sections:

            output.append("\n\n".join(sections))

            output.extend([
                "",
                "🌟 Learning Tip",
                "Focus on fundamentals, practise regularly, "
                "build practical projects and improve your "
                "communication skills."
            ])

            return "\n\n".join(output)

    # --------------------------------------------------
    # BRANCH-WISE YEAR ROADMAP
    # --------------------------------------------------

    if topic == "roadmap" and branch:

        full_context = load_career_knowledge()

        roadmap = extract_branch_roadmap(
            full_context,
            branch
        )

        if roadmap:

            requested_roadmap = extract_requested_year(
                roadmap,
                year
            )

            formatted = format_roadmap(
                requested_roadmap
            )

            if formatted:
                output.append(formatted)

            else:
                output.extend([
                    "📚 Information Not Found",
                    "",
                    f"The requested {year} roadmap "
                    "could not be found in the career "
                    "knowledge base."
                ])

        else:

            output.extend([
                "📚 Information Not Found",
                "",
                "The branch-specific year-wise roadmap "
                "could not be found in the career knowledge base."
            ])

        output.extend([
            "",
            "🌟 Learning Tip",
            "Follow your academic curriculum, strengthen "
            "your fundamentals and build practical projects."
        ])

        return "\n\n".join(output)

    # --------------------------------------------------
    # EXISTING SINGLE-TOPIC EXTRACTION
    # --------------------------------------------------

    section = extract_topic_section(
        context,
        topic
    )

    common_topics = [
        "government",
        "higher_education",
        "internship",
        "resume",
        "interview",
        "salary",
        "certifications"
    ]

    if not section and topic in common_topics:

        full_context = load_career_knowledge()

        section = extract_topic_section(
            full_context,
            topic
        )

    formatted = ""

    if topic == "skills" and section:

        formatted = format_skills_table(section)

    elif topic == "projects" and section:

        formatted = format_projects(section)

    elif section:

        formatted = format_general_section(
            section,
            topic
        )

    if formatted:

        output.append(formatted)

    else:

        output.extend([
            "📚 Information Not Found",
            "",
            f"I couldn't find the requested "
            f"{topic.replace('_', ' ')} information "
            f"in the career knowledge base."
        ])

    output.extend([
        "",
        "🌟 Learning Tip",
        "Focus on fundamentals, practise regularly, "
        "build practical projects and improve your "
        "communication skills."
    ])

    return "\n\n".join(output)


# ==================================================
# 21. MAIN CAREER AGENT
# ==================================================

def career_agent(question):

    if not is_career_question(question):
        return None

    branch = detect_branch(question)

    year = detect_year(question)

    topic = detect_topic(question)

    print("\n========== CAREER AGENT ==========")
    print("Question:", question)
    print("Detected branch:", branch)
    print("Detected year:", year)
    print("Detected topic:", topic)

    context = load_career_knowledge()

    if not context:

        return (
            "⚠️ Career knowledge file could not be loaded. "
            "Please check documents/officials/career/1.txt."
        )

    # Extract the original branch section for jobs,
    # skills and projects. Roadmaps are extracted
    # separately from the complete knowledge file.

    if branch:

        branch_context = extract_branch_section(
            context,
            branch
        )

        if branch_context:
            context = branch_context

        elif topic in [
            "skills",
            "projects",
            "roadmap",
            "jobs"
        ]:

            return (
                "📚 I couldn't find the requested branch section "
                "in the career knowledge base. "
                "Please verify its heading."
            )

    response = format_career_response(
        question=question,
        context=context,
        branch=branch,
        year=year
    )

    print("CAREER AGENT: Response generated successfully.")

    return response
