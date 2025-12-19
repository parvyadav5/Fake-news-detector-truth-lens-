"""
ML Model Training Script for Fake News Detection.

This script:
1. Loads the dataset (Kaggle Fake News dataset)
2. Preprocesses text using spaCy
3. Extracts TF-IDF features
4. Trains a Logistic Regression model
5. Evaluates performance
6. Saves model and vectorizer

Usage:
    python -m ml.trainer

Dataset expected format (CSV):
    - title: Article title
    - text: Article body
    - label: 0 (Fake) or 1 (Real)
"""

import os
import sys
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd
import numpy as np
import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix
)

from config.settings import MLConfig, DATA_DIR, MODEL_DIR
from ml.preprocessor import TextPreprocessor


def load_dataset(filepath: Path) -> pd.DataFrame:
    """
    Load and validate the dataset.
    
    Args:
        filepath: Path to CSV file
        
    Returns:
        DataFrame with 'text' and 'label' columns
    """
    print(f"\n📂 Loading dataset from: {filepath}")
    
    if not filepath.exists():
        raise FileNotFoundError(
            f"Dataset not found at {filepath}\n"
            "Please download from: https://www.kaggle.com/c/fake-news/data\n"
            "And place the CSV file in the data/ directory."
        )
    
    df = pd.read_csv(filepath)
    print(f"   Loaded {len(df)} samples")
    
    # Handle different column naming conventions
    text_col = None
    label_col = None
    
    # Try to find text column
    for col in ['text', 'content', 'article', 'body', 'Text']:
        if col in df.columns:
            text_col = col
            break
    
    # Try to find label column
    for col in ['label', 'Label', 'class', 'target', 'fake']:
        if col in df.columns:
            label_col = col
            break
    
    if text_col is None or label_col is None:
        raise ValueError(
            f"Could not find required columns. Found: {df.columns.tolist()}\n"
            "Expected: 'text' (or similar) and 'label' (or similar)"
        )
    
    # Rename columns to standard names
    df = df.rename(columns={text_col: 'text', label_col: 'label'})
    
    # Combine title and text if title exists
    if 'title' in df.columns:
        df['text'] = df['title'].fillna('') + ' ' + df['text'].fillna('')
    
    # Drop rows with missing text
    df = df.dropna(subset=['text'])
    df = df[df['text'].str.strip() != '']
    
    print(f"   After cleaning: {len(df)} samples")
    print(f"   Label distribution:\n{df['label'].value_counts()}")
    
    return df[['text', 'label']]


