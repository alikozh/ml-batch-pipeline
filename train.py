"""Train a RandomForest on the Iris dataset and save it to model.joblib."""
import joblib
from sklearn.datasets import load_iris
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split

from config import FEATURES, MODEL_PATH


def main() -> None:
    iris = load_iris(as_frame=True)
    X = iris.data.copy()
    X.columns = FEATURES                 # same column names as in the database
    y = iris.target

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, stratify=y, random_state=42
    )
    model = RandomForestClassifier(n_estimators=50, max_depth=3, random_state=42)
    model.fit(X_train, y_train)
    print(f"Test accuracy: {accuracy_score(y_test, model.predict(X_test)):.3f}")

    joblib.dump({"model": model, "target_names": list(iris.target_names)}, MODEL_PATH)
    print(f"Model saved to {MODEL_PATH.name}")


if __name__ == "__main__":
    main()
