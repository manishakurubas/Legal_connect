

import joblib

# Load our trained Legal Connect model
model = joblib.load("legal_issue_classifier.pkl")

print("================================")
print("       LEGAL CONNECT AI")
print("================================")

# Get legal concern from the client
concern = input("\nEnter your legal concern: ")

# Predict the legal category
prediction = model.predict([concern])

# Get prediction probabilities
probabilities = model.predict_proba([concern])

# Find the highest probability
confidence = max(probabilities[0]) * 100

# Display the result
print("\nLEGAL ISSUE ANALYSIS")
print("----------------------------")

print("Your legal category is:", prediction[0])

print("Model confidence:", round(confidence, 2), "%")

print("\nAnalysis completed!")