def preprocess_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Apply text preprocessing to the dataset.
    
    Args:
        df: DataFrame with 'text' column
        
    Returns:
        DataFrame with 'processed_text' column added
    """
    print("\n🔧 Preprocessing text...")
    
    preprocessor = TextPreprocessor()
    
    texts = df['text'].tolist()
    processed = preprocessor.preprocess_batch(texts)
    
    df = df.copy()
    df['processed_text'] = processed
    
    # Remove empty processed texts
    df = df[df['processed_text'].str.strip() != '']
    
    print(f"   Preprocessed {len(df)} samples")
    
    return df


def train_model(df: pd.DataFrame, test_size: float = 0.2, random_state: int = 42):
    """
    Train the fake news detection model.
    
    Args:
        df: Preprocessed DataFrame
        test_size: Fraction for test split
        random_state: Random seed for reproducibility
        
    Returns:
        Tuple of (model, vectorizer, metrics_dict)
    """
    print("\n📊 Splitting data...")
    
    X = df['processed_text']
    y = df['label']
    
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, 
        test_size=test_size, 
        random_state=random_state,
        stratify=y
    )
    
    print(f"   Training samples: {len(X_train)}")
    print(f"   Test samples: {len(X_test)}")
    
    # TF-IDF Vectorization
    print("\n🔤 Creating TF-IDF features...")
    
    vectorizer = TfidfVectorizer(
        max_features=MLConfig.TFIDF_MAX_FEATURES,
        ngram_range=MLConfig.TFIDF_NGRAM_RANGE,
        min_df=MLConfig.TFIDF_MIN_DF,
        stop_words='english'  # Additional stopword removal
    )
    
    X_train_tfidf = vectorizer.fit_transform(X_train)
    X_test_tfidf = vectorizer.transform(X_test)
    
    print(f"   Feature dimensions: {X_train_tfidf.shape[1]}")
    
    # Train Logistic Regression
    print("\n🤖 Training Logistic Regression model...")
    
    model = LogisticRegression(
        class_weight='balanced',  # Handle class imbalance
        max_iter=1000,
        random_state=random_state,
        n_jobs=-1,  # Use all CPU cores
        solver='lbfgs'
    )
    
    model.fit(X_train_tfidf, y_train)
    
    # Evaluate
    print("\n📈 Evaluating model...")
    
    y_pred = model.predict(X_test_tfidf)
    y_proba = model.predict_proba(X_test_tfidf)
    
    accuracy = accuracy_score(y_test, y_pred)
    precision = precision_score(y_test, y_pred, average='weighted')
    recall = recall_score(y_test, y_pred, average='weighted')
    f1 = f1_score(y_test, y_pred, average='weighted')
    
    print("\n" + "=" * 50)
    print("📊 MODEL PERFORMANCE")
    print("=" * 50)
    print(f"   Accuracy:  {accuracy:.4f}")
    print(f"   Precision: {precision:.4f}")
    print(f"   Recall:    {recall:.4f}")
    print(f"   F1 Score:  {f1:.4f}")
    print("\n" + "-" * 50)
    print("Classification Report:")
    print(classification_report(y_test, y_pred, target_names=['Fake', 'Real']))
    print("\nConfusion Matrix:")
    print(confusion_matrix(y_test, y_pred))
    print("=" * 50)
    
    metrics = {
        'accuracy': accuracy,
        'precision': precision,
        'recall': recall,
        'f1_score': f1,
        'test_samples': len(y_test),
        'train_samples': len(y_train)
    }
    
    return model, vectorizer, metrics


def save_model(model, vectorizer, metrics: dict):
    """
    Save trained model and vectorizer to disk.
    
    Args:
        model: Trained model
        vectorizer: Fitted TF-IDF vectorizer
        metrics: Dictionary of performance metrics
    """
    print("\n💾 Saving model and vectorizer...")
    
    # Create models directory if needed
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    
    # Save model
    model_path = MLConfig.MODEL_PATH
    joblib.dump(model, model_path)
    print(f"   Model saved to: {model_path}")
    
    # Save vectorizer
    vectorizer_path = MLConfig.VECTORIZER_PATH
    joblib.dump(vectorizer, vectorizer_path)
    print(f"   Vectorizer saved to: {vectorizer_path}")
    
    # Save metrics
    metrics_path = MODEL_DIR / "metrics.json"
    import json
    with open(metrics_path, 'w') as f:
        json.dump(metrics, f, indent=2)
    print(f"   Metrics saved to: {metrics_path}")


def main():
    """Main training pipeline."""
    print("=" * 60)
    print("🔍 FAKE NEWS DETECTION - MODEL TRAINING")
    print("=" * 60)
    
    # Find dataset file - prioritize merged_dataset.csv (includes LIAR + user feedback)
    merged_dataset = DATA_DIR / "merged_dataset.csv"
    final_dataset = DATA_DIR / "final_dataset.csv"
    
    if merged_dataset.exists():
        dataset_path = merged_dataset
        print("\n📊 Using MERGED dataset (includes LIAR + user feedback)")
    elif final_dataset.exists():
        dataset_path = final_dataset
    else:
        dataset_files = list(DATA_DIR.glob("*.csv"))
        if not dataset_files:
            print("\n❌ No CSV files found in data/ directory!")
            print("\nPlease download a dataset and place it in:")
            print(f"   {DATA_DIR}")
            print("\nRecommended datasets:")
            print("   - Kaggle Fake News: https://www.kaggle.com/c/fake-news/data")
            print("   - LIAR dataset: https://www.cs.ucsb.edu/~william/data/liar_dataset.zip")
            print("\nOr run: python ml/merge_datasets.py")
            return
        dataset_path = dataset_files[0]
    
    print(f"\n📁 Using dataset: {dataset_path.name}")
    
    try:
        # Step 1: Load data
        df = load_dataset(dataset_path)
        
        # Step 2: Preprocess
        df = preprocess_data(df)
        
        # Step 3: Train
        model, vectorizer, metrics = train_model(df)
        
        # Step 4: Save
        save_model(model, vectorizer, metrics)
        
        print("\n✅ Training complete!")
        print("You can now run the application with: python run.py")
        
    except Exception as e:
        print(f"\n❌ Training failed: {str(e)}")
        raise


if __name__ == "__main__":
    main()
