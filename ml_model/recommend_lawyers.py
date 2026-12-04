

import pandas as pd
import joblib
from pathlib import Path

# --------------------------------------------------
# 1. LOAD EXISTING MODEL AND LAWYER DATASET
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent

model = joblib.load(BASE_DIR / "legal_issue_classifier.pkl")
lawyers = pd.read_csv(BASE_DIR / "lawyer_dataset.csv")

# True only for our sample-data demonstration.
# Change to False when using real lawyer profiles.
DEMO_MODE = True

REQUIRED_COLUMNS = [
    "name",
    "specialization",
    "qualification",
    "experience_years",
    "location",
    "languages",
    "consultation_fee",
    "rating",
    "verification_status"
]

missing_columns = [
    column for column in REQUIRED_COLUMNS
    if column not in lawyers.columns
]

if missing_columns:
    raise ValueError(f"Missing dataset columns: {missing_columns}")


# --------------------------------------------------
# 2. NORMALIZE LEGAL CATEGORY LABELS
# --------------------------------------------------

def normalize_category(category):

    category = str(category).strip().lower()

    category_mapping = {
        "consumer": "consumer_issue",
        "consumer_issue": "consumer_issue",
        "cybercrime": "cybercrime",
        "employment": "employment_issue",
        "employee": "employment_issue",
        "labor": "employment_issue",
        "employment_issue": "employment_issue",
        "property": "property_dispute",
        "property_dispute": "property_dispute",
        "family": "family_issue",
        "family_issue": "family_issue",
        "criminal": "criminal_issue",
        "criminal_issue": "criminal_issue"
    }

    return category_mapping.get(
        category.replace(" ", "_"),
        category.replace(" ", "_")
    )


# --------------------------------------------------
# 3. RECOMMENDATION SCORING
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
        matching_lawyers["experience_years"].max(), 1
    )

    # Experience contributes 60% of the score.
    experience_score = (
        matching_lawyers["experience_years"] / max_experience
    ) * 60

    # Rating contributes 40% of the score.
    rating_score = (
        matching_lawyers["rating"].clip(0, 5) / 5
    ) * 40

    matching_lawyers["recommendation_score"] = (
        experience_score + rating_score
    )

    matching_lawyers = matching_lawyers.sort_values(
        by="recommendation_score",
        ascending=False
    )

    return matching_lawyers


# --------------------------------------------------
# 4. CLIENT INPUT
# --------------------------------------------------

print("=" * 48)
print("             LEGAL CONNECT")
print("     AI-BASED LAWYER RECOMMENDATION")
print("=" * 48)

concern = input(
    "\nDescribe your legal concern: "
).strip()

if not concern:
    print("\nPlease enter a legal concern.")

else:

    # --------------------------------------------------
    # 5. AI LEGAL ISSUE CLASSIFICATION
    # --------------------------------------------------

    predicted_category = model.predict([concern])[0]

    category = normalize_category(predicted_category)

    print("\nAI ANALYSIS COMPLETED")
    print("Predicted Category:", category.replace("_", " ").title())

    # --------------------------------------------------
    # 6. MATCH LAWYERS BY SPECIALIZATION
    # --------------------------------------------------

    lawyers["normalized_specialization"] = (
        lawyers["specialization"].apply(normalize_category)
    )

    matching_lawyers = lawyers[
        lawyers["normalized_specialization"] == category
    ].copy()

    # --------------------------------------------------
    # 7. VERIFICATION FILTER
    # --------------------------------------------------

    if not DEMO_MODE:

        matching_lawyers = matching_lawyers[
            matching_lawyers["verification_status"]
            .astype(str)
            .str.strip()
            .str.upper()
            .isin(["APPROVED", "VERIFIED"])
        ]

    # --------------------------------------------------
    # 8. RANK AND DISPLAY RECOMMENDATIONS
    # --------------------------------------------------

    if matching_lawyers.empty:

        print("\nNo suitable approved lawyer profiles found.")
        print("Please try again when matching profiles are available.")

    else:

        ranked_lawyers = rank_lawyers(matching_lawyers)

        print("\nTOP RECOMMENDED LAWYERS")

        if DEMO_MODE:
            print("\nDEMONSTRATION ONLY:")
            print("Profiles are sample data and are NOT verified.")

        for index, (_, lawyer) in enumerate(
            ranked_lawyers.head(3).iterrows(), start=1
        ):

            print("\n" + "-" * 42)
            print(f"RANK: {index}")
            print("Name:", lawyer["name"])
            print("Specialization:", lawyer["specialization"])
            print("Qualification:", lawyer["qualification"])
            print("Experience:", lawyer["experience_years"], "years")
            print("Location:", lawyer["location"])
            print("Languages:", lawyer["languages"])
            print("Consultation Fee: Rs.", lawyer["consultation_fee"])
            print("Rating:", lawyer["rating"], "/ 5")
            
            print(
                "Recommendation Score:",
                round(lawyer["recommendation_score"], 2),
                "/ 100"
            )

        print("\nRecommendation process completed!")
