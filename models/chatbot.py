"""
Chatbot helper for assisting users with GCMS application
"""

class Chatbot:
    """Simple rule-based chatbot for GCMS support"""
    
    # Knowledge base for driver users
    DRIVER_KB = {
        "dashboard": "Your dashboard shows your routes and collection statistics. It displays total routes assigned, completed routes, pending routes, and total collections made.",
        "routes": "Routes are daily collection schedules assigned by admin. Click 'My Routes' to see all assigned routes. Each route contains multiple bins to collect from.",
        "collect": "To record a collection: 1) Click on a route 2) Click 'Collect' for each bin 3) Take arrival photo 4) Record quantity 5) Take completion photo 6) Submit status (Collected/Partially/Not Collected).",
        "photo": "Photos are captured to verify collections. You'll take an arrival photo (showing the bin before collection) and a completion photo (after collection). GPS coordinates are automatically recorded.",
        "gps": "GPS automatically records your location when you capture photos. This helps track collection accuracy and coverage.",
        "collections": "Your collection history shows all past collections with dates, photos, quantities, and status. Click 'My Collections' to view details.",
        "forgot password": "Contact the admin at admin@gcms.com. Provide your registered email and they will help you reset your password.",
        "can't login": "Verify your email and password are correct. Make sure CAPS LOCK is off. If you still can't login, contact admin.",
        "technical issue": "If you experience technical issues, try refreshing the page or clearing your browser cache. Contact admin if the issue persists.",
        "help": "I can help with: dashboard, routes, collect, photo, GPS, collections, forgot password, can't login, technical issue. What would you like to know?",
        "hello": "Hello! I'm the GCMS Assistant. I can help you with questions about routes, collections, photos, and more. What do you need help with?",
        "hi": "Hi there! 👋 How can I assist you today? Ask me about routes, collections, or any feature.",
        "bye": "Goodbye! Thank you for using GCMS. Have a great day! 👋",
        "thanks": "You're welcome! Feel free to ask if you need more help.",
    }
    
    # Knowledge base for public users
    PUBLIC_KB = {
        "dashboard": "Your dashboard shows your complaint statistics and recent complaints. It displays total complaints, pending, in progress, and resolved.",
        "complaint": "To file a complaint: 1) Click 'New Complaint' 2) Select the bin location 3) Choose complaint type (overflowing bin, missed pickup, etc.) 4) Describe the issue 5) Attach a photo 6) Submit.",
        "complaint type": "Complaint types include: Overflowing Bin (bin is full), Missed Pickup (collection wasn't done), Dirty Area (mess around bin), Wrong Time (collection at odd hours), and Other.",
        "photo": "Attaching a photo helps verify your complaint. Take a clear photo showing the issue - overflowing bin, spilled waste, etc.",
        "track complaint": "Visit 'My Complaints' to track your complaints. You can see status (Pending, In Progress, Resolved) and admin remarks.",
        "resolved": "When a complaint is marked 'Resolved', the admin has addressed the issue and added remarks. Check the remarks for details.",
        "pending": "Pending complaints are waiting for admin review. This usually takes 24-48 hours.",
        "in progress": "In Progress means admin is working on resolving your complaint. Collection team has been notified.",
        "report issue": "To report an issue, file a complaint with detailed description and photo. Select the appropriate complaint type.",
        "forgot password": "Contact the admin at admin@gcms.com. Provide your registered email and they will help you reset your password.",
        "can't login": "Verify your email and password are correct. Make sure CAPS LOCK is off. If you still can't login, contact admin.",
        "register": "Click 'Register' on the login page, fill in your details (name, email, phone, password), and submit. You'll be able to login immediately.",
        "technical issue": "If you experience technical issues, try refreshing the page or clearing your browser cache. Contact admin if the issue persists.",
        "help": "I can help with: dashboard, complaint, complaint type, photo, track complaint, resolved, pending, in progress, register, forgot password. What would you like to know?",
        "hello": "Hello! I'm the GCMS Assistant. I can help you file complaints and track their status. What do you need?",
        "hi": "Hi there! 👋 How can I assist you today? Ask me about complaints or other features.",
        "bye": "Goodbye! Thank you for using GCMS. Stay clean, stay green! 👋",
        "thanks": "You're welcome! Feel free to ask if you need more help.",
    }
    
    @staticmethod
    def get_response(message, role="driver"):
        """
        Get chatbot response based on user message
        
        Args:
            message: User's message
            role: User role (driver or public)
        
        Returns:
            Chatbot response string
        """
        # Select knowledge base based on role
        kb = Chatbot.DRIVER_KB if role == "driver" else Chatbot.PUBLIC_KB
        
        # Convert message to lowercase for matching
        msg_lower = message.lower().strip()
        
        # Check for exact matches first
        if msg_lower in kb:
            return kb[msg_lower]
        
        # Check for keyword matches
        for key in kb.keys():
            if key in msg_lower or msg_lower in key:
                return kb[key]
        
        # Default response if no match found
        if role == "driver":
            return "I'm not sure about that. Try asking about: dashboard, routes, collect, photo, GPS, collections, or login issues. Or type 'help' for all topics I can assist with."
        else:
            return "I'm not sure about that. Try asking about: dashboard, complaints, tracking, reporting, registration, or login issues. Or type 'help' for all topics I can assist with."
    
    @staticmethod
    def get_greeting():
        """Get initial greeting message"""
        return "👋 Hello! I'm the GCMS Assistant. How can I help you today?"
