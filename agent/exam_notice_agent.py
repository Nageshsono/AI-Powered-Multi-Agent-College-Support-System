
import re

from rag.retriever import search_documents


# =========================================================
# EXAM NOTICE AGENT
# JNTUH COLLEGE OF ENGINEERING WANAPARTHY
# =========================================================


# =========================================================
# EXAM TOPICS
# =========================================================

EXAM_TOPICS = {

    "timetable": [
        "timetable", "time table", "exam schedule",
        "examination schedule", "exam dates", "exam timings",
        "timetable clash", "time table clash",
        "timetable conflict", "exam clash",
        "clash between exams", "overlapping exams"
    ],

    "exam_fee": [
        "exam fee", "examination fee", "fee payment",
        "registration fee", "how much fee", "fee amount"
    ],

    "late_fee": [
        "late fee", "late fees", "fine", "penalty",
        "last date", "deadline", "missed the deadline"
    ],

    "hall_ticket": [
        "hall ticket", "halltickets", "admit card"
    ],

    "results": [
        "result", "results", "marks", "marks memo",
        "grade", "grades", "absent", "withheld"
    ],

    "revaluation": [
        "revaluation", "recounting", "rechecking",
        "challenge valuation", "rc", "rv"
    ],

    "supplementary": [
        "supplementary", "supply exam", "backlog",
        "backlogs", "failed subject", "arrear"
    ],

    "internal": [
        "internal exam", "mid exam", "mid examination",
        "mid 1", "mid 2", "internal marks"
    ],

    "practical": [
        "practical exam", "practical examination",
        "practical exams", "lab exam",
        "laboratory exam", "lab external",
        "lab internal", "viva"
    ],

    "attendance": [
        "attendance shortage", "low attendance",
        "detained", "condonation", "attendance percentage"
    ],

    "exam_rules": [
        "exam rules", "examination rules",
        "exam instructions", "malpractice", "exam hall"
    ],

    "one_time_chance": [
        "one time chance", "one-time chance", "otc"
    ],

    "postponement": [
        "postponed", "postponement", "rescheduled",
        "revised timetable", "exam cancelled"
    ],

    "grievance": [
        "exam complaint", "examination complaint",
        "exam grievance", "payment problem",
        "registration problem", "subject registration"
    ],
}


# =========================================================
# NORMALIZATION
# =========================================================

def normalize_exam_question(question):

    text = str(question or "").lower()
    text = text.replace("&", " and ")
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()

    return text


def contains_phrase(text, phrase):

    text = " " + normalize_exam_question(text) + " "
    phrase = " " + normalize_exam_question(phrase) + " "

    return phrase in text


# =========================================================
# TOPIC DETECTION
# =========================================================

def detect_exam_topics(question):

    detected = []

    for topic, keywords in EXAM_TOPICS.items():

        if any(
            contains_phrase(question, keyword)
            for keyword in keywords
        ):
            detected.append(topic)

    return detected


# =========================================================
# STUDENT PROBLEM DETECTION
# Specific problems are checked before general problems.
# =========================================================

