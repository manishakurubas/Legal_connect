import joblib

import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

# 1. Load dataset
data = pd.read_csv("legal_connect_cleaned_training_dataset.csv", sep="\t")
print("Dataset shape:", data.shape)
print("Columns:", data.columns.tolist())
print("\nCategory distribution:")
print(data["category"].value_counts())

# 2. Separate text and category
X = data["text"]
y = data["category"]

# 3. Split data into training and testing sets
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

# 4. Create the NLP classification pipeline
model = Pipeline([
    ("tfidf", TfidfVectorizer(ngram_range=(1, 2))),
    ("classifier", LogisticRegression(
        max_iter=1000,
        class_weight="balanced"
    ))
])

# 5. Train the model
model.fit(X_train, y_train)

# 6. Predict test data
predictions = model.predict(X_test)

# 7. Evaluate the model
print("\nMODEL ACCURACY:")
print(accuracy_score(y_test, predictions))

print("\nCLASSIFICATION REPORT:")
print(classification_report(y_test, predictions, zero_division=0))

print("\nCONFUSION MATRIX:")
print(confusion_matrix(y_test, predictions))

print("\nMODEL TRAINING COMPLETED!")
# Save the trained model
joblib.dump(model, "legal_issue_classifier.pkl")

print("MODEL SAVED SUCCESSFULLY!")

