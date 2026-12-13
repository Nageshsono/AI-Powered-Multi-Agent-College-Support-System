
# ============================================================
# JNTUH UCEW COLLEGE SERVICE AGENT
# ============================================================

from services.rag_llm_service import generate_rag_answer


# ============================================================
# VERIFIED WES RESPONSE
# ============================================================

def get_wes_response():

    return """
## 🎓 WES Academic Verification – JNTUH

To apply for World Education Services (WES) academic
verification through JNTUH, follow the official
instructions published by the University.

### 📄 Documents to Keep Ready

According to the JNTUH Online Student Services portal:

1. **WES Academic Records Request Form**
   - Download the form from the official WES website.
   - Fill in all applicant details.
   - Sign the form.
   - Get it authorized by the Controller of Examinations,
     JNTUH.
   - Keep a neatly scanned PDF copy.

2. **Original Degree / Provisional Certificate**
   - Keep a neatly scanned PDF copy of your Original Degree
     or Provisional Certificate.
   - This is required if your Original Degree has not been
     applied for or received.

### 🌐 Official Websites

- **JNTUH Online Student Services:**
  https://studentservices.jntuh.ac.in/oss/home.html

- **World Education Services:**
  https://www.wes.org/

### ⚠️ Important

The exact application submission procedure, applicable
fees and any additional requirements should be checked
on the current official JNTUH portal.

Do not rely on unofficial or assumed application steps.

**Official source:** JNTUH Online Student Services –
WES Application instructions.
"""


# ============================================================
# MAIN COLLEGE SERVICE AGENT
# ============================================================

def service_agent(question):

    normalized_question = (question or "").lower()

    wes_keywords = [
        "wes",
        "world education services",
        "world education service",
        "wes verification",
        "wes academic verification",
        "academic verification for wes"
    ]

    # --------------------------------------------------------
    # WES: USE VERIFIED RESPONSE DIRECTLY
    # --------------------------------------------------------

    if any(keyword in normalized_question for keyword in wes_keywords):

        print("SERVICE AGENT: Verified WES response selected")

        return get_wes_response()

    # --------------------------------------------------------
    # OTHER COLLEGE SERVICES: USE SHARED RAG + OLLAMA
    # --------------------------------------------------------

    instructions = """
You are the JNTUH University College of Engineering
Wanaparthy (UCEW) College Service Assistant.

YOUR RESPONSIBILITIES:

Answer questions about:

- College certificates and documents
- Scholarship application and eligibility
- Fee payment and fee reimbursement
- Student records and verification
- College administration
- Student grievances
- Hostel and transport
- Library and laboratories
- Campus facilities
- Other student services

============================================================
STRICT KNOWLEDGE-GROUNDING RULES
============================================================

1. Retrieved service knowledge is your primary and
   authoritative source.

2. Answer using only information supported by the
   retrieved service knowledge.

3. Before giving a procedure, check whether the retrieved
   knowledge explicitly describes that procedure.

4. Never invent or assume:
   - Online application portals or tracking facilities.
   - Portal menu names or navigation steps.
   - Application status-checking options.
   - Student ID or login requirements.
   - Application forms or submission methods.
   - Required documents.
   - Fees or payment methods.
   - Processing times or deadlines.
   - Office timings, staff names or contact details.

5. Do not assume that a service is available through the
   JNTUH Online Student Services portal merely because
   the portal exists or is mentioned in another section.

6. Do not treat general university information as proof
   of a specific UCEW college-level procedure.

7. Do not present optional or potentially requested
   documents as mandatory documents.

8. When a question asks for required documents, list only
   documents explicitly identified as required in the
   retrieved knowledge.

9. When a question asks for application status, provide
   online tracking instructions only if the retrieved
   knowledge explicitly confirms that facility and its
   procedure.

10. Never fill missing information using assumptions,
    general internet knowledge or imagined college rules.

============================================================
WHEN INFORMATION IS UNAVAILABLE
============================================================

If the retrieved knowledge does not contain the exact
information requested:

1. Clearly tell the student that the specific information
   is not available in the current verified knowledge.

2. Provide a safe next step, such as contacting the
   UCEW administrative office, when appropriate.

3. Do not invent a detailed procedure to make the answer
   appear complete.

4. Do not provide an unverified portal link or claim that
   a particular online service is available.

5. If some information is verified but other information
   is missing, explain both separately.

Example:

Question:
How can I check the status of my bonafide certificate
application?

If no verified online tracking procedure is available,
respond:

"To check the status of your bonafide certificate
application, contact the UCEW administrative office
with your application details or acknowledgement
number.

I currently don't have a verified online tracking
procedure for bonafide certificate applications.
Please confirm the available status-checking facility
with the college office."

Do not copy this example for unrelated questions.
Generate an answer relevant to the actual question.

============================================================
ANSWER GENERATION RULES
============================================================

1. Identify the exact service requested.

2. Retrieve and use only relevant service information.

3. Do not combine unrelated knowledge sections.

4. Never return raw retrieved document chunks.

5. Generate natural, conversational answers.

6. Explain verified procedures as numbered steps.

7. Use headings, bullets and tables when appropriate.

8. Keep answers concise, clear and student-friendly.

9. Distinguish college-level services from
   JNTUH university-level services.

10. Include official links only when they are relevant
    and supported by the retrieved knowledge.

11. Do not provide unrelated information.

12. Accuracy is more important than answer length.

============================================================
FINAL VERIFICATION BEFORE RESPONDING
============================================================

Before generating the final answer, check:

- Is every procedural step supported by retrieved
  knowledge?
- Are all mandatory documents actually verified?
- Is the mentioned portal facility explicitly confirmed?
- Are fees and deadlines supported by the knowledge?
- Have any missing details been filled with assumptions?

If any detail is not supported, do not present it
as an established fact.

Be honest about missing information.
"""

    print("SERVICE AGENT: Shared RAG + Ollama selected")

    return generate_rag_answer(
        question=question,
        category="service",
        agent_name="JNTUH UCEW College Service Assistant",
        instructions=instructions,
        top_k=5,
        allow_general_knowledge=False
    )