STUDENT_PROBLEMS = {

    "fee_paid_not_updated": [
        "payment successful but not updated",
        "payment successful but",
        "fee paid but not updated",
        "amount deducted",
        "money deducted",
        "money debited",
        "payment not updated",
        "transaction successful",
    ],

    "hall_ticket_missing": [
        "hall ticket not generated",
        "hall ticket is not generated",
        "hall ticket not showing",
        "hall ticket is not showing",
        "cannot download hall ticket",
        "unable to download hall ticket",
        "hall ticket missing",
        "hall ticket not available",
    ],

    "absent_error": [
        "incorrectly marked absent",
        "wrongly marked absent",
        "attended but marked absent",
        "attended the exam but",
        "wrote the exam but marked absent",
        "present but absent",
        "marked absent",
    ],

    "withheld_result": [
        "result is withheld",
        "result withheld",
        "withheld result",
        "my result is not released",
    ],

    "practical_failure": [
        "failed practical",
        "failed in practical",
        "failed the practical examination",
        "failed lab exam",
        "failed laboratory examination",
        "failed in lab",
        "backlog in practical",
    ],

    "missed_deadline": [
        "missed the examination registration deadline",
        "missed exam registration deadline",
        "missed registration deadline",
        "missed the last date",
        "registration deadline is over",
        "last date is over",
        "missed the deadline",
        "exam fee deadline missed",
        "missed the examination fee deadline",
    ],

    "registration_missing": [
        "cannot register for a subject",
        "cannot register subject",
        "unable to register for a subject",
        "subject registration failed",
        "subject missing from registration",
        "subject not registered",
        "registration missing",
    ],

    "result_error": [
        "wrong marks",
        "wrong marks in my result",
        "marks are incorrect",
        "incorrect marks",
        "incorrect marks in my result",
        "marks shown are wrong",
        "result mistake",
        "incorrect result",
        "marks not calculated correctly",
        "marks calculation error",
        "marks are wrong",
    ],

    "timetable_conflict": [
        "timetable conflict",
        "time table conflict",
        "timetable clash",
        "time table clash",
        "clash between exams",
        "exam clash",
        "examination clash",
        "two exams at the same time",
        "two examinations at the same time",
        "exams scheduled at the same time",
        "overlapping examinations",
        "overlapping exams",
        "same date and time",
    ],

    "missed_exam": [
        "missed my exam",
        "missed my examination",
        "missed the exam",
        "missed the examination",
        "could not attend my exam",
        "could not attend my examination",
        "could not attend exam",
        "could not attend the examination",
        "unable to attend my exam",
        "unable to attend examination",
        "absent for exam",
        "absent for examination",
    ],
}


def detect_student_problem(question):

    for problem, keywords in STUDENT_PROBLEMS.items():

        if any(
            contains_phrase(question, keyword)
            for keyword in keywords
        ):
            return problem

    return None


# =========================================================
# RESPONSE STYLE
# =========================================================

def choose_response_style(question):

    if any(contains_phrase(question, word) for word in [
        "difference", "compare", "comparison", "versus", "vs"
    ]):
        return "comparison"

    if any(contains_phrase(question, word) for word in [
        "fee structure", "fee details", "late fee",
        "fee amount", "how much"
    ]):
        return "table"

    if any(contains_phrase(question, word) for word in [
        "how to", "steps", "procedure", "process",
        "apply", "download"
    ]):
        return "steps"

    return "conversational"


# =========================================================
# VERIFIED STUDENT PROBLEM GUIDANCE
# =========================================================

