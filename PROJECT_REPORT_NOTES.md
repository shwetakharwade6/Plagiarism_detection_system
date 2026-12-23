# Demonstration and report checklist

1. Show registration and login.
2. Run a sample text check and explain the TF-IDF → SVM prediction flow.
3. Show the prediction result and the limitation that this is classification, not internet-wide source matching.
4. Open personal history and show that a user's records are private to that account.
5. Sign in using the separately created admin account and show the admin dashboard.
6. Explain the database tables: `user` and `check_history`.
7. For the model-comparison section, run `train_models.py` on a properly labelled dataset and include the generated metrics in the report. Do not invent accuracy values.

## Database design
- `user`: id (PK), name, email (unique), password_hash, role, created_at
- `check_history`: id (PK), user_id (FK → user.id), submitted_text, prediction, created_at

## DFD / ERD guidance
External entity: Student/User. Main process: Authenticate User → Submit Text → TF-IDF Vectorization → ML Classification → Display Result → Save History. Admin can view registered users and recent checks.
