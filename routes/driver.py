from flask import Blueprint, render_template, redirect, url_for, request, flash, jsonify
from flask_login import login_required, current_user
from models.waste import Route, Collection, Bin
from models.chatbot import Chatbot
from functools import wraps

driver = Blueprint("driver", __name__)


def driver_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != "driver":
            flash("Driver access required.", "danger")
            return redirect(url_for("auth.login"))
        return f(*args, **kwargs)
    return decorated


@driver.route("/dashboard")
@login_required
@driver_required
def dashboard():
    my_routes = Route.get_by_driver(current_user.id)
    my_collections = Collection.get_by_driver(current_user.id)
    stats = {
        "total_routes": len(my_routes),
        "completed": sum(1 for r in my_routes if r.get("status") == "Completed"),
        "pending": sum(1 for r in my_routes if r.get("status") == "Pending"),
        "total_collections": len(my_collections)
    }
    return render_template("driver/dashboard.html", stats=stats,
                           routes=my_routes[:5], collections=my_collections[:5])


@driver.route("/routes")
@login_required
@driver_required
def my_routes():
    routes = Route.get_by_driver(current_user.id)
    return render_template("driver/routes.html", routes=routes)


@driver.route("/routes/<route_id>/collect", methods=["GET", "POST"])
@login_required
@driver_required
def collect(route_id):
    route = Route.get_by_id(route_id)
    if not route:
        flash("Route not found.", "danger")
        return redirect(url_for("driver.my_routes"))

    bins = []
    for bid in route.get("bin_ids", []):
        b = Bin.get_all()
        for bn in b:
            if bn.get("bin_id") == bid:
                bins.append(bn)
                break

    if request.method == "POST":
        bin_id = request.form.get("bin_id")
        # Compute status server-side to prevent tampering: derive from quantity vs bin capacity
        quantity = request.form.get("quantity", "0")
        remarks = request.form.get("remarks", "")
        arrival_photo = request.form.get("arrival_photo", "")
        completion_photo = request.form.get("completion_photo", "")
        lat = request.form.get("lat")
        lng = request.form.get("lng")

        # find bin capacity
        cap = 0
        for bn in Bin.get_all():
            if bn.get("bin_id") == bin_id:
                try:
                    cap = float(bn.get("capacity", 0))
                except Exception:
                    cap = 0
                break

        try:
            qty_num = float(quantity)
        except Exception:
            qty_num = 0

        if qty_num <= 0:
            status = "Not Collected"
        else:
            if cap > 0 and qty_num >= cap:
                status = "Collected"
            else:
                status = "Partially"

        Collection.create(route_id, current_user.id, bin_id,
                          arrival_photo, completion_photo,
                          quantity, status, remarks, lat, lng)

        if status == "Collected":
            Route.update_status(route_id, "Completed")

        flash("Collection recorded.", "success")
        return redirect(url_for("driver.my_routes"))

    return render_template("driver/collect.html", route=route, bins=bins)


@driver.route("/collections")
@login_required
@driver_required
def my_collections():
    cols = Collection.get_by_driver(current_user.id)
    return render_template("driver/collections.html", collections=cols)


@driver.route("/api/chat", methods=["POST"])
@login_required
@driver_required
def chat():
    """API endpoint for chatbot responses"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "Invalid JSON"}), 400
        
        message = data.get("message", "").strip()
        
        if not message:
            return jsonify({"reply": "Please enter a message to get started."}), 400
        
        reply = Chatbot.get_response(message, role="driver")
        return jsonify({"reply": reply})
    except Exception as e:
        return jsonify({"reply": "Sorry, I encountered an error. Please try again."}), 500
