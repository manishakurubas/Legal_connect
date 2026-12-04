
from flask import Flask, request, jsonify
from flask_cors import CORS
from pathlib import Path
import pandas as pd
import joblib
import json
import sqlite3
import requests
from datetime import datetime, timezone

app = Flask(__name__)
CORS(app)

BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "contact_requests.db"

# Live recommendations now use approved lawyers from Django.
DEMO_MODE = False

# Load trained AI classification model
model = joblib.load(BASE_DIR / "legal_issue_classifier.pkl")

# Keep the existing dataset for the legacy contact endpoint.
lawyers = pd.read_csv(BASE_DIR / "lawyer_dataset.csv")


# --------------------------------------------------
# CATEGORY NORMALIZATION
# --------------------------------------------------

def normalize_category(category):

    category = str(category).strip().lower().replace(" ", "_")

    category_mapping = {
        # Consumer issues
        "consumer": "consumer_issue",
        "consumer_issue": "consumer_issue",
        "consumer_law": "consumer_issue",

        # Cybercrime
        "cybercrime": "cybercrime",
        "cyber_crime": "cybercrime",

        # Employment issues
        "employment": "employment_issue",
        "employee": "employment_issue",
        "labor": "employment_issue",
        "labour": "employment_issue",
        "employment_issue": "employment_issue",
        "employment_law": "employment_issue",

        # Property disputes
        "property": "property_dispute",
        "property_dispute": "property_dispute",
        "property_law": "property_dispute",

        # Family issues
        "family": "family_issue",
        "family_issue": "family_issue",
        "family_law": "family_issue",

        # Criminal issues
        "criminal": "criminal_issue",
        "criminal_issue": "criminal_issue",
        "criminal_law": "criminal_issue",
    }

    return category_mapping.get(category, category)


# --------------------------------------------------
# LAWYER RANKING ALGORITHM
# --------------------------------------------------

def rank_lawyers(matching_lawyers):

    matching_lawyers = matching_lawyers.copy()

    matching_lawyers["experience_years"] = pd.to_numeric(
        matching_lawyers["experience_years"],
        errors="coerce"
    ).fillna(0)

    matching_lawyers["rating"] = pd.to_numeric(
        matching_lawyers["rating"],
        errors="coerce"
    ).fillna(0)

    max_experience = max(
        matching_lawyers["experience_years"].max(),
        1
    )

    experience_score = (
        matching_lawyers["experience_years"] / max_experience
    ) * 60

    rating_score = (
        matching_lawyers["rating"].clip(0, 5) / 5
    ) * 40

    matching_lawyers["recommendation_score"] = (
        experience_score + rating_score
    )

    return matching_lawyers.sort_values(
        by="recommendation_score",
        ascending=False
    )


# --------------------------------------------------
# DATABASE INITIALIZATION
# --------------------------------------------------

