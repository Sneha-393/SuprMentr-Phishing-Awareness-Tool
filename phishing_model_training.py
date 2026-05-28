from pathlib import Path

from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import joblib

BASE_DIR = Path(__file__).resolve().parent
PROCESSED_DATA_PATH = BASE_DIR / 'processed_data.pkl'
MODEL_PATH = BASE_DIR / 'phishing_model.pkl'


def main() -> None:
	# Load processed data
	X_train, X_test, y_train, y_test = joblib.load(PROCESSED_DATA_PATH)

	# Train Logistic Regression model
	model = LogisticRegression(max_iter=2000, class_weight='balanced', solver='liblinear', random_state=42)
	model.fit(X_train, y_train)

	# Evaluate model
	y_pred = model.predict(X_test)
	accuracy = accuracy_score(y_test, y_pred)
	print(f'Accuracy: {accuracy:.4f}')
	print(f'Confusion Matrix:\n{confusion_matrix(y_test, y_pred)}')
	print(f'Classification Report:\n{classification_report(y_test, y_pred)}')

	# Save model
	joblib.dump(model, MODEL_PATH)
	print(f'Model training complete. Saved to: {MODEL_PATH}')


if __name__ == '__main__':
	main()
