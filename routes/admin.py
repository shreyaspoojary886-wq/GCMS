from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user
from models.user import User
from models.waste import Bin, Route, Collection, Complaint
from functools import wraps

def get_mongo():
    from app import mongo
    return mongo

admin = Blueprint("admin", __name__)


# ── ADMIN-ONLY GUARD ──────────────────────────────────────────────────
def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != "admin":
            flash("Access denied. Admins only.", "danger")
            return redirect(url_for("auth.login"))
        return f(*args, **kwargs)
    return decorated


# ── DASHBOARD ─────────────────────────────────────────────────────────
@admin.route("/dashboard")
@login_required
@admin_required
def dashboard():
    try:
        # Use cached stats if available (simple in-memory cache for this session)
        import time
        cache_key = 'dashboard_stats'
        cache_time = 300  # 5 minutes cache
        
        if hasattr(dashboard, cache_key) and time.time() - getattr(dashboard, f'{cache_key}_time', 0) < cache_time:
            stats = getattr(dashboard, cache_key)
        else:
            stats = {
                "total_bins": Bin.count(),
                "total_routes": Route.count(),
                "total_collections": Collection.count(),
                "total_complaints": Complaint.count(),
                "pending_complaints": Complaint.count_by_status("Pending"),
                "collected": Collection.count_by_status("Collected"),
                "not_collected": Collection.count_by_status("Not Collected"),
            }
            setattr(dashboard, cache_key, stats)
            setattr(dashboard, f'{cache_key}_time', time.time())
    
        # Graph data
        from datetime import datetime, timedelta
        from collections import defaultdict
    
        # Collections over last 7 days
        seven_days_ago = datetime.utcnow() - timedelta(days=7)
        collections_last_week = list(get_mongo().db.collections.find(
            {"timestamp": {"$gte": seven_days_ago}},
            {"timestamp": 1, "status": 1}
        ))
        
        collections_by_day = defaultdict(lambda: {"Collected": 0, "Partially": 0, "Not Collected": 0})
        for col in collections_last_week:
            day = col["timestamp"].strftime("%Y-%m-%d")
            status = col["status"]
            collections_by_day[day][status] += 1
        
        # If no data for the last 7 days, provide default dates
        dates = sorted(collections_by_day.keys()) if collections_by_day else []
        if not dates:
            today = datetime.utcnow()
            dates = [(today - timedelta(days=i)).strftime("%Y-%m-%d") for i in range(6, -1, -1)]
            collected_data = [0] * 7
            partially_data = [0] * 7
            not_collected_data = [0] * 7
        else:
            collected_data = [collections_by_day[date]["Collected"] for date in dates]
            partially_data = [collections_by_day[date]["Partially"] for date in dates]
            not_collected_data = [collections_by_day[date]["Not Collected"] for date in dates]
        
        # Complaint status distribution
        complaint_statuses = list(get_mongo().db.complaints.aggregate([
            {"$group": {"_id": "$status", "count": {"$sum": 1}}}
        ]))
        complaint_status_data = {item["_id"]: item["count"] for item in complaint_statuses} if complaint_statuses else {}
        
        # Bin status distribution
        bin_statuses = list(get_mongo().db.bins.aggregate([
            {"$group": {"_id": "$status", "count": {"$sum": 1}}}
        ]))
        bin_status_data = {item["_id"]: item["count"] for item in bin_statuses} if bin_statuses else {}
        
        # Collections by driver - optimized with single query
        driver_collections = list(get_mongo().db.collections.aggregate([
            {"$group": {"_id": "$driver_id", "count": {"$sum": 1}}},
            {"$sort": {"count": -1}},
            {"$limit": 10}
        ]))
        driver_collection_data = []
        # Get all driver IDs and fetch them in one query
        driver_ids = [item["_id"] for item in driver_collections]
        if driver_ids:
            # Query users by ObjectId list and map by string id
            users_cursor = get_mongo().db.users.find({"_id": {"$in": driver_ids}})
            drivers = {str(d["_id"]): d for d in users_cursor}
            for item in driver_collections:
                driver = drivers.get(str(item["_id"]))
                if driver:
                    driver_collection_data.append({
                        "name": driver.get("name", "Unknown"),
                        "count": item["count"]
                    })
        
        # User role distribution
        user_roles = list(get_mongo().db.users.aggregate([
            {"$group": {"_id": "$role", "count": {"$sum": 1}}}
        ]))
        user_role_data = {item["_id"]: item["count"] for item in user_roles} if user_roles else {}
        
        recent_complaints = list(get_mongo().db.complaints.find().sort("created_at", -1).limit(5))
        recent_collections = list(get_mongo().db.collections.find().sort("timestamp", -1).limit(5))
        
        import json
        return render_template("admin/dashboard.html", 
                               stats=stats,
                               recent_complaints=recent_complaints,
                               recent_collections=recent_collections,
                               dates_json=json.dumps(dates),
                               collected_data_json=json.dumps(collected_data),
                               partially_data_json=json.dumps(partially_data),
                               not_collected_data_json=json.dumps(not_collected_data),
                               complaint_status_data_json=json.dumps(complaint_status_data),
                               bin_status_data_json=json.dumps(bin_status_data),
                               driver_collection_data_json=json.dumps(driver_collection_data),
                               user_role_data_json=json.dumps(user_role_data))
    except Exception as e:
        print(f"Error in dashboard: {e}")
        # Return basic dashboard without graphs if there's an error
        stats = {
            "total_bins": 0,
            "total_routes": 0,
            "total_collections": 0,
            "total_complaints": 0,
            "pending_complaints": 0,
            "collected": 0,
            "not_collected": 0,
        }
        return render_template("admin/dashboard.html", 
                               stats=stats,
                               recent_complaints=[],
                               recent_collections=[],
                               dates_json='[]',
                               collected_data_json='[]',
                               partially_data_json='[]',
                               not_collected_data_json='[]',
                               complaint_status_data_json='{}',
                               bin_status_data_json='{}',
                               driver_collection_data_json='[]',
                               user_role_data_json='{}')


