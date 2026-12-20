from bson import ObjectId
from datetime import datetime

def get_mongo():
    from app import mongo
    return mongo


class Bin:
    @staticmethod
    def create(bin_id, location, address, capacity, lat, lng):
        return get_mongo().db.bins.insert_one({
            "bin_id": bin_id,
            "location": location,
            "address": address,
            "capacity": capacity,
            "lat": lat,
            "lng": lng,
            "status": "Active",
            "created_at": datetime.utcnow()
        }).inserted_id

    @staticmethod
    def get_all():
        return list(get_mongo().db.bins.find())

    @staticmethod
    def get_by_id(bin_id):
        return get_mongo().db.bins.find_one({"_id": ObjectId(bin_id)})

    @staticmethod
    def update(bin_id, data):
        get_mongo().db.bins.update_one({"_id": ObjectId(bin_id)}, {"$set": data})

    @staticmethod
    def delete(bin_id):
        get_mongo().db.bins.delete_one({"_id": ObjectId(bin_id)})

    @staticmethod
    def count():
        return get_mongo().db.bins.count_documents({})


class Route:
    @staticmethod
    def create(route_name, driver_id, driver_name, bin_ids, date, notes=""):
        return get_mongo().db.routes.insert_one({
            "route_name": route_name,
            "driver_id": driver_id,
            "driver_name": driver_name,
            "bin_ids": bin_ids,
            "date": date,
            "notes": notes,
            "status": "Pending",
            "created_at": datetime.utcnow()
        }).inserted_id

    @staticmethod
    def get_all():
        return list(get_mongo().db.routes.find().sort("created_at", -1))

    @staticmethod
    def get_by_driver(driver_id):
        return list(get_mongo().db.routes.find({"driver_id": driver_id}).sort("date", -1))

    @staticmethod
    def get_by_id(route_id):
        return get_mongo().db.routes.find_one({"_id": ObjectId(route_id)})

    @staticmethod
    def update_status(route_id, status):
        get_mongo().db.routes.update_one({"_id": ObjectId(route_id)}, {"$set": {"status": status}})

    @staticmethod
    def update(route_id, data):
        get_mongo().db.routes.update_one({"_id": ObjectId(route_id)}, {"$set": data})

    @staticmethod
    def delete(route_id):
        get_mongo().db.routes.delete_one({"_id": ObjectId(route_id)})

    @staticmethod
    def count():
        return get_mongo().db.routes.count_documents({})


class Collection:
    @staticmethod
    def create(route_id, driver_id, bin_id, arrival_photo, completion_photo,
               quantity, status, remarks="", lat=None, lng=None):
        return get_mongo().db.collections.insert_one({
            "route_id": route_id,
            "driver_id": driver_id,
            "bin_id": bin_id,
            "arrival_photo": arrival_photo,
            "completion_photo": completion_photo,
            "quantity": quantity,
            "status": status,  # Collected / Partially / Not Collected
            "remarks": remarks,
            "lat": lat,
            "lng": lng,
            "timestamp": datetime.utcnow()
        }).inserted_id

    @staticmethod
    def get_all():
        return list(get_mongo().db.collections.find().sort("timestamp", -1))

    @staticmethod
    def get_by_driver(driver_id):
        return list(get_mongo().db.collections.find({"driver_id": driver_id}).sort("timestamp", -1))

    @staticmethod
    def get_by_route(route_id):
        return list(get_mongo().db.collections.find({"route_id": route_id}))

    @staticmethod
    def count():
        return get_mongo().db.collections.count_documents({})

    @staticmethod
    def count_by_status(status):
        return get_mongo().db.collections.count_documents({"status": status})

    @staticmethod
    def get_by_id(collection_id):
        return get_mongo().db.collections.find_one({"_id": ObjectId(collection_id)})

    @staticmethod
    def update(collection_id, data):
        get_mongo().db.collections.update_one({"_id": ObjectId(collection_id)}, {"$set": data})

    @staticmethod
    def delete(collection_id):
        get_mongo().db.collections.delete_one({"_id": ObjectId(collection_id)})


class Complaint:
    @staticmethod
    def create(user_id, user_name, bin_id, complaint_type, description, photo=None):
        return get_mongo().db.complaints.insert_one({
            "user_id": user_id,
            "user_name": user_name,
            "bin_id": bin_id,
            "complaint_type": complaint_type,
            "description": description,
            "photo": photo,
            "status": "Pending",
            "admin_remarks": "",
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }).inserted_id

    @staticmethod
    def get_all():
        return list(get_mongo().db.complaints.find().sort("created_at", -1))

    @staticmethod
    def get_by_user(user_id):
        return list(get_mongo().db.complaints.find({"user_id": user_id}).sort("created_at", -1))

    @staticmethod
    def get_by_id(complaint_id):
        return get_mongo().db.complaints.find_one({"_id": ObjectId(complaint_id)})

    @staticmethod
    def update_status(complaint_id, status, remarks=""):
        get_mongo().db.complaints.update_one(
            {"_id": ObjectId(complaint_id)},
            {"$set": {"status": status, "admin_remarks": remarks, "updated_at": datetime.utcnow()}}
        )

    @staticmethod
    def update(complaint_id, data):
        data["updated_at"] = datetime.utcnow()
        get_mongo().db.complaints.update_one({"_id": ObjectId(complaint_id)}, {"$set": data})

    @staticmethod
    def delete(complaint_id):
        get_mongo().db.complaints.delete_one({"_id": ObjectId(complaint_id)})

    @staticmethod
    def count():
        return get_mongo().db.complaints.count_documents({})

    @staticmethod
    def count_by_status(status):
        return get_mongo().db.complaints.count_documents({"status": status})
