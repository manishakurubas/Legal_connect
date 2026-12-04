

# Legal Connect

### An AI-Based Legal Assistance and Lawyer Recommendation System



Legal Connect is an AI-powered platform designed to help users identify their legal concerns and connect with suitable lawyers.



The system uses Machine Learning to classify legal issues and recommends relevant lawyers based on their specialization and approval status.



## Key Features



- Four separate portals: Client, Lawyer, Institution and Admin.

- AI-based legal issue classification.

- Lawyer recommendations based on legal issue categories.

- Lawyer registration and profile management.

- Admin approval of lawyer profiles.

- Client consultation and contact requests.

- Institution hiring requirements and lawyer applications.

- Lawyer application management.



## Technology Stack



**Frontend**

- HTML

- CSS

- JavaScript



**Backend**

- Python

- Django

- Django REST Framework

- Flask

- SQLite



**Machine Learning**

- Scikit-learn

- TF-IDF Vectorization

- Logistic Regression

- Pandas

- Joblib



## Project Structure



- `index.html` – Main landing page

- `client-dashboard.html` – Client portal

- `lawyer-dashboard.html` – Lawyer portal

- `institution-dashboard.html` – Institution portal

- `admin-dashboard.html` – Admin portal

- `backend/` – Django backend and APIs

- `ml_model/` – Flask service, ML model and datasets

- `assets/` – Project images and assets

- `script.js` – JavaScript functionality

- `styles.css` – Website styling



## Running the Project Locally



### 1. Install dependencies



Open a terminal in the `backend` folder and run:



```bash

py -m pip install -r requirements.txt

```



### 2. Configure environment variables



Create a `.env` file inside the `backend` folder and add:



```text

DJANGO_SECRET_KEY=your_secret_key

```



Use your own Django secret key. Never upload the `.env` file to GitHub.



### 3. Start the Django backend



From the `backend` folder:



```bash

py manage.py migrate

py manage.py runserver

```



### 4. Start the Flask ML service



Open another terminal in the `ml_model` folder:



```bash

py app.py

```



### 5. Run the frontend



Open the project using VS Code and launch `index.html` with Live Server.



## Machine Learning Workflow



1. The client enters a legal concern in natural language.

2. The trained TF-IDF and Logistic Regression model predicts the legal issue category.

3. The Flask service fetches approved lawyer profiles from Django.

4. Lawyers matching the predicted category are ranked.

5. The top suitable recommendations are returned to the client.



## Project Status



Developed as an academic mini-project for Artificial Intelligence and Data Science.



**Note:** This project is intended for educational purposes and does not replace professional legal advice.