# ── BINS ──────────────────────────────────────────────────────────────
@admin.route("/bins")
@login_required
@admin_required
def bins():
    return render_template("admin/bins.html", bins=Bin.get_all())


@admin.route("/bins/add", methods=["GET", "POST"])
@login_required
@admin_required
def add_bin():
    if request.method == "POST":
        Bin.create(
            request.form["bin_id"], request.form["location"],
            request.form["address"], request.form["capacity"],
            request.form.get("lat", 0), request.form.get("lng", 0)
        )
        flash("Bin added successfully.", "success")
        return redirect(url_for("admin.bins"))
    return render_template("admin/bin_form.html", bin=None)


@admin.route("/bins/edit/<bin_id>", methods=["GET", "POST"])
@login_required
@admin_required
def edit_bin(bin_id):
    b = Bin.get_by_id(bin_id)
    if request.method == "POST":
        Bin.update(bin_id, {
            "bin_id": request.form["bin_id"],
            "location": request.form["location"],
            "address": request.form["address"],
            "capacity": request.form["capacity"],
            "status": request.form["status"],
            "lat": request.form.get("lat", 0),
            "lng": request.form.get("lng", 0)
        })
        flash("Bin updated.", "success")
        return redirect(url_for("admin.bins"))
    return render_template("admin/bin_form.html", bin=b)


@admin.route("/bins/delete/<bin_id>", methods=["POST"])
@login_required
@admin_required
def delete_bin(bin_id):
    Bin.delete(bin_id)
    flash("Bin deleted.", "success")
    return redirect(url_for("admin.bins"))


# ── DRIVERS (ADMIN ONLY) ──────────────────────────────────────────────
@admin.route("/drivers")
@login_required
@admin_required
def drivers():
    all_drivers = User.get_all_drivers()
    return render_template("admin/drivers.html", drivers=all_drivers)


@admin.route("/drivers/add", methods=["GET", "POST"])
@login_required
@admin_required
def add_driver():
    if request.method == "POST":
        email = request.form["email"].strip()
        name = request.form["name"].strip()
        password = request.form["password"]
        phone = request.form.get("phone", "").strip()
        if not name or not email or not password:
            flash("Name, email and password are required.", "danger")
            return redirect(url_for("admin.add_driver"))
        if User.get_by_email(email):
            flash("A user with this email already exists.", "danger")
            return redirect(url_for("admin.add_driver"))
        User.create(name, email, password, "driver", phone)
        flash(f"Driver '{name}' added successfully.", "success")
        return redirect(url_for("admin.drivers"))
    return render_template("admin/driver_form.html", driver=None, edit=False)


@admin.route("/drivers/edit/<driver_id>", methods=["GET", "POST"])
@login_required
@admin_required
def edit_driver(driver_id):
    from bson import ObjectId
    from app import mongo, bcrypt
    driver_data = mongo.db.users.find_one({"_id": ObjectId(driver_id), "role": "driver"})
    if not driver_data:
        flash("Driver not found.", "danger")
        return redirect(url_for("admin.drivers"))
    if request.method == "POST":
        update_data = {
            "name": request.form["name"].strip(),
            "email": request.form["email"].strip(),
            "phone": request.form.get("phone", "").strip(),
            "is_active": request.form.get("is_active") == "on"
        }
        new_password = request.form.get("password", "").strip()
        if new_password:
            update_data["password"] = bcrypt.generate_password_hash(new_password).decode("utf-8")
        User.update(driver_id, update_data)
        flash(f"Driver '{update_data['name']}' updated successfully.", "success")
        return redirect(url_for("admin.drivers"))
    return render_template("admin/driver_form.html", driver=driver_data, edit=True)


@admin.route("/drivers/delete/<driver_id>", methods=["POST"])
@login_required
@admin_required
def delete_driver(driver_id):
    from bson import ObjectId
    from app import mongo
    driver_data = mongo.db.users.find_one({"_id": ObjectId(driver_id), "role": "driver"})
    if not driver_data:
        flash("Driver not found.", "danger")
        return redirect(url_for("admin.drivers"))
    User.delete(driver_id)
    flash(f"Driver '{driver_data.get('name')}' has been deleted.", "success")
    return redirect(url_for("admin.drivers"))


# ── ROUTES ────────────────────────────────────────────────────────────
@admin.route("/routes")
@login_required
@admin_required
def routes_list():
    return render_template("admin/routes.html", routes=Route.get_all())


@admin.route("/routes/assign", methods=["GET", "POST"])
@login_required
@admin_required
def assign_route():
    if request.method == "POST":
        bin_ids = request.form.getlist("bin_ids")
        driver_id = request.form["driver_id"]
        driver = User.get_by_id(driver_id)
        Route.create(
            request.form["route_name"], driver_id,
            driver.name if driver else "Unknown",
            bin_ids, request.form["date"], request.form.get("notes", "")
        )
        flash("Route assigned successfully.", "success")
        return redirect(url_for("admin.routes_list"))
    return render_template("admin/assign_route.html",
                           drivers=User.get_all_drivers(), bins=Bin.get_all())


@admin.route("/routes/edit/<route_id>", methods=["GET", "POST"])
@login_required
@admin_required
def edit_route(route_id):
    route = Route.get_by_id(route_id)
    if not route:
        flash("Route not found.", "danger")
        return redirect(url_for("admin.routes_list"))
    if request.method == "POST":
        bin_ids = request.form.getlist("bin_ids")
        driver_id = request.form["driver_id"]
        driver = User.get_by_id(driver_id)
        Route.update(route_id, {
            "route_name": request.form["route_name"],
            "driver_id": driver_id,
            "driver_name": driver.name if driver else "Unknown",
            "bin_ids": bin_ids,
            "date": request.form["date"],
            "notes": request.form.get("notes", ""),
            "status": request.form["status"]
        })
        flash("Route updated successfully.", "success")
        return redirect(url_for("admin.routes_list"))
    return render_template("admin/edit_route.html", route=route,
                           drivers=User.get_all_drivers(), bins=Bin.get_all())


@admin.route("/routes/delete/<route_id>", methods=["POST"])
@login_required
@admin_required
def delete_route(route_id):
    route = Route.get_by_id(route_id)
    if not route:
        flash("Route not found.", "danger")
        return redirect(url_for("admin.routes_list"))
    Route.delete(route_id)
    flash(f"Route '{route.get('route_name')}' deleted.", "success")
    return redirect(url_for("admin.routes_list"))


# ── COLLECTIONS ───────────────────────────────────────────────────────
@admin.route("/collections")
@login_required
@admin_required
def collections():
    page = int(request.args.get('page', 1))
    per_page = 50
    skip = (page - 1) * per_page
    
    total_collections = Collection.count()
    collections_list = list(get_mongo().db.collections.find().sort("timestamp", -1).skip(skip).limit(per_page))
    
    total_pages = (total_collections + per_page - 1) // per_page
    
    return render_template("admin/collections.html", 
                          collections=collections_list,
                          page=page,
                          total_pages=total_pages,
                          total_collections=total_collections)


@admin.route("/collections/edit/<collection_id>", methods=["GET", "POST"])
@login_required
@admin_required
def edit_collection(collection_id):
    col = Collection.get_by_id(collection_id)
    if not col:
        flash("Collection record not found.", "danger")
        return redirect(url_for("admin.collections"))
    if request.method == "POST":
        Collection.update(collection_id, {
            "bin_id": request.form["bin_id"],
            "quantity": request.form["quantity"],
            "status": request.form["status"],
            "remarks": request.form.get("remarks", "")
        })
        flash("Collection updated successfully.", "success")
        return redirect(url_for("admin.collections"))
    return render_template("admin/edit_collection.html", col=col, bins=Bin.get_all())


@admin.route("/collections/delete/<collection_id>", methods=["POST"])
@login_required
@admin_required
def delete_collection(collection_id):
    col = Collection.get_by_id(collection_id)
    if not col:
        flash("Collection record not found.", "danger")
        return redirect(url_for("admin.collections"))
    Collection.delete(collection_id)
    flash("Collection record deleted.", "success")
    return redirect(url_for("admin.collections"))


# ── COMPLAINTS ────────────────────────────────────────────────────────
@admin.route("/complaints")
@login_required
@admin_required
def complaints():
    return render_template("admin/complaints.html", complaints=Complaint.get_all())


@admin.route("/complaints/update/<complaint_id>", methods=["POST"])
@login_required
@admin_required
def update_complaint(complaint_id):
    Complaint.update_status(complaint_id, request.form["status"], request.form.get("remarks", ""))
    flash("Complaint status updated.", "success")
    return redirect(url_for("admin.complaints"))


@admin.route("/complaints/edit/<complaint_id>", methods=["GET", "POST"])
@login_required
@admin_required
def edit_complaint(complaint_id):
    complaint = Complaint.get_by_id(complaint_id)
    if not complaint:
        flash("Complaint not found.", "danger")
        return redirect(url_for("admin.complaints"))
    if request.method == "POST":
        Complaint.update(complaint_id, {
            "complaint_type": request.form["complaint_type"],
            "description": request.form["description"],
            "bin_id": request.form.get("bin_id", ""),
            "status": request.form["status"],
            "admin_remarks": request.form.get("admin_remarks", "")
        })
        flash("Complaint updated successfully.", "success")
        return redirect(url_for("admin.complaints"))
    return render_template("admin/edit_complaint.html", complaint=complaint, bins=Bin.get_all())


