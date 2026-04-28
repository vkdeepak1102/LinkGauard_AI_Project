import os
import sys
import pandas as pd
import numpy as np
import joblib
import json
from sklearn.ensemble import RandomForestClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, classification_report

# Ensure python path catches the app module
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# ============================================================================
# NEW FEATURE LIST - URL-extractable only (excludes web-scraped features)
# ============================================================================
# Only numeric features - exclude 'domain' which is a string
NEW_FEATURES = [
    # Basic URL counts
    'url_len', '@', '?', '-', '=', '.', '#', '%', '+', '$', '!', '*', ',', '//',
    'digits', 'letters',
    # Domain features
    'abnormal_url', 'https', 'Shortining_Service', 'having_ip_address',
    # Phishing indicators
    'phish_urgency_words', 'phish_security_words', 'phish_brand_mentions', 'phish_brand_hijack',
    'phish_multiple_subdomains', 'phish_long_path', 'phish_many_params', 'phish_suspicious_tld',
    'phish_adv_exact_brand_match', 'phish_adv_brand_in_subdomain', 'phish_adv_brand_in_path',
    'phish_adv_hyphen_count', 'phish_adv_number_count', 'phish_adv_suspicious_tld',
    'phish_adv_long_domain', 'phish_adv_many_subdomains', 'phish_adv_encoded_chars',
    'phish_adv_path_keywords', 'phish_adv_has_redirect', 'phish_adv_many_params',
    # Path features
    'path_has_hacked_terms', 'suspicious_extension', 'path_underscore_count',
    # Domain type
    'is_gov_edu',
]

# Label mapping: Grouped (Option C)
# 0 = benign (original label 0)
# 1 = social engineering (original label 1 = phishing + label 2 = defacement)
# 2 = malware (original label 3)
LABEL_MAP = {
    0: 0,  # benign -> 0
    1: 1,  # phishing -> 1 (social)
    2: 1,  # defacement -> 1 (social)
    3: 2,  # malware -> 2
}


def load_and_prepare_data(csv_path: str) -> tuple:
    """Load dataset and prepare features/labels with memory optimization."""
    print("=" * 70)
    print("LINKGUARD-AI MODEL TRAINING - FULL DATASET (Option C: Grouped)")
    print("=" * 70)
    
    print(f"\nLoading dataset: {csv_path}")
    
    # Load data in smaller chunks
    chunks = []
    chunk_size = 50000
    
    cols_to_load = ['label'] + NEW_FEATURES
    
    for chunk in pd.read_csv(csv_path, chunksize=chunk_size, usecols=cols_to_load):
        # Apply label mapping
        chunk['label_grouped'] = chunk['label'].map(LABEL_MAP)
        # Select only available features
        available = [f for f in NEW_FEATURES if f in chunk.columns]
        chunks.append(chunk[['label_grouped'] + available].copy())
        
        if len(chunks) % 5 == 0:
            print(f"  Loaded {len(chunks) * chunk_size:,} rows...")
    
    df = pd.concat(chunks, ignore_index=True)
    del chunks
    import gc
    gc.collect()
    
    print(f"Loaded {len(df):,} rows")
    
    # Show original distribution using original labels
    print("\nOriginal Label Distribution:")
    label_0 = (df['label_grouped'] == 0).sum()
    label_1 = (df['label_grouped'] == 1).sum()
    label_2 = (df['label_grouped'] == 2).sum()
    print(f"  Benign: {label_0:,}")
    print(f"  Social (Phish+Deface): {label_1:,}")
    print(f"  Malware: {label_2:,}")
    
    # Grouped distribution
    print("\nGrouped Label Distribution:")
    label_counts = df['label_grouped'].value_counts().sort_index()
    label_names = {0: 'Benign', 1: 'Social (Phish+Deface)', 2: 'Malware'}
    for label, count in label_counts.items():
        name = label_names.get(label, 'Unknown')
        pct = 100 * count / len(df)
        print(f"  {label} ({name}): {count:,} ({pct:.1f}%)")
    
    # Select only URL-extractable features
    available_features = [f for f in NEW_FEATURES if f in df.columns]
    print(f"\nUsing {len(available_features)} URL-extractable features")
    
    # Extract features and labels
    X = df[available_features].astype('int32').values
    y = df['label_grouped'].astype('int8').values
    
    del df
    gc.collect()
    
    print(f"\nFeature matrix shape: {X.shape}")
    print(f"Label array shape: {y.shape}")
    
    return X, y, available_features


def train_models(X: np.ndarray, y: np.ndarray, feature_names: list):
    """Train Random Forest and Decision Tree classifiers."""
    
    print("\n" + "=" * 70)
    print("TRAINING MODELS")
    print("=" * 70)
    
    # Split data: 80% train, 20% test
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    print(f"\nTrain set: {len(X_train):,} samples")
    print(f"Test set: {len(X_test):,} samples")
    
    # Free original data
    del X, y
    import gc
    gc.collect()
    
    print("\nTraining class distribution:")
    for label in sorted(np.unique(y_train)):
        count = (y_train == label).sum()
        print(f"  Class {label}: {count:,}")
    
    # === Random Forest (single thread to avoid memory issues) ===
    print("\n--- Training Random Forest ---")
    rf_model = RandomForestClassifier(
        n_estimators=100,
        max_depth=20,
        min_samples_split=20,
        min_samples_leaf=10,
        random_state=42,
        n_jobs=1,  # Single thread to avoid memory issues
        class_weight='balanced'
    )
    rf_model.fit(X_train, y_train)
    print("Random Forest trained (100 estimators, max_depth=20)")
    
    # === Decision Tree ===
    print("\n--- Training Decision Tree ---")
    dt_model = DecisionTreeClassifier(
        max_depth=18,
        min_samples_split=30,
        min_samples_leaf=15,
        random_state=42,
        class_weight='balanced'
    )
    dt_model.fit(X_train, y_train)
    print("Decision Tree trained (max_depth=18)")
    
    return rf_model, dt_model, X_test, y_test


