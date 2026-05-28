from __future__ import annotations

import random
import re
from pathlib import Path

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split


SEED = 42
BASE_DIR = Path(__file__).resolve().parent
SOURCE_DATASET = BASE_DIR / 'dataset.csv'
ENHANCED_DATASET = BASE_DIR / 'dataset_enhanced.csv'
VECTORIZER_PATH = BASE_DIR / 'tfidf_vectorizer.pkl'
PROCESSED_DATA_PATH = BASE_DIR / 'processed_data.pkl'

STOP_WORDS = {
    'a', 'an', 'and', 'are', 'as', 'at', 'be', 'but', 'by', 'for', 'from', 'has', 'have',
    'i', 'if', 'in', 'is', 'it', 'its', 'me', 'my', 'not', 'of', 'on', 'or', 'our', 'out',
    'please', 'that', 'the', 'this', 'to', 'too', 'we', 'you', 'your', 'with', 'will', 'now'
}

PHISHING_PREFIXES = [
    'urgent: ', 'action required: ', 'verify now: ', 'account notice: ', 'security alert: ',
]
PHISHING_SUFFIXES = [
    ' respond immediately.', ' failure to comply may suspend access.', ' click the link below.',
    ' your account needs immediate verification.',
]
LEGIT_PREFIXES = [
    'friendly reminder: ', 'scheduled update: ', 'notice: ', 'hello, ', 'thank you for your time, ',
]
LEGIT_SUFFIXES = [
    ' please review at your convenience.', ' no action is needed right now.', ' this is for your reference.',
    ' you can safely verify this through the official website.',
]

PHISHING_REPLACEMENTS = [
    ('account', ['account', 'profile', 'login']),
    ('verify', ['verify', 'confirm', 'validate']),
    ('click', ['click', 'open', 'tap']),
    ('urgent', ['urgent', 'immediate', 'critical']),
    ('suspended', ['suspended', 'locked', 'disabled']),
    ('password', ['password', 'passcode', 'credentials']),
]
LEGIT_REPLACEMENTS = [
    ('appointment', ['appointment', 'booking', 'meeting']),
    ('reminder', ['reminder', 'follow-up', 'note']),
    ('tomorrow', ['tomorrow', 'later today', 'this week']),
    ('invoice', ['invoice', 'receipt', 'statement']),
    ('update', ['update', 'notice', 'message']),
    ('please', ['please', 'kindly', ''],),
]


def normalize_text(text: str) -> str:
    text = text.lower().strip()
    text = re.sub(r'\s+', ' ', text)
    tokens = [token for token in re.findall(r"[a-z0-9']+", text) if token not in STOP_WORDS]
    return ' '.join(tokens)


def mutate_message(message: str, label: str, variant_index: int) -> str:
    rng = random.Random(SEED + variant_index * 97 + (1 if label == 'phishing' else 2))
    text = message.strip()

    if label == 'phishing':
        text = f"{rng.choice(PHISHING_PREFIXES)}{text}"
        text = f"{text}{rng.choice(PHISHING_SUFFIXES)}"
        for source, options in PHISHING_REPLACEMENTS:
            if source in text.lower():
                chosen = rng.choice(options)
                text = re.sub(source, chosen, text, flags=re.IGNORECASE)
    else:
        text = f"{rng.choice(LEGIT_PREFIXES)}{text}"
        text = f"{text}{rng.choice(LEGIT_SUFFIXES)}"
        for source, options in LEGIT_REPLACEMENTS:
            if source in text.lower():
                chosen = rng.choice(options)
                text = re.sub(source, chosen, text, flags=re.IGNORECASE)

    if rng.random() < 0.4:
        text = text.replace('.', '!')
    if rng.random() < 0.25:
        text = text.replace(':', ' -')

    return re.sub(r'\s+', ' ', text).strip()


def build_enhanced_dataset(df: pd.DataFrame, copies_per_row: int = 16) -> pd.DataFrame:
    rows = []
    for _, row in df.iterrows():
        message = str(row['message'])
        label = str(row['label'])
        rows.append({'message': message, 'label': label})

        for variant_index in range(copies_per_row):
            rows.append({
                'message': mutate_message(message, label, variant_index),
                'label': label,
            })

    enhanced = pd.DataFrame(rows).drop_duplicates(subset=['message', 'label']).reset_index(drop=True)
    return enhanced.sample(frac=1, random_state=SEED).reset_index(drop=True)


def main() -> None:
    df = pd.read_csv(SOURCE_DATASET)
    df['label'] = df['label'].str.strip().str.lower()

    enhanced = build_enhanced_dataset(df, copies_per_row=16)
    enhanced.to_csv(ENHANCED_DATASET, index=False)

    enhanced['label'] = enhanced['label'].map({'phishing': 1, 'not phishing': 0})
    enhanced['message'] = enhanced['message'].apply(normalize_text)

    X = enhanced['message']
    y = enhanced['label']
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=SEED,
        stratify=y,
    )

    vectorizer = TfidfVectorizer(max_features=4000, ngram_range=(1, 2), min_df=1)
    X_train_vec = vectorizer.fit_transform(X_train)
    X_test_vec = vectorizer.transform(X_test)

    joblib.dump(vectorizer, VECTORIZER_PATH)
    joblib.dump((X_train_vec, X_test_vec, y_train, y_test), PROCESSED_DATA_PATH)

    print(f'Data preparation complete. Enhanced rows: {len(enhanced)}')
    print(f'Dataset saved to: {ENHANCED_DATASET}')


if __name__ == '__main__':
    main()