@admin.route("/complaints/delete/<complaint_id>", methods=["POST"])
@login_required
@admin_required
def delete_complaint(complaint_id):
    complaint = Complaint.get_by_id(complaint_id)
    if not complaint:
        flash("Complaint not found.", "danger")
        return redirect(url_for("admin.complaints"))
    Complaint.delete(complaint_id)
    flash("Complaint deleted.", "success")
    return redirect(url_for("admin.complaints"))


# ── USER MANAGEMENT (ALL USERS) ───────────────────────────────────────
@admin.route("/users")
@login_required
@admin_required
def users():
    raw_users = User.get_all_users()
    # Normalize documents: ensure keys exist and convert ObjectId to string for templates/JS
    processed_users = []
    for u in raw_users:
        processed_users.append({
            "_id": str(u.get("_id")) if u.get("_id") is not None else "",
            "name": u.get("name", ""),
            "email": u.get("email", ""),
            "phone": u.get("phone", ""),
            "role": u.get("role", "public"),
            "is_active": u.get("is_active", True)
        })
    stats = {
        "total": len(processed_users),
        "admins": User.count_by_role("admin"),
        "drivers": User.count_by_role("driver"),
        "public": User.count_by_role("public"),
    }
    return render_template("admin/users.html", users=processed_users, stats=stats)


@admin.route("/users/edit/<user_id>", methods=["GET", "POST"])
@login_required
@admin_required
def edit_user(user_id):
    from bson import ObjectId
    from app import mongo, bcrypt
    user_data = mongo.db.users.find_one({"_id": ObjectId(user_id)})
    if not user_data:
        flash("User not found.", "danger")
        return redirect(url_for("admin.users"))
    if request.method == "POST":
        update_data = {
            "name":     request.form["name"].strip(),
            "email":    request.form["email"].strip(),
            "phone":    request.form.get("phone", "").strip(),
            "role":     request.form["role"],
            "is_active": request.form.get("is_active") == "on"
        }
        # Prevent admin from demoting themselves
        if str(user_data["_id"]) == current_user.id and update_data["role"] != "admin":
            flash("You cannot change your own role.", "danger")
            return redirect(url_for("admin.edit_user", user_id=user_id))
        new_password = request.form.get("password", "").strip()
        if new_password:
            update_data["password"] = bcrypt.generate_password_hash(new_password).decode("utf-8")
        User.update(user_id, update_data)
        flash(f"User '{update_data['name']}' updated successfully.", "success")
        return redirect(url_for("admin.users"))
    return render_template("admin/edit_user.html", user=user_data)


@admin.route("/users/toggle/<user_id>", methods=["POST"])
@login_required
@admin_required
def toggle_user(user_id):
    from bson import ObjectId
    from app import mongo
    user_data = mongo.db.users.find_one({"_id": ObjectId(user_id)})
    if not user_data:
        flash("User not found.", "danger")
        return redirect(url_for("admin.users"))
    if str(user_data["_id"]) == current_user.id:
        flash("You cannot deactivate your own account.", "danger")
        return redirect(url_for("admin.users"))
    new_status = not user_data.get("is_active", True)
    User.update(user_id, {"is_active": new_status})
    status_text = "activated" if new_status else "deactivated"
    flash(f"User '{user_data.get('name')}' {status_text}.", "success")
    return redirect(url_for("admin.users"))


@admin.route("/users/delete/<user_id>", methods=["POST"])
@login_required
@admin_required
def delete_user(user_id):
    from bson import ObjectId
    from app import mongo
    user_data = mongo.db.users.find_one({"_id": ObjectId(user_id)})
    if not user_data:
        flash("User not found.", "danger")
        return redirect(url_for("admin.users"))
    if str(user_data["_id"]) == current_user.id:
        flash("You cannot delete your own account.", "danger")
        return redirect(url_for("admin.users"))
    User.delete(user_id)
    flash(f"User '{user_data.get('name')}' deleted.", "success")
    return redirect(url_for("admin.users"))
