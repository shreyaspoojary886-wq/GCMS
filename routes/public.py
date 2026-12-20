from flask import Blueprint, render_template, redirect, url_for, request, flash, jsonify
from flask_login import login_required, current_user
from models.waste import Bin, Complaint
from models.chatbot import Chatbot
from functools import wraps

public = Blueprint("public", __name__)


def public_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != "public":
            flash("Public access required.", "danger")
            return redirect(url_for("auth.login"))
        return f(*args, **kwargs)
    return decorated


@public.route("/dashboard")
@login_required
@public_required
def dashboard():
    my_complaints = Complaint.get_by_user(current_user.id)
    stats = {
        "total": len(my_complaints),
        "pending": sum(1 for c in my_complaints if c.get("status") == "Pending"),
        "in_progress": sum(1 for c in my_complaints if c.get("status") == "In Progress"),
        "resolved": sum(1 for c in my_complaints if c.get("status") == "Resolved"),
    }
    return render_template("public/dashboard.html", stats=stats,
                           complaints=my_complaints[:5])


@public.route("/complaint/new", methods=["GET", "POST"])
@login_required
@public_required
def new_complaint():
    bins = Bin.get_all()
    if request.method == "POST":
        photo = request.form.get("photo", "")
        Complaint.create(
            current_user.id, current_user.name,
            request.form.get("bin_id", ""),
            request.form["complaint_type"],
            request.form["description"],
            photo
        )
        flash("Complaint submitted successfully.", "success")
        return redirect(url_for("public.my_complaints"))
    return render_template("public/complaint_form.html", bins=bins)


@public.route("/complaints")
@login_required
@public_required
def my_complaints():
    complaints = Complaint.get_by_user(current_user.id)
    return render_template("public/complaints.html", complaints=complaints)


@public.route("/api/chat", methods=["POST"])
@login_required
@public_required
def chat():
    """API endpoint for chatbot responses"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "Invalid JSON"}), 400
        
        message = data.get("message", "").strip()
        
        if not message:
            return jsonify({"reply": "Please enter a message to get started."}), 400
        
        reply = Chatbot.get_response(message, role="public")
        return jsonify({"reply": reply})
    except Exception as e:
        return jsonify({"reply": "Sorry, I encountered an error. Please try again."}), 500
