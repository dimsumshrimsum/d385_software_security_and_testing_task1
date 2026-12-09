"""
WGU Construction Equipment Rental - Flask Application (Student Starter)

Scenario:
You have been provided with this partially operational web application.
While it "works" (the site loads and processes requests), it is fragile and insecure.
Previous logs (`network_security_log.txt`) indicate several issues:
1. Application crashes (Runtime Errors).
2. Security vulnerabilities (Unrestricted inputs, suspicious IPs).
3. Lack of real-time logging (Blind spots).

Your Task:
1. Analyze the `network_security_log.txt` to understand the past issues.
2. Review the `static_analysis_report.txt` to see vulnerabilities detected by
   static analysis tools (Flake8 and Bandit) - supports Rubric Aspect A9.
3. Modify this file (`app_student.py`) to:
   - Configure Python's logging module to write to 'Troubleshooting_studentID.log'.
   - Add defensive coding (Assertions, Try/Except blocks) to prevent crashes.
   - Add proper validation (e.g., check for negative days, invalid users).
   - Log all significant events (INFO) and errors (WARNING/ERROR).

Static Analysis Tools Used:
- Flake8: Code quality and PEP 8 style checking (run: python -m flake8 app_student.py)
- Bandit: Security vulnerability detection (run: python -m bandit app_student.py)
"""
from flask import Flask, render_template, request, jsonify, flash, redirect, url_for
# TODO: Import the logging module
import logging


logging.basicConfig(
    level=logging.INFO,
    filename='Troubleshooting_011875997.log',
    format='%(asctime)s - %(levelname)s <-> %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'

)
logger = logging.getLogger(__name__)


app = Flask(__name__)
app.secret_key = 'supersecretkeyforflasksessions'

# ------------------------------------------------------------
# TODO: Configure Logging Here
# Requirements:
# - Filename: 'Troubleshooting_studentID.log'
# - Level: INFO (capture INFO, WARNING, ERROR)
# - Format: '%(asctime)s - %(levelname)s - %(message)s'
# ------------------------------------------------------------


# Equipment Pricing Data
EQUIPMENT_PRICES = {
    "Bulldozer": 500,
    "Excavator": 450,
    "Crane": 800
}

# ------------------------------------------------------------
# Helper Functions
# ------------------------------------------------------------


def validate_username(username):
    """
    Validates that the username is allowed.
    Currently insecure: it returns True for almost anything!
    """
    # TODO: Add assertions here to check if username is a string and not empty.
    assert isinstance(username, str), "Username must be a string"
    assert username != "", "Username cannot be empty"

    allowed_users = {"admin", "alice", "bob", "charlie"}
    if username in allowed_users:
        return True
    return False
    

# ------------------------------------------------------------
# Routes
# ------------------------------------------------------------

@app.route('/')
def home():
    # TODO: Log "Home page accessed" at INFO level
    logger.info("Home page accessed")
    return render_template('index.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get("username")
        password = request.form.get("password")
        
        # Simulated IP address (In a real app, this would be request.remote_addr)
        ip_address = request.remote_addr 
        
        # TODO: Log the login attempt details (username and IP)
        logger.info(f"Login attempt for user: {username} from IP: {ip_address}")

        # TODO: Add defensive check (Assertion) to validate ip_address format (e.g., not None, valid string format)
        assert ip_address is not None, "IP address cannot be None"
        assert isinstance(ip_address, str), "IP address must be a string"

        # TODO: Check for Suspicious IP (e.g., external IPs not starting with "192.168." or "10.") and log a WARNING
        if not ip_address.startswith("192.168.") and not ip_address.startswith("10."):
            logger.warning(f"Suspicious login attempt for user: {username} from IP: {ip_address}")
        
        # Authentication Logic
        if validate_username(username) and password == "secret123":
            # TODO: Log successful login
            logger.info(f"User {username} logged in successfully from IP: {ip_address}")
            flash(f"Welcome back, {username}!", "success")
            return redirect(url_for('home'))
        else:
            # TODO: Log failed login (WARNING)
            logger.warning(f"Login failed for user: {username}")

            flash("Invalid credentials.", "danger")
            return redirect(url_for('login'))

    return render_template('login.html')

@app.route('/rent', methods=['GET', 'POST'])
def rent_equipment():
    rental_result = None

    if request.method == 'POST':
        equipment_type = request.form.get("equipment_type")
        days_str = request.form.get("days")

        # TODO: Log the rental request details
        logger.info(f"Rental request for \n equipment: {equipment_type} \n days: {days_str}")
        # --- VULNERABLE SECTION START ---
        # TODO: Wrap this section in a try/except block to catch crashes (ValueError, etc.)
        try:
            # Potential Crash: What if equipment_type is not in the dictionary?
            if equipment_type not in EQUIPMENT_PRICES:
                raise KeyError(f"Invalid equipment type: {equipment_type}")
            
            daily_rate = EQUIPMENT_PRICES[equipment_type]
        
        
            # Potential Crash: What if days_str is "abc"? (ValueError)
            days = int(days_str)
            if days <= 0:
                raise ValueError("Number of rental days must be a positive integer")
        
        # Logic Defect: What if days is -5? It currently calculates a negative cost!
        # TODO: Add an assertion or check to ensure days > 0
            assert days > 0, "Number of rental days must be a positive integer"

            total_cost = daily_rate * days
        
        # TODO: Log the successful calculation (INFO)
            logger.info(f"Calculated cost for rental: equipment={equipment_type}, days={days}, total_cost={total_cost}")

            rental_result = {
                "equipment": equipment_type,
                "days": days,
                "total_cost": total_cost
            }
            flash("Rental calculated successfully!", "success")
        except (ValueError, KeyError, AssertionError) as e:
            logger.error(f"Error processing rental request: {e}")
            flash(f"Please enter valid rental details.", "danger")
        
        # --- VULNERABLE SECTION END ---
        
        # TODO: In your except blocks, log the errors (ERROR) and flash a user-friendly message

    return render_template('rent.html', rental_result=rental_result)


if __name__ == '__main__':
    logger.info("Starting application...")
    app.run(debug=False, port=5000)