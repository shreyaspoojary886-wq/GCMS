from flask import Flask
from flask_pymongo import PyMongo
from flask_bcrypt import Bcrypt
from flask_login import LoginManager
from dotenv import load_dotenv
import os

load_dotenv()

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "gcms-secret-key-2024")
app.config["MONGO_URI"] = os.getenv("MONGO_URI", "mongodb://localhost:27017/gcms_db")
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024

mongo = PyMongo(app)
bcrypt = Bcrypt(app)
login_manager = LoginManager(app)
login_manager.login_view = "auth.login"
login_manager.login_message_category = "info"

@login_manager.user_loader
def load_user(user_id):
    from models.user import User
    return User.get_by_id(user_id)

# Ensure a default admin user exists in the database before blueprints are registered
from models.user import User
with app.app_context():
    User.seed_admin()

# Blueprints imported AFTER app/mongo/bcrypt are fully initialized
from routes.auth import auth
from routes.admin import admin
from routes.driver import driver
from routes.public import public

app.register_blueprint(auth)
app.register_blueprint(admin, url_prefix="/admin")
app.register_blueprint(driver, url_prefix="/driver")
app.register_blueprint(public, url_prefix="/public")

if __name__ == "__main__":
    app.run(debug=True, port=5000)
