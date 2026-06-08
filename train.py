import os
import pickle

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.multiclass import OneVsRestClassifier
from sklearn.model_selection import train_test_split


def load_dataset(csv_path):
    df = pd.read_csv(csv_path, encoding="utf-8")
    df = df.dropna(subset=["text", "intent"])
    df = df[df["text"].str.strip().astype(bool) & df["intent"].str.strip().astype(bool)]
    return df


def train_and_save(csv_path, model_path, vectorizer_path):
    df = load_dataset(csv_path)
    X = df["text"].astype(str)
    y = df["intent"].astype(str)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    vectorizer = TfidfVectorizer(ngram_range=(1, 2), stop_words="english", max_features=10000)
    X_train_vec = vectorizer.fit_transform(X_train)

    model = OneVsRestClassifier(
        LogisticRegression(max_iter=2000, solver="liblinear", class_weight="balanced"),
        n_jobs=-1,
    )
    model.fit(X_train_vec, y_train)

    with open(model_path, "wb") as f:
        pickle.dump(model, f)
    with open(vectorizer_path, "wb") as f:
        pickle.dump(vectorizer, f)

    print("Model trained successfully!")


if __name__ == "__main__":
    base_dir = os.path.dirname(__file__)
    csv_path = os.path.join(base_dir, "combined_dataset.csv")
    model_path = os.path.join(base_dir, "model.pkl")
    vectorizer_path = os.path.join(base_dir, "vectorizer.pkl")

    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"Dataset file not found: {csv_path}")

    train_and_save(csv_path, model_path, vectorizer_path)