PROBLEM_RESPONSES = {

    "fee_paid_not_updated": """Your examination fee payment was successful, but the registration portal has not updated.

Follow these steps:

1. Keep your payment receipt.
2. Record the transaction reference number.
3. Check the examination registration portal again.
4. Contact the college examination branch.
5. Provide your payment evidence.
6. Ask for payment verification before making another payment.

Important: Do not pay twice without verification.""",

    "hall_ticket_missing": """Your hall ticket has not been generated.

Possible requirements that need verification include registration, fee payment and academic eligibility.

Follow these steps:

1. Check your examination registration status.
2. Verify your fee payment.
3. Confirm your academic eligibility.
4. Contact the college examination branch.
5. Ask which requirement is pending.

The exact reason for the missing hall ticket must be confirmed by the examination branch.""",

    "absent_error": """Your examination result shows absent even though you attended the examination.

This may indicate a discrepancy between your actual attendance and the examination attendance records. The reason must be verified by the college examination branch.

Follow these steps:

1. Keep your hall ticket.
2. Note the examination date and subject.
3. Preserve any permitted examination attendance evidence.
4. Contact the college examination branch.
5. Request verification of the examination attendance records.

Do not assume that the result will be changed automatically.""",

    "withheld_result": """Your examination result is showing as withheld.

A withheld result requires clarification from the college examination branch. The exact reason cannot be determined without official verification.

Follow these steps:

1. Verify your result status.
2. Contact the college examination branch.
3. Ask for the official reason.
4. Submit the required documents through the specified process.
5. Keep an acknowledgement of your complaint.""",

    "practical_failure": """You have failed a practical or laboratory examination.

Your next examination opportunity depends on the applicable regulation and examination notification.

Follow these steps:

1. Verify the subject and result.
2. Check the applicable supplementary examination notification.
3. Confirm your eligibility for the practical examination.
4. Contact the college examination branch if the procedure is unclear.
5. Follow the officially announced registration procedure.

Do not assume that every practical examination follows the same supplementary procedure.""",

    "missed_deadline": """You have missed the examination registration deadline.

Your available options depend on the applicable examination notification and whether an officially announced late-registration period exists.

Follow these steps:

1. Check the applicable examination notification.
2. Verify whether an officially announced late-fee period is available.
3. Confirm your regulation, semester and examination type.
4. Contact the college examination branch immediately.
5. Ask whether late registration or another permitted procedure is available.

Important: Do not assume that an extension will be granted. Historical fee amounts and deadlines must not be treated as current.""",

    "registration_missing": """Your subject is missing from examination registration.

This may require verification of the applicable semester, subject eligibility and registration records.

Follow these steps:

1. Check the subject against your applicable semester.
2. Save a screenshot of the registration page.
3. Contact the examination branch immediately.
4. Ask whether an official correction procedure exists.

Do not assume that the subject will be added automatically.""",

    "result_error": """You believe that your examination marks or result are incorrect.

Follow these steps:

1. Verify the subject code and subject name.
2. Check the official result.
3. Review the applicable RC/RV notification.
4. Confirm the application deadline.
5. Apply through the permitted procedure if eligible.
6. Save the application receipt.

The applicable notification determines the permitted procedure and deadline.""",

    "timetable_conflict": """You have noticed a timetable conflict between your examinations.

A timetable conflict must be clarified by the college examination branch or university.

Follow these steps:

1. Download or save the official examination timetable.
2. Identify the conflicting subjects.
3. Note the examination dates and sessions.
4. Contact the college examination branch immediately.
5. Request official clarification about the conflicting examinations.
6. Follow a revised timetable or instructions only if officially issued.

Important: Do not assume that an examination will automatically be rescheduled.""",

    "missed_exam": """You were unable to attend an examination.

The reason for your absence is important because the next eligible examination opportunity depends on the applicable regulation and university notification.

Common reasons for absence may include:

1. Illness or a medical emergency.
2. A family emergency.
3. Another unavoidable personal circumstance.

These are examples, not automatic grounds for an additional examination opportunity.

What you should do:

1. Contact the college examination branch as soon as possible.
2. Explain the actual reason for your absence.
3. Keep supporting documents, such as a medical certificate, if available and relevant.
4. Check the applicable academic regulation.
5. Ask about your next eligible regular or supplementary examination opportunity.

Important: Do not assume that a special examination will be provided. The college or university must confirm the applicable procedure.""",
}


# =========================================================
# PROBLEM-SPECIFIC RETRIEVAL QUERIES
# =========================================================

PROBLEM_RETRIEVAL_QUERIES = {

    "fee_paid_not_updated":
        "payment successful payment receipt transaction reference fee verification",

    "hall_ticket_missing":
        "hall ticket registration status fee payment academic eligibility",

    "absent_error":
        "student attended examination marked absent attendance record verification",

    "withheld_result":
        "examination result withheld official reason resolution procedure",

    "practical_failure":
        "failed practical laboratory supplementary examination eligibility",

    "missed_deadline":
        "examination registration deadline late fee notification registration period",

    "registration_missing":
        "subject missing examination registration correction procedure",

    "result_error":
        "PROBLEM 6 WRONG MARKS incorrect examination marks result verification revaluation recounting",

    "timetable_conflict":
        "PROBLEM 9 TIMETABLE CONFLICT overlapping examination dates sessions official clarification",

    "missed_exam":
        "PROBLEM 7 MISSED EXAMINATION reason for absence applicable regulation next eligible examination",
}


# =========================================================
# TOPIC RETRIEVAL QUERIES
# =========================================================

