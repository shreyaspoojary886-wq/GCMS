import os
from flask_login import UserMixin
from bson import ObjectId

def get_mongo():
    from app import mongo
    return mongo

def get_bcrypt():
    from app import bcrypt
    return bcrypt


class User(UserMixin):
    def __init__(self, user_data):
        self.id = str(user_data["_id"])
        self.name = user_data.get("name", "")
        self.email = user_data.get("email", "")
        self.role = user_data.get("role", "public")  # admin / driver / public
        self.phone = user_data.get("phone", "")
        self.is_active_user = user_data.get("is_active", True)

    def get_id(self):
        return self.id

    @staticmethod
    def get_by_id(user_id):
        user_data = get_mongo().db.users.find_one({"_id": ObjectId(user_id)})
        return User(user_data) if user_data else None

    @staticmethod
    def get_by_email(email):
        user_data = get_mongo().db.users.find_one({"email": email})
        return User(user_data) if user_data else None

    @staticmethod
    def create(name, email, password, role="public", phone=""):
        hashed_pw = get_bcrypt().generate_password_hash(password).decode("utf-8")
        user_id = get_mongo().db.users.insert_one({
            "name": name,
            "email": email,
            "password": hashed_pw,
            "role": role,
            "phone": phone,
            "is_active": True
        }).inserted_id
        return str(user_id)

    @staticmethod
    def check_password(email, password):
        user_data = get_mongo().db.users.find_one({"email": email})
        if user_data and get_bcrypt().check_password_hash(user_data["password"], password):
            return User(user_data)
        return None

    @staticmethod
    def get_all_drivers():
        drivers = get_mongo().db.users.find({"role": "driver"})
        return list(drivers)

    @staticmethod
    def delete(user_id):
        get_mongo().db.users.delete_one({"_id": ObjectId(user_id)})

    @staticmethod
    def update(user_id, data):
        get_mongo().db.users.update_one({"_id": ObjectId(user_id)}, {"$set": data})

    @staticmethod
    def seed_admin():
        admin_email = os.getenv("ADMIN_EMAIL", "admin@gcms.com")
        admin_password = os.getenv("ADMIN_PASSWORD", "admin123")
        admin_name = os.getenv("ADMIN_NAME", "Administrator")
        existing = get_mongo().db.users.find_one({"email": admin_email})
        if not existing:
            User.create(admin_name, admin_email, admin_password, "admin")
            print(f"Admin seeded: {admin_email} / {admin_password}")

    @staticmethod
    def get_all_users():
        return list(get_mongo().db.users.find().sort([("role", 1), ("name", 1)]))

    @staticmethod
    def get_all_public():
        return list(get_mongo().db.users.find({"role": "public"}).sort("name", 1))

    @staticmethod
    def count_by_role(role):
        return get_mongo().db.users.count_documents({"role": role})