def initialize_database():

    with sqlite3.connect(DATABASE) as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS contact_requests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                lawyer_id TEXT NOT NULL,
                lawyer_name TEXT NOT NULL,
                client_name TEXT NOT NULL,
                client_email TEXT NOT NULL,
                client_phone TEXT NOT NULL,
                message TEXT NOT NULL,
                status TEXT DEFAULT 'Pending',
                created_at TEXT NOT NULL
            )
        """)


initialize_database()


# --------------------------------------------------
# HOME
# --------------------------------------------------

@app.route("/")
def home():

    return "Legal Connect AI Backend is Running!"


# --------------------------------------------------
# AI CLASSIFICATION AND REAL LAWYER RECOMMENDATION
# --------------------------------------------------

@app.route("/recommend", methods=["POST"])
def recommend():

    data = request.get_json(silent=True) or {}

    concern = data.get("concern", "")

    # Validate legal concern
    if not isinstance(concern, str) or not concern.strip():

        return jsonify({
            "error": "Please enter a legal concern."
        }), 400

    concern = concern.strip()

    # Predict legal category using trained ML model
    predicted_category = model.predict([concern])[0]

    category = normalize_category(predicted_category)

    # --------------------------------------------------
    # FETCH APPROVED LAWYERS FROM DJANGO
    # --------------------------------------------------

    try:

        response = requests.get(
            "http://127.0.0.1:8000/api/approved-lawyers/",
            timeout=10
        )

        response.raise_for_status()

        lawyer_data = response.json().get("lawyers", [])

    except requests.RequestException as error:

        print("Django connection error:", error)

        return jsonify({
            "error": (
                "Unable to connect to the lawyer database. "
                "Please try again."
            )
        }), 503

    # Check whether approved lawyers exist
    if not lawyer_data:

        return jsonify({
            "predicted_category": category,
            "recommendations": [],
            "demo_mode": False,
            "message": (
                "No approved lawyer profiles are currently available."
            )
        }), 200

    # Convert Django lawyer profiles into DataFrame
    matching_lawyers = pd.DataFrame(lawyer_data)

    # --------------------------------------------------
    # MATCH LAWYERS WITH PREDICTED CATEGORY
    # --------------------------------------------------

    matching_lawyers["normalized_specialization"] = (
        matching_lawyers["specialization"].apply(normalize_category)
    )

    matching_lawyers = matching_lawyers[
        matching_lawyers["normalized_specialization"] == category
    ].copy()

    # Only verified and approved lawyers
    matching_lawyers = matching_lawyers[
        matching_lawyers["verification_status"]
        .astype(str)
        .str.upper() == "APPROVED"
    ]

    # No matching lawyers
    if matching_lawyers.empty:

        return jsonify({
            "predicted_category": category,
            "recommendations": [],
            "demo_mode": False,
            "message": (
                "No suitable approved lawyers found "
                "for this legal issue."
            )
        }), 200

    # --------------------------------------------------
    # RANK MATCHING LAWYERS
    # --------------------------------------------------

    # Ratings are not currently stored in Django.
    # Use 0 until the rating/review system is implemented.
    matching_lawyers["rating"] = 0

    ranked_lawyers = rank_lawyers(matching_lawyers)

    # Return top 3 recommendations
    top_lawyers = ranked_lawyers.head(3).copy()

    # Remove internal normalization column
    top_lawyers = top_lawyers.drop(
        columns=["normalized_specialization"],
        errors="ignore"
    )

    # Convert DataFrame to JSON-compatible records
    recommendations = json.loads(
        top_lawyers.to_json(orient="records")
    )

    return jsonify({
        "predicted_category": category,
        "recommendations": recommendations,
        "demo_mode": False,
        "message": (
            "Recommendations are from approved lawyer profiles."
        )
    }), 200


# --------------------------------------------------
# LEGACY CLIENT CONTACT REQUEST
# --------------------------------------------------

@app.route("/contact", methods=["POST"])
def contact_lawyer():

    data = request.get_json(silent=True) or {}

    lawyer_id = str(data.get("lawyer_id", "")).strip()
    client_name = str(data.get("client_name", "")).strip()
    client_email = str(data.get("client_email", "")).strip()
    client_phone = str(data.get("client_phone", "")).strip()
    message = str(data.get("message", "")).strip()

    # Validate form fields
    if not all([
        lawyer_id,
        client_name,
        client_email,
        client_phone,
        message
    ]):

        return jsonify({
            "error": "Please complete all contact form fields."
        }), 400

    # Find lawyer in existing CSV dataset
    selected_lawyer = lawyers[
        lawyers["lawyer_id"].astype(str) == lawyer_id
    ]

    if selected_lawyer.empty:

        return jsonify({
            "error": "Selected lawyer profile was not found."
        }), 404

    lawyer_name = str(
        selected_lawyer.iloc[0]["name"]
    )

    created_at = datetime.now(timezone.utc).isoformat()

    try:

        with sqlite3.connect(DATABASE) as connection:

            cursor = connection.execute("""
                INSERT INTO contact_requests (
                    lawyer_id,
                    lawyer_name,
                    client_name,
                    client_email,
                    client_phone,
                    message,
                    status,
                    created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                lawyer_id,
                lawyer_name,
                client_name,
                client_email,
                client_phone,
                message,
                "Pending",
                created_at
            ))

            request_id = cursor.lastrowid

        return jsonify({
            "success": True,
            "request_id": request_id,
            "message": (
                "Your contact request has been recorded successfully."
            ),
            "lawyer_name": lawyer_name
        }), 201

    except sqlite3.Error as error:

        print("Database error:", error)

        return jsonify({
            "error": "Unable to save your contact request."
        }), 500


# --------------------------------------------------
# RUN FLASK APPLICATION
# --------------------------------------------------

if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )