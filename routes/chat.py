
from flask import (
    Blueprint,
    render_template,
    request,
    jsonify,
    session,
    redirect,
    url_for
)

import logging

from database.db import db
from models.chat import Chat
from orchestrator.query_router import route_query

chat_bp = Blueprint("chat", __name__)

logger = logging.getLogger(__name__)


# ==========================================
# DASHBOARD
# ==========================================

@chat_bp.route("/dashboard")
def dashboard():

    if not session.get("student_id"):
        return redirect(url_for("auth.login"))

    history = (
        Chat.query
        .filter_by(student_id=session["student_id"])
        .order_by(Chat.created_at.asc())
        .all()
    )

    return render_template(
        "dashboard.html",
        history=history,
        student_name=session.get("student_name", "Student")
    )


# ==========================================
# CHAT
# ==========================================

@chat_bp.route("/chat", methods=["POST"])
def chat():

    if not session.get("student_id"):
        return jsonify({"error": "Please log in first."}), 401

    data = request.get_json(silent=True) or {}
    question = (data.get("question") or "").strip()

    if not question:
        return jsonify({"error": "Please enter a question."}), 400

    try:

        logger.info("Received question: %s", question)

        answer = route_query(question)
        logger.warning("========== FINAL ROUTER ANSWER ==========")
        logger.warning("%s", answer)
        logger.warning("==========================================")

        logger.info("Agent response generated successfully.")

        if not answer:
            answer = (
                "I'm sorry, I couldn't find a relevant answer. "
                "Please try asking in another way."
            )

        item = Chat(
            student_id=session["student_id"],
            question=question,
            answer=answer
        )

        db.session.add(item)
        db.session.commit()

        return jsonify({
            "answer": answer,
            "chat_id": item.id
        })

    except Exception:

        db.session.rollback()

        logger.exception("CHAT PROCESSING ERROR")

        return jsonify({
            "error": "Unable to process your question. Please try again."
        }), 500


# ==========================================
# DELETE CHAT
# ==========================================

@chat_bp.route("/delete_chat/<int:chat_id>", methods=["DELETE"])
def delete_chat(chat_id):

    if not session.get("student_id"):
        return jsonify({
            "error": "Please log in first."
        }), 401

    item = Chat.query.filter_by(
        id=chat_id,
        student_id=session["student_id"]
    ).first()

    if not item:
        return jsonify({
            "error": "Conversation not found or access denied."
        }), 404

    try:

        db.session.delete(item)
        db.session.commit()

        return jsonify({
            "success": True,
            "message": "Conversation deleted successfully."
        }), 200

    except Exception:

        db.session.rollback()

        logger.exception("CHAT DELETION ERROR")

        return jsonify({
            "error": "Unable to delete conversation."
        }), 500