TOPIC_RETRIEVAL_QUERIES = {

    "timetable": "JNTUH examination timetable exam dates revised schedule",
    "exam_fee": "JNTUH examination fee structure regular supplementary",
    "late_fee": "JNTUH late examination fee registration deadline",
    "hall_ticket": "JNTUH hall ticket download registration",
    "results": "JNTUH examination results marks memo result verification",
    "revaluation": "JNTUH revaluation recounting RC RV procedure",
    "supplementary": "JNTUH supplementary backlog examination eligibility",
    "internal": "JNTUH internal mid examination internal marks",
    "practical": "JNTUH practical laboratory examination procedure",
    "attendance": "JNTUH attendance shortage condonation detention",
    "exam_rules": "JNTUH examination rules instructions malpractice",
    "one_time_chance": "JNTUH one time chance examination eligibility",
    "postponement": "JNTUH examination postponement revised timetable",
    "grievance": "JNTUH examination grievances student problems",
}


# =========================================================
# CLEAN RETRIEVED TEXT
# =========================================================

def clean_exam_text(text):

    lines = []

    for line in str(text).splitlines():

        line = line.replace("**", "")
        line = re.sub(r"^\s*#{1,6}\s*", "", line)

        if line.strip() in ["---", "***", "___"]:
            continue

        lines.append(line.rstrip())

    return "\n".join(lines).strip()


# =========================================================
# MAIN EXAM NOTICE AGENT
# =========================================================

def exam_notice_agent(question):

    if not question or not str(question).strip():

        return (
            "Please ask an examination-related question. "
            "I can help with examination fees, timetables, "
            "hall tickets, results, revaluation and student problems."
        )

    question = str(question).strip()

    topics = detect_exam_topics(question)
    problem = detect_student_problem(question)
    response_style = choose_response_style(question)

    print("\n========== EXAM NOTICE AGENT ==========")
    print("Question:", question)
    print("Detected topics:", topics)
    print("Student problem:", problem)
    print("Response style:", response_style)
    print("=======================================\n")

    # -----------------------------------------------------
    # SPECIFIC STUDENT PROBLEMS
    # -----------------------------------------------------

    if problem and problem in PROBLEM_RESPONSES:

        retrieval_query = (
            question + " " +
            PROBLEM_RETRIEVAL_QUERIES.get(problem, "")
        )

        try:

            results = search_documents(
                retrieval_query,
                category="exam",
                top_k=8
            )

            print("Problem-specific retrieval results:", len(results))

            for index, item in enumerate(results[:5], 1):

                heading = (
                    item.get("text", "").splitlines() or ["Unknown"]
                )[0]

                print(
                    f"Result {index}: "
                    f"Score={item.get('score')} "
                    f"Heading={heading}"
                )

        except Exception as error:

            print("Problem retrieval error:", error)

        # Focused guidance prevents unrelated chunks
        # from being mixed into the student response.
        return PROBLEM_RESPONSES[problem]

    # -----------------------------------------------------
    # GENERAL EXAMINATION QUESTIONS
    # -----------------------------------------------------

    if topics:

        primary_topic = topics[0]

        retrieval_query = (
            question + " " +
            TOPIC_RETRIEVAL_QUERIES.get(primary_topic, "")
        )

    else:

        retrieval_query = question

    try:

        results = search_documents(
            retrieval_query,
            category="exam",
            top_k=5
        )

        if not results and retrieval_query != question:

            results = search_documents(
                question,
                category="exam",
                top_k=5
            )

        if not results:

            return (
                "I couldn't find verified information for this "
                "examination question in the current knowledge base. "
                "Please check the latest official JNTUH examination "
                "notification."
            )

        # Return one best chunk to prevent unrelated sections
        # from being joined into a single answer.
        best_result = results[0]

        answer = clean_exam_text(
            best_result.get("text", "")
        )

        print("\nBEST EXAM RETRIEVAL:")
        print("Score:", best_result.get("score"))
        print("File:", best_result.get("filename"))
        print("Heading:", answer.splitlines()[0] if answer else "Empty")
        print("=======================================\n")

        if not answer:

            return (
                "I couldn't find a readable examination answer. "
                "Please check the latest official JNTUH notification."
            )

        return answer

    except Exception as error:

        print("EXAM NOTICE AGENT ERROR:", error)

        return (
            "I encountered a problem while retrieving examination "
            "information. Please try again."
        )
