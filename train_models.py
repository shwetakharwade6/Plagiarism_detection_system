"""Train and compare four classifiers from a CSV dataset.
Expected CSV columns: source_text,label (label 0=original, 1=plagiarized).
Run: python train_models.py dataset/plagiarism_dataset.csv
"""
import sys
import os
import joblib
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, classification_report
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import LinearSVC

if len(sys.argv) < 2:
    raise SystemExit('Usage: python train_models.py path/to/dataset.csv')
path = sys.argv[1]
data = pd.read_csv(path)
if not {'source_text', 'label'}.issubset(data.columns):
    raise SystemExit('CSV must contain source_text and label columns.')
data = data.dropna(subset=['source_text', 'label'])
data['source_text'] = data['source_text'].astype(str).str.strip()
data['label'] = data['label'].astype(int)
if data['label'].nunique() < 2:
    raise SystemExit('Dataset must contain both classes: 0 and 1.')
X_train, X_test, y_train, y_test = train_test_split(data.source_text, data.label, test_size=0.2, random_state=42, stratify=data.label)
models = {
    'Logistic Regression': LogisticRegression(max_iter=1000),
    'Naive Bayes': MultinomialNB(),
    'Random Forest': RandomForestClassifier(n_estimators=200, random_state=42, class_weight='balanced'),
    'Support Vector Machine': LinearSVC(class_weight='balanced', random_state=42),
}
results = []
best = None
for name, classifier in models.items():
    pipe = Pipeline([('tfidf', TfidfVectorizer(lowercase=True, stop_words='english', max_features=30000, ngram_range=(1, 2))), ('classifier', classifier)])
    pipe.fit(X_train, y_train)
    pred = pipe.predict(X_test)
    metrics = {'model': name, 'accuracy': accuracy_score(y_test, pred), 'precision': precision_score(y_test, pred, zero_division=0), 'recall': recall_score(y_test, pred, zero_division=0), 'f1_score': f1_score(y_test, pred, zero_division=0)}
    results.append(metrics)
    print('\n', name, metrics)
    if best is None or metrics['f1_score'] > best[0]:
        best = (metrics['f1_score'], pipe, name)
os.makedirs(os.path.dirname(os.path.abspath(__file__)), exist_ok=True)
# Save pipeline in a single file; app.py continues using the supplied model.pkl/tv.pkl by default.
joblib.dump(best[1], os.path.join(os.path.dirname(__file__), 'best_pipeline.pkl'))
pd.DataFrame(results).to_csv(os.path.join(os.path.dirname(__file__), 'model_comparison.csv'), index=False)
print('\nBest model:', best[2])
print('Saved best_pipeline.pkl and model_comparison.csv')
