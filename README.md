# Plagiarism Detection System — MCA Mini Project (2026–2027)

A Flask web application that classifies submitted text as **Likely Original** or **Potentially Plagiarized** using the supplied TF-IDF vectorizer and SVM model. It includes user registration/login, personal check history, and an admin dashboard. The database runs on SQLite by default and can be switched to MySQL using an environment variable.

## Project features
- Frontend: HTML, CSS, responsive interface
- Backend: Python + Flask
- Database: MySQL supported; SQLite default for easy local setup
- ML: Scikit-learn, TF-IDF and supplied SVM model (`model.pkl`, `tv.pkl`)
- NLP classification, saved prediction history, user authentication
- Admin dashboard with user and check summaries
- Training script to compare Logistic Regression, Naive Bayes, Random Forest and SVM

## 1. Requirements
- Python 3.10 or 3.11 recommended
- VS Code (or another Python IDE)
- For MySQL mode: MySQL Server and a database user

> The supplied pickle files were serialized with scikit-learn 1.6.1. Keep the pinned version in `requirements.txt` to reduce model compatibility problems. Only load pickle files from a trusted source.

## 2. Setup on Windows
Open a terminal in this project folder:

```powershell
py -3.11 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

The app uses SQLite automatically, so you can start it without installing or configuring MySQL:

```powershell
flask --app app init-db
python app.py
```
Open `http://127.0.0.1:5000` in your browser and create a normal user account.

## 3. Enable MySQL (as specified in the synopsis)
1. Start MySQL Server.
2. Run the SQL in `schema_mysql.sql` (for example in MySQL Workbench).
3. Open `.env` and set your own connection details:

```env
SECRET_KEY=your-long-random-secret
DATABASE_URL=mysql+pymysql://root:YOUR_PASSWORD@localhost:3306/plagiarism_db?charset=utf8mb4
```

4. Run the database initialization command and start the app:

```powershell
flask --app app init-db
python app.py
```

Do not upload `.env` or share your database password. If your MySQL password contains special URL characters, URL-encode it.

## 4. Create an admin account
With the virtual environment active and the database configured:

```powershell
flask --app app create-admin
```
Enter the admin name, email and password when prompted. Admin dashboard is available at `/admin`. Never make a normal user an admin by changing a public form field.

## 5. Project structure
```text
Plagiarism-Detection-System-MCA/
├── app.py
├── model.pkl
├── tv.pkl
├── train_models.py
├── requirements.txt
├── .env.example
├── schema_mysql.sql
├── README.md
├── dataset/
├── instance/                 # SQLite database is created here
├── templates/
│   ├── base.html
│   ├── landing.html
│   ├── auth.html
│   ├── dashboard.html
│   ├── check.html
│   ├── history.html
│   ├── admin.html
│   └── error.html
└── static/
    └── styles.css
```

## 6. Train and compare models (optional)
Prepare a labelled CSV file with these exact columns:
- `source_text`: text sample
- `label`: `0` for original and `1` for plagiarized

Then run:

```powershell
python train_models.py dataset/plagiarism_dataset.csv
```
The script reports accuracy, precision, recall and F1-score for Logistic Regression, Naive Bayes, Random Forest and Linear SVM. It saves `best_pipeline.pkl` and `model_comparison.csv`. The current web app uses the provided `model.pkl` and `tv.pkl`; changing to a newly trained pipeline requires updating `load_ml_assets()` and prediction code together.

## Important project limitation
This project is a supervised text classifier. It predicts a class from patterns learned in its training dataset. It does **not** search Google, the internet, journals, or external repositories for matching sources, and it does not calculate a verified plagiarism percentage. Predictions can be wrong and should be reviewed by a human. The quality of the model depends on the size, balance and quality of the labelled dataset.

## Academic project details
- Project: Plagiarism Detection System
- Programme: Master of Computer Applications (MCA), Year 1 / Semester 1
- Academic year: 2026–2027
- Domain: Artificial Intelligence, Machine Learning and NLP
