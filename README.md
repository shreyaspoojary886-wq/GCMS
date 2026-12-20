# GCMS
# 🗑️ Garbage Collection Management System (GCMS) v5.1

A full-stack web application for managing municipal waste collection with role-based dashboards for Admins, Drivers, and Citizens.

---

## 🛠 Tech Stack

| Layer     | Technology         |
|-----------|--------------------|
| Frontend  | HTML5, CSS3, JavaScript (Vanilla) |
| Backend   | Python 3.x + Flask 3.0.0 |
| Database  | MongoDB with PyMongo |
| Auth      | Flask-Login + Bcrypt |
| Charts    | Chart.js (lazy-loaded) |

---

## ✨ Key Features

### 🔐 Authentication & Authorization
- Role-based access control (Admin, Driver, Citizen)
- Secure password hashing with Bcrypt
- Session management with Flask-Login

### 📊 Admin Dashboard
- Real-time statistics and analytics
- Interactive charts with lazy loading
- User, bin, route, and collection management
- Complaint resolution system
- Driver assignment and monitoring

### 🚛 Driver Features
- Route assignment and tracking
- Geo-tagged photo capture for collections
- Real-time collection status updates
- Collection history and reporting

### 👥 Citizen Portal
- Complaint submission with location tracking
- Collection status monitoring
- Service request tracking

### ⚡ Performance Optimizations
- Database indexing for fast queries
- Lazy loading for charts and images
- Pagination for large datasets
- Caching for dashboard statistics
- Optimized batch queries

---

## 📁 Project Structure

```
gcms_complete_project/
├── app.py                  # Flask app factory + config
├── seed.py                 # Database seeder (run once)
├── requirements.txt        # Python dependencies
├── .env                    # Environment variables (create this)
├── models/
│   ├── __init__.py
│   ├── user.py             # User model (Admin/Driver/Public)
│   ├── waste.py            # Bin, Route, Collection, Complaint models
│   └── chatbot.py          # AI chatbot integration
├── routes/
│   ├── __init__.py
│   ├── auth.py             # Login, Register, Logout
│   ├── admin.py            # Admin routes with optimizations
│   ├── driver.py           # Driver routes
│   └── public.py           # Citizen routes
├── templates/
│   ├── base.html           # Shared layout with sidebar
│   ├── login.html          # Clean login (no demo credentials)
│   ├── register.html       # Registration with phone validation
│   ├── chatbot.html        # AI assistant interface
│   ├── admin/
│   │   ├── dashboard.html  # Optimized dashboard with lazy charts
│   │   ├── bins.html, bin_form.html
│   │   ├── drivers.html, driver_form.html
│   │   ├── routes.html, assign_route.html
│   │   ├── collections.html # Paginated with photo modal
│   │   ├── complaints.html
│   │   ├── edit_*.html     # Edit forms with validation
│   │   └── users.html
│   ├── driver/
│   │   ├── dashboard.html
│   │   ├── routes.html
│   │   ├── collect.html    # Geo-tagged photo capture
│   │   └── collections.html
│   └── public/
│       ├── dashboard.html
│       ├── complaint_form.html
│       └── complaints.html
└── static/
    ├── css/                # Stylesheets
    ├── js/                 # JavaScript files
    └── img/                # Images and icons
```

---

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- MongoDB (local or Atlas)
- Git

### Installation

1. **Clone/Download the project**
   ```bash
   # The project is already downloaded to: C:\Users\shrey\Downloads\gcms_complete_project
   cd "C:\Users\shrey\Downloads\gcms_complete_project"
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   venv\Scripts\activate  # Windows
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Environment Setup**
   Create a `.env` file in the root directory:
   ```env
   SECRET_KEY=your-secret-key-here
   MONGO_URI=mongodb://localhost:27017/gcms
   # Or for MongoDB Atlas:
   # MONGO_URI=mongodb+srv://username:password@cluster.mongodb.net/gcms
   ```

5. **Database Setup**
   ```bash
   # Start MongoDB service (if local)
   # Run the seeder to create initial data
   python seed.py
   ```

6. **Run the Application**
   ```bash
   python app.py
   ```

7. **Access the Application**
   - Open browser: `http://localhost:5000`
   - Default admin: Check seed.py for credentials

---

## 🔧 Configuration

### Database Indexes
The application automatically creates optimized indexes on startup for:
- Collections (timestamp, driver_id, status)
- Complaints (created_at, status)
- Users (email, role)
- Bins (bin_id)
- Routes (date)

### Performance Settings
- Dashboard stats cached for 5 minutes
- Collections paginated (50 items per page)
- Charts load lazily when visible
- Batch queries for related data

---

## 📱 User Roles & Features

### Admin
- Complete system oversight
- User and driver management
- Bin and route configuration
- Collection monitoring and analytics
- Complaint resolution
- System statistics and reporting

### Driver
- Assigned route management
- Collection status updates
- Geo-tagged photo capture
- Collection history tracking
- Real-time location reporting

### Citizen
- Service complaint submission
- Collection schedule viewing
- Complaint status tracking
- Public dashboard access

---

## 🔒 Security Features

- **Phone Validation**: 10-digit number requirement on all forms
- **Password Security**: Bcrypt hashing
- **Session Management**: Secure Flask-Login sessions
- **Input Validation**: Client and server-side validation
- **Role-based Access**: Protected routes and views

---

## 📊 Dashboard Analytics

The admin dashboard includes:
- Real-time statistics cards
- Interactive charts (Collections, Complaints, Bins)
- Driver performance metrics
- Collection status distribution
- Recent activity feeds
- Environmental impact tracking

---

## 🐛 Troubleshooting

### Common Issues

1. **MongoDB Connection Error**
   - Ensure MongoDB is running (local) or connection string is correct (Atlas)
   - Check `.env` file configuration

2. **Import Errors**
   - Activate virtual environment: `venv\Scripts\activate`
   - Install dependencies: `pip install -r requirements.txt`

3. **Permission Errors**
   - Run command prompt as Administrator
   - Check file permissions in project directory

4. **Port Already in Use**
   - Kill process on port 5000 or change port in app.py

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

---

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

---

## 📞 Support

For support or questions:
- Check the troubleshooting section
- Review the code comments
- Test with the provided seed data

---

**Last Updated**: May 10, 2026
**Version**: 5.1 (Optimized & Enhanced)
        ├── dashboard.html
        ├── complaint_form.html
        └── complaints.html
```

---

## ⚙️ Setup Instructions

### 1. Prerequisites
- Python 3.8+
- MongoDB running locally (default: `mongodb://localhost:27017`)
- pip

### 2. Install Dependencies

```bash
cd gcms
pip install -r requirements.txt
```

### 3. Configure Environment

Edit `.env` if needed:
```
SECRET_KEY=your-secret-key-here
MONGO_URI=mongodb://localhost:27017/gcms_db
```

### 4. Seed the Database

```bash
python seed.py
```

This creates:
- Admin account: `admin@gcms.com` / `admin123`
- Driver account: `driver1@gcms.com` / `driver123`
- 5 sample garbage bins

### 5. Run the Application

```bash
python app.py
```

Open your browser: **http://localhost:5000**

---

## 👥 User Roles & Features

### 🔑 Admin (`admin@gcms.com`)
- Dashboard with real-time stats
- Create / Edit / Delete garbage bins
- Add and manage drivers
- Assign optimized routes to drivers
- View all collection records with geo-tagged photos
- Manage public complaints (update status + remarks)

### 🚛 Driver (`driver1@gcms.com`)
- View daily assigned routes
- Record collections with:
  - **Camera capture** (arrival + completion photos)
  - **GPS geolocation** tagging
  - Quantity and status reporting
- View personal collection history

### 👤 Public (Register at `/register`)
- File complaints (overflowing bin, missed pickup, etc.)
- Attach photo evidence
- Track complaint status in real-time
- View admin responses

---

## 🔒 Security Features

- Password hashing with Bcrypt
- Session-based auth with Flask-Login
- Role-based route protection (decorators)
- CSRF-safe form handling

---

## 📸 Key Features

- **Geo-tagged Photos**: Drivers capture arrival/completion photos using device camera (WebRTC) with GPS coordinates
- **Real-time Status Tracking**: Collection statuses: Collected / Partially / Not Collected
- **Complaint Lifecycle**: Pending → In Progress → Resolved with admin remarks
- **Responsive Design**: Works on mobile and desktop

---

## 🌐 Routes Reference

| URL | Description |
|-----|-------------|
| `/login` | Login page |
| `/register` | Public registration |
| `/admin/dashboard` | Admin overview |
| `/admin/bins` | Bin management |
| `/admin/drivers` | Driver management |
| `/admin/routes` | Route management |
| `/admin/collections` | Collection records |
| `/admin/complaints` | Complaint management |
| `/driver/dashboard` | Driver overview |
| `/driver/routes` | Driver's routes |
| `/driver/routes/<id>/collect` | Record collection |
| `/public/dashboard` | Citizen overview |
| `/public/complaint/new` | File complaint |
| `/public/complaints` | View complaints |
