# Plagiarism Detection System

An AI/ML-based web application designed to identify potentially plagiarized content using Natural Language Processing (NLP) and Machine Learning techniques.

## About the Project

The Plagiarism Detection System analyzes submitted text and predicts whether the content is Original or Plagiarized. It uses text preprocessing, TF-IDF feature extraction, and machine learning classification algorithms to perform text classification.

The application provides a user-friendly interface with authentication, a dashboard, plagiarism checking, and checking history.

## Features

- User Registration and Login
- Secure Authentication
- Interactive Dashboard
- Single Text Plagiarism Detection
- Machine Learning-Based Text Classification
- Checking History
- Admin Dashboard
- Database Management

## Technologies Used

**Frontend:** HTML, CSS, Bootstrap

**Backend:** Python, Flask

**Database:** MySQL

**Machine Learning:** Scikit-learn

**NLP Techniques:** TF-IDF Vectorization

**Algorithms:**
- Logistic Regression
- Naive Bayes
- Random Forest
- Support Vector Machine (SVM)

**Tools:** VS Code, MySQL Workbench, Git, GitHub

## Project Workflow

1. User registers or logs into the system.
2. User submits text for plagiarism detection.
3. The submitted text is preprocessed.
4. TF-IDF converts text into numerical features.
5. The trained machine learning model classifies the text.
6. The prediction result is displayed.
7. The checking history is maintained in the database.

## Project Structure

```text
Plagiarism-Detection-System/
│
├── app.py
├── models/
├── dataset/
│   └── plagiarism_dataset.csv
├── templates/
├── static/
├── requirements.txt
├── .env
└── README.md
```

*The structure above is illustrative; adjust it to match your actual repository.*

## Installation and Setup

1. Clone the repository:

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

2. Navigate to the project directory:

```bash
cd Plagiarism-Detection-System
```

3. Create a virtual environment:

```bash
python -m venv venv
```

4. Activate the environment (Windows):

```bash
venv\Scripts\activate
```

5. Install dependencies:

```bash
pip install -r requirements.txt
```

6. Configure your database credentials in the `.env` file.

7. Initialize the database:

```bash
flask --app app init-db
```

8. Run the application:

```bash
flask --app app run
```

## Future Enhancements

- Document upload support.
- Similarity percentage calculation.
- Larger and more diverse training datasets.
- Improved model accuracy and performance.
- Advanced plagiarism analysis.

