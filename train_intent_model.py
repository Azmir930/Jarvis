import argparse
from pathlib import Path

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, accuracy_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline


def load_dataset(csv_path: Path) -> pd.DataFrame:
    if not csv_path.exists():
        raise FileNotFoundError(f"Dataset not found: {csv_path}")
    return pd.read_csv(csv_path)


def build_pipeline() -> Pipeline:
    return Pipeline([
        ("tfidf", TfidfVectorizer(lowercase=True, ngram_range=(1, 2), stop_words="english")),
        ("classifier", LogisticRegression(max_iter=1000, random_state=42)),
    ])


def train(csv_path: Path, output_dir: Path) -> None:
    df = load_dataset(csv_path)
    X = df["text"].astype(str)
    y = df["intent"].astype(str)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    model = build_pipeline()
    model.fit(X_train, y_train)

    predictions = model.predict(X_test)
    print(f"Accuracy: {accuracy_score(y_test, predictions):.4f}")
    print("Classification report:")
    print(classification_report(y_test, predictions, zero_division=0))

    output_dir.mkdir(parents=True, exist_ok=True)
    model_path = output_dir / "assistant_intent_model.pkl"
    joblib.dump(model, model_path)
    print(f"Saved trained model to: {model_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train the assistant intent classification model.")
    parser.add_argument(
        "--csv",
        default="assistant_ml/assistant_intent_dataset.csv",
        help="Path to the intent dataset CSV file.",
    )
    parser.add_argument(
        "--output",
        default="assistant_ml/output",
        help="Directory to save the trained model.",
    )
    args = parser.parse_args()
    train(Path(args.csv), Path(args.output))