def evaluate_models(rf_model, dt_model, X_test, y_test, feature_names):
    """Evaluate and save model metrics."""
    
    print("\n" + "=" * 70)
    print("MODEL EVALUATION")
    print("=" * 70)
    
    # Predictions
    rf_preds = rf_model.predict(X_test)
    dt_preds = dt_model.predict(X_test)
    
    # Label names for display
    label_names = {0: 'Benign', 1: 'Social', 2: 'Malware'}
    
    # Random Forest metrics
    print("\n--- Random Forest ---")
    print(classification_report(y_test, rf_preds, target_names=[label_names[i] for i in sorted(label_names.keys())]))
    
    rf_accuracy = accuracy_score(y_test, rf_preds)
    rf_precision = precision_score(y_test, rf_preds, average='weighted')
    rf_recall = recall_score(y_test, rf_preds, average='weighted')
    rf_f1 = f1_score(y_test, rf_preds, average='weighted')
    
    print(f"Accuracy:  {rf_accuracy*100:.2f}%")
    print(f"Precision: {rf_precision*100:.2f}%")
    print(f"Recall:    {rf_recall*100:.2f}%")
    print(f"F1 Score: {rf_f1*100:.2f}%")
    
    # Decision Tree metrics
    print("\n--- Decision Tree ---")
    print(classification_report(y_test, dt_preds, target_names=[label_names[i] for i in sorted(label_names.keys())]))
    
    dt_accuracy = accuracy_score(y_test, dt_preds)
    dt_precision = precision_score(y_test, dt_preds, average='weighted')
    dt_recall = recall_score(y_test, dt_preds, average='weighted')
    dt_f1 = f1_score(y_test, dt_preds, average='weighted')
    
    print(f"Accuracy:  {dt_accuracy*100:.2f}%")
    print(f"Precision: {dt_precision*100:.2f}%")
    print(f"Recall:    {dt_recall*100:.2f}%")
    print(f"F1 Score: {dt_f1*100:.2f}%")
    
    # Feature importance
    print("\n--- Top 15 Feature Importances (Random Forest) ---")
    importances = rf_model.feature_importances_
    indices = np.argsort(importances)[::-1]
    for i in range(min(15, len(feature_names))):
        idx = indices[i]
        print(f"  {feature_names[idx]:<35} {importances[idx]:.4f}")
    
    # Build metrics dictionary
    metrics = {
        'random_forest': {
            'accuracy': float(rf_accuracy),
            'precision': float(rf_precision),
            'recall': float(rf_recall),
            'f1_score': float(rf_f1)
        },
        'decision_tree': {
            'accuracy': float(dt_accuracy),
            'precision': float(dt_precision),
            'recall': float(dt_recall),
            'f1_score': float(dt_f1)
        },
        'feature_importance': {
            feature_names[idx]: float(importances[idx]) 
            for idx in range(len(feature_names))
        },
        'training_info': {
            'total_samples': 520952,
            'num_classes': 3,
            'label_mapping': {str(k): v for k, v in LABEL_MAP.items()}
        }
    }
    
    return metrics


def save_models(rf_model, dt_model, metrics, feature_names):
    """Save trained models and metrics."""
    
    models_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'app', 'ml_models'))
    os.makedirs(models_dir, exist_ok=True)
    
    print("\n" + "=" * 70)
    print("SAVING MODELS")
    print("=" * 70)
    
    # Save models
    rf_path = os.path.join(models_dir, 'random_forest.joblib')
    dt_path = os.path.join(models_dir, 'decision_tree.joblib')
    
    print(f"\nSaving Random Forest to: {rf_path}")
    joblib.dump(rf_model, rf_path)
    
    print(f"Saving Decision Tree to: {dt_path}")
    joblib.dump(dt_model, dt_path)
    
    # Save metrics
    metrics_path = os.path.join(models_dir, 'metrics.json')
    with open(metrics_path, 'w') as f:
        json.dump(metrics, f, indent=4)
    print(f"Saving metrics to: {metrics_path}")
    
    # Save feature order for inference
    features_path = os.path.join(models_dir, 'feature_order.json')
    with open(features_path, 'w') as f:
        json.dump(feature_names, f, indent=4)
    print(f"Saving feature order to: {features_path}")
    
    print("\nModels saved successfully!")


def main():
    """Main training pipeline."""
    
    # Load data
    csv_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'dataset', 'final_dataset.csv'))
    X, y, feature_names = load_and_prepare_data(csv_path)
    
    # Train models
    rf_model, dt_model, X_test, y_test = train_models(X, y, feature_names)
    
    # Evaluate
    metrics = evaluate_models(rf_model, dt_model, X_test, y_test, feature_names)
    
    # Save
    save_models(rf_model, dt_model, metrics, feature_names)
    
    print("\n" + "=" * 70)
    print("TRAINING COMPLETE!")
    print("=" * 70)


if __name__ == "__main__":
    main()