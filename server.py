from google import genai
from dotenv import load_dotenv

from database import (
    initialize_database,
    register_user,
    login_user,
    save_prediction,
    get_prediction_history,
    get_all_predictions,
    change_user_password,
    get_user_profile,
    get_users_overview,
    save_user_preferences,
    get_user_preferences
)

from flask import (
    Flask,
    render_template,
    request,
    jsonify,
    redirect,
    url_for,
    session
)

from functools import wraps
import os
import json
import re

# =====================================================
# APPLICATION CONFIGURATION
# =====================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

load_dotenv(
    os.path.join(BASE_DIR, ".env"),
    override=True
)

app = Flask(__name__)

app.secret_key = os.getenv(
    "SECRET_KEY",
    "careerai-development-secret"
)

app.config["JSON_SORT_KEYS"] = False

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

client = genai.Client(api_key=GEMINI_API_KEY) if GEMINI_API_KEY else None

print("Gemini API Key Loaded:", bool(GEMINI_API_KEY))
print("Gemini Client Ready:", client is not None)


# Initialize SQLite database
initialize_database()


# =====================================================
# SUPPORTED STREAMS
# =====================================================

SUPPORTED_STREAMS = {
    "engineering",
    "mba",
    "ba",
    "bba",
    "bca",
    "bcom",
    "bsc",
    "mca"
}


# =====================================================
# LOGIN REQUIRED DECORATOR
# =====================================================

def login_required(function):

    @wraps(function)
    def wrapper(*args, **kwargs):

        if "user_id" not in session:

            if request.path.startswith("/api/") or request.path in (
                "/history",
                "/profile",
                "/predict",
                "/chat",
                "/prefs",
                "/metrics"
            ):
                return jsonify({
                    "error": "Please login first."
                }), 401

            return redirect(url_for("login_page"))

        return function(*args, **kwargs)

    return wrapper

# ADMIN EMAIL
ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "").strip().lower()


# ADMIN ACCESS PROTECTION
def admin_required(function):

    @wraps(function)
    def wrapper(*args, **kwargs):

        if "user_id" not in session:
            if request.path.startswith("/api/"):
                return jsonify({"error": "Please login first."}), 401

            return redirect(url_for("login_page"))

        user = get_user_profile(session["user_id"])

        if (
            not user
            or not ADMIN_EMAIL
            or user.get("email", "").strip().lower() != ADMIN_EMAIL
        ):
            if request.path.startswith("/api/"):
                return jsonify({"error": "Admin access required."}), 403

            return "Access Denied", 403

        return function(*args, **kwargs)

    return wrapper

# =====================================================
# HOME PAGE
# =====================================================

@app.route("/")
@login_required
def home():

    return render_template("index.html")


# =====================================================
# SIGNUP
# =====================================================

@app.route("/signup", methods=["GET", "POST"])
def signup_page():

    if request.method == "GET":

        if "user_id" in session:
            return redirect(url_for("home"))

        return render_template("signup.html")

    data = request.get_json(silent=True) or {}

    name = str(data.get("name", "")).strip()
    email = str(data.get("email", "")).strip().lower()
    password = data.get("password", "")

    if not name or not email or not password:
        return jsonify({
            "error": "All fields are required."
        }), 400

    if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
        return jsonify({
            "error": "Please enter a valid email address."
        }), 400

    if len(password) < 8:
        return jsonify({
            "error": "Password must contain at least 8 characters."
        }), 400

    try:

        success, message = register_user(
            name,
            email,
            password
        )

        if success:
            return jsonify({
                "message": message
            }), 201

        return jsonify({
            "error": message
        }), 409

    except Exception as error:

        app.logger.exception("Signup error")

        return jsonify({
            "error": "Unable to create account."
        }), 500


# =====================================================
# LOGIN
# =====================================================

@app.route("/login", methods=["GET", "POST"])
def login_page():

    if request.method == "GET":

        if "user_id" in session:
            return redirect(url_for("home"))

        return render_template("login.html")

    data = request.get_json(silent=True) or {}

    email = str(data.get("email", "")).strip().lower()
    password = data.get("password", "")

    if not email or not password:
        return jsonify({
            "error": "Email and password are required."
        }), 400

    try:

        user = login_user(email, password)
        if user:

            session.clear()

            session["user_id"] = user["id"]
            session["user_name"] = user["name"]

            redirect_url = (
                url_for("admin_page")
                if user["email"].strip().lower() == ADMIN_EMAIL
                else url_for("home")
            )

            return jsonify({
                "message": "Login successful.",
                "redirect": redirect_url,
                "user": {
                    "id": user["id"],
                    "name": user["name"],
                    "email": user["email"]
                }
            })

        return jsonify({
            "error": "Invalid email or password."
        }), 401

    except Exception:

        app.logger.exception("Login error")

        return jsonify({
            "error": "Unable to login."
        }), 500


# =====================================================
# LOGOUT
# =====================================================

@app.route("/logout", methods=["GET", "POST"])
def logout():

    session.clear()

    return redirect(url_for("login_page"))


# =====================================================
# USER PROFILE
# =====================================================

@app.route("/api/profile")
@login_required
def profile():

    try:

        user = get_user_profile(session["user_id"])

        if not user:

            session.clear()

            return jsonify({
                "error": "User not found."
            }), 404

        return jsonify({
            "id": user["id"],
            "name": user["name"],
            "email": user["email"],
            "created_at": user["created_at"]
        })

    except Exception:

        app.logger.exception("Profile error")

        return jsonify({
            "error": "Unable to load profile."
        }), 500


@app.route("/profile")
@login_required
def profile_page():
    return render_template("profile.html")
# =====================================================
# PREDICTION HISTORY
# =====================================================
@app.route("/api/history")
@app.route("/history")
@login_required
def history():
    try:
        records = get_prediction_history(session["user_id"])

        return jsonify({
            "history": records,
            "predictions": records
        })

    except Exception:
        app.logger.exception("History error")

        return jsonify({
            "error": "Unable to load history."
        }), 500
# CHANGE PASSWORD API
@app.route("/api/change-password", methods=["POST"])
@login_required
def change_password():

    data = request.get_json(silent=True) or {}

    current_password = data.get("current_password", "")
    new_password = data.get("new_password", "")
    confirm_password = data.get("confirm_password", "")

    if not current_password or not new_password or not confirm_password:
        return jsonify({"error": "All fields are required."}), 400

    if len(new_password) < 8:
        return jsonify({"error": "New password must be at least 8 characters."}), 400

    if new_password != confirm_password:
        return jsonify({"error": "New passwords do not match."}), 400

    if current_password == new_password:
        return jsonify({"error": "New password must be different."}), 400

    success, message = change_user_password(
        session["user_id"],
        current_password,
        new_password
    )

    if not success:
        return jsonify({"error": message}), 400

    return jsonify({"message": message}), 200

# ADMIN DASHBOARD - ALL USERS' PREDICTIONS
@app.route("/api/admin/dashboard")
@admin_required
def admin_dashboard_data():

    users = get_users_overview()
    predictions = get_all_predictions()

    return jsonify({
        "total_users": len(users),
        "total_predictions": len(predictions),
        "users": users,
        "predictions": predictions
    })

# ADMIN DASHBOARD PAGE
@app.route("/admin")
@admin_required
def admin_page():
    return render_template("admin.html")

# =====================================================
# PLACEMENT PREDICTION
# =====================================================

@app.route("/api/predict", methods=["POST"])
@app.route("/predict", methods=["POST"])
@login_required
def predict():

    data = request.get_json(silent=True) or {}

    if not data:
        return jsonify({
            "error": "Please provide prediction details."
        }), 400

    try:

        # Import updated ML prediction function
        from ml.predict import predict_placement

        # Get stream
        stream = data.get("stream")

        if not isinstance(stream, str) or not stream.strip():

            return jsonify({
                "error": "Please select a valid stream."
            }), 400

        stream = stream.lower().strip()

        if stream not in SUPPORTED_STREAMS:

            return jsonify({
                "error": "Unsupported stream."
            }), 400

        # Accept both supported input formats:
        #
        # Format 1:
        # {
        #     "stream": "engineering",
        #     "student_data": {...}
        # }
        #
        # Format 2:
        # {
        #     "stream": "engineering",
        #     "CGPA": 8.5,
        #     ...
        # }

        student_data = data.get("student_data")

        if student_data is None:

            student_data = {
                key: value
                for key, value in data.items()
                if key not in ("stream", "student_data")
            }

        if not isinstance(student_data, dict):

            return jsonify({
                "error": "Student details must be provided correctly."
            }), 400

        if not student_data:

            return jsonify({
                "error": "Student details are required."
            }), 400

        # Run ML prediction
        result = predict_placement(
            stream,
            student_data
        )

        # Store complete prediction information
        input_data = {
            "stream": stream,
            "student_data": student_data
        }

        save_prediction(
            session["user_id"],
            json.dumps(input_data),
            json.dumps(result)
        )

        # Return frontend-compatible response
        return jsonify({

            "success": True,

            "stream": result["stream"],

            "prediction": result["prediction"],

            "confidence": result["confidence"],

            "result": result

        })

    except ValueError as error:

        return jsonify({
            "error": str(error)
        }), 400

    except FileNotFoundError:

        app.logger.exception("Prediction model missing")

        return jsonify({
            "error": "Prediction model not found for this stream."
        }), 500

    except Exception:

        app.logger.exception("Prediction error")

        return jsonify({
            "error": "Unable to generate prediction. Please try again."
        }), 500

# =====================================================
# SAVE DASHBOARD PREDICTION TO USER HISTORY
# =====================================================

@app.route("/api/save-demo-prediction", methods=["POST"])
@login_required
def save_demo_prediction():

    data = request.get_json(silent=True) or {}

    input_data = data.get("input_data")
    prediction = data.get("prediction")

    if not isinstance(input_data, dict) or not isinstance(prediction, dict):
        return jsonify({
            "error": "Invalid prediction data."
        }), 400

    try:
        save_prediction(
            session["user_id"],
            json.dumps(input_data),
            json.dumps(prediction)
        )

        return jsonify({
            "success": True,
            "message": "Prediction saved successfully."
        }), 201

    except Exception:
        app.logger.exception("Prediction saving error")

        return jsonify({
            "error": "Unable to save prediction."
        }), 500
# =====================================================
# AI CHAT
# =====================================================

@app.route("/api/chat", methods=["POST"])
@app.route("/chat", methods=["POST"])
@login_required
def chat():

    data = request.get_json(silent=True) or {}

    question = str(
        data.get("message") or data.get("question") or ""
    ).strip()

    if not question:
        return jsonify({
            "error": "Please enter a question."
        }), 400

    if len(question) > 4000:
        return jsonify({
            "error": "Please keep your question under 4000 characters."
        }), 400

    if not client:
        return jsonify({
            "error": "Gemini API key is not configured. Please check your .env file."
        }), 500

    try: 
        prompt = f"""
You are CareerAI, a professional AI career guidance assistant.

Your responsibilities:
1. Help students with career planning, job roles and skills.
2. Help users prepare professional resumes.
3. Help users with interview preparation.
4. Suggest internships, courses and career paths.
5. Use simple, friendly and professional English.

RESUME CREATION RULES:
- If a user asks you to create, make or build a resume, do not give generic resume tips.
- Ask the user for the information needed to create their resume.
- Collect name, email, phone, education, skills, projects,
  internships, certifications and target job role.
- If some information is missing, ask for it politely.
- Never invent personal details, qualifications or experience.
- Once sufficient details are provided, generate a complete,
  professionally formatted resume.
- Make the resume suitable for a student or fresher when applicable.

Keep responses relevant to the user's actual question.

Student's question:
{question}
"""

        response = client.models.generate_content(
            model="gemini-3.5-flash",
            contents=prompt
        )

        message = (response.text or "").strip()

        if not message:
            return jsonify({
                "error": "AI could not generate a response. Please try again."
            }), 502

        return jsonify({
            "response": message,
            "reply": message
        })

    except Exception:
        app.logger.exception("Gemini AI chat error")

        return jsonify({
            "error": "Unable to connect to AI right now. Please try again."
        }), 500


# =====================================================
# PREFERENCES
# =====================================================
@app.route("/prefs", methods=["POST"])
@login_required
def preferences():

    data = request.get_json(silent=True) or {}

    name = str(data.get("name", "")).strip()
    email = str(data.get("email", "")).strip().lower()
    states = data.get("states", [])

    allowed_states = {
        "Punjab", "Chandigarh", "Haryana",
        "Himachal Pradesh", "Delhi", "Uttar Pradesh",
        "Uttarakhand", "Rajasthan", "Gujarat",
        "Maharashtra", "Madhya Pradesh", "Bihar",
        "Jharkhand", "West Bengal", "Odisha",
        "Karnataka", "Tamil Nadu", "Telangana",
        "Andhra Pradesh", "Kerala"
    }

    if not isinstance(states, list):
        return jsonify({"error": "Invalid places."}), 400

    states = list(dict.fromkeys(
        s for s in states
        if isinstance(s, str) and s in allowed_states
    ))

    if not states:
        return jsonify({"error": "Select at least one valid place."}), 400

    try:
        user = get_user_profile(session["user_id"])

        if not user:
            return jsonify({"error": "User not found."}), 404

        save_user_preferences(
            session["user_id"],
            name or user["name"],
            email or user["email"],
            states
        )

        return jsonify({
            "name": name or user["name"],
            "email": email or user["email"],
            "states": states
        })

    except Exception:
        app.logger.exception("Preferences error")

        return jsonify({
            "error": "Unable to save preferences."
        }), 500


# =====================================================
# MODEL METRICS
# =====================================================

@app.route("/metrics")
@login_required
def metrics():

    possible_paths = [
        os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "ml",
            "metrics.json"
        ),

        os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "metrics.json"
        )
    ]

    for metrics_path in possible_paths:

        if os.path.exists(metrics_path):

            try:

                with open(
                    metrics_path,
                    "r",
                    encoding="utf-8"
                ) as file:

                    metrics_data = json.load(file)

                return jsonify(metrics_data)

            except Exception:

                app.logger.exception("Metrics loading error")

                return jsonify({
                    "error": "Unable to load model metrics."
                }), 500

    return jsonify({
        "available": False,
        "message": "Model metrics file is not available."
    }), 404


# =====================================================
# ERROR HANDLERS
# =====================================================

@app.errorhandler(404)
def page_not_found(error):

    if request.path.startswith("/api/"):

        return jsonify({
            "error": "API endpoint not found."
        }), 404

    return "Page not found.", 404


@app.errorhandler(500)
def internal_server_error(error):

    return jsonify({
        "error": "An internal server error occurred."
    }), 500


# =====================================================
# RUN APPLICATION
# =====================================================

if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )