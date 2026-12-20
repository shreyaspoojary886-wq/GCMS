"""
Run this script ONCE to seed initial data:
    python seed.py
"""
from app import app, mongo
from models.user import User
from models.waste import Bin

def seed():
    with app.app_context():
        # Seed Admin
        User.seed_admin()

        # Seed Demo Driver
        if not mongo.db.users.find_one({"email": "driver1@gcms.com"}):
            User.create("Ravi Kumar", "driver1@gcms.com", "driver123", "driver", "9876543210")
            print("Driver seeded: driver1@gcms.com / driver123")

        # Seed Demo Bins
        if mongo.db.bins.count_documents({}) == 0:
            bins_data = [
                ("BIN-001", "Main Street", "12 Main St, City Center", 100, 12.9716, 77.5946),
                ("BIN-002", "Park Avenue", "Park Ave, Near Bus Stop", 80, 12.9720, 77.5960),
                ("BIN-003", "Market Road", "Market Rd, Near Post Office", 150, 12.9700, 77.5930),
                ("BIN-004", "School Lane", "School Lane, Ward 5", 60, 12.9730, 77.5970),
                ("BIN-005", "Hospital Junction", "Hospital Rd, Near Gate 2", 120, 12.9690, 77.5920),
            ]
            for b in bins_data:
                Bin.create(*b)
            print(f"Seeded {len(bins_data)} bins")

        print("\n✅ Seed complete!")
        print("  Admin:  admin@gcms.com / admin123")
        print("  Driver: driver1@gcms.com / driver123")
        print("  Public: Register at /register")

if __name__ == "__main__":
    seed()
