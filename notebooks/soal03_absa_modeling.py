import re
import json
import warnings
import numpy as np
import pandas as pd
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    accuracy_score,
    precision_recall_fscore_support
)
import joblib

warnings.filterwarnings('ignore')

# â”€â”€ Path Setup â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
BASE_DIR    = Path(__file__).resolve().parent.parent
TAGGED_PATH = BASE_DIR / 'data' / 'processed' / 'reviews_tagged.csv'
OUTPUT_DIR  = BASE_DIR / 'notebooks'
MODEL_PATH  = BASE_DIR / 'models' / 'absa_model.joblib'

def load_and_prepare_data(csv_path):
    print("â”€â”€ [1] LOADING AND PREPARING DATA â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€")
    df = pd.read_csv(csv_path)
    print(f"Total reviews in tagged CSV: {len(df)}")
    
    # Parse Aspek_Relevan from JSON string to list
    df['Aspek_List'] = df['Aspek_Relevan'].apply(
        lambda x: json.loads(x) if isinstance(x, str) else []
    )
    
    # Explode aspects
    df_exploded = df.explode('Aspek_List')
    
    # Remove rows where aspect is empty or NaN
    df_exploded = df_exploded.dropna(subset=['Aspek_List'])
    df_exploded = df_exploded[df_exploded['Aspek_List'] != '']
    
    # Filter valid sentiments
    df_exploded = df_exploded[df_exploded['Sentimen'].isin(['positif', 'negatif', 'netral'])]
    
    print(f"Total exploded ABSA records: {len(df_exploded)}")
    print(f"Sentiment distribution:\n{df_exploded['Sentimen'].value_counts()}")
    print(f"Aspect distribution:\n{df_exploded['Aspek_List'].value_counts()}")
    
    # Keep only relevant columns
    data = df_exploded[['Teks_Bersih', 'Aspek_List', 'Sentimen']].rename(
        columns={'Aspek_List': 'Aspek', 'Teks_Bersih': 'Text'}
    )
    return data

def main():
    print("=================================================================")
    print("  SOAL 03 â€” Aspect-Based Sentiment Analysis (ABSA) & Evaluation")
    print("=================================================================")
    
    # 1. Load Data
    data = load_and_prepare_data(TAGGED_PATH)
    
    # 2. Split Data
    print("\nâ”€â”€ [2] TRAIN-TEST SPLIT â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€")
    # Stratified split to maintain class ratios
    X = data[['Text', 'Aspek']]
    y = data['Sentimen']
    
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, 
        test_size=0.2, 
        random_state=42, 
        stratify=y
    )
    
    print(f"Training set size : {len(X_train)} ({len(X_train)/len(data)*100:.1f}%)")
    print(f"Test set size     : {len(X_test)} ({len(X_test)/len(data)*100:.1f}%)")
    print(f"Training distribution:\n{y_train.value_counts(normalize=True)}")
    print(f"Test distribution:\n{y_test.value_counts(normalize=True)}")
    
    # 3. Build Classifier Pipeline
    print("\nâ”€â”€ [3] TRAINING MODEL ABSA PIPELINE â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€")
    
    # Column Transformer for features
    preprocessor = ColumnTransformer(
        transformers=[
            ('text_tfidf', TfidfVectorizer(
                max_features=8000, 
                ngram_range=(1, 2),
                sublinear_tf=True
            ), 'Text'),
            ('aspect_ohe', OneHotEncoder(handle_unknown='ignore'), ['Aspek'])
        ]
    )
    
    # We use Logistic Regression with class_weight='balanced' as baseline
    pipeline = Pipeline(steps=[
        ('preprocessor', preprocessor),
        ('classifier', LogisticRegression(
            class_weight='balanced', 
            C=1.0, 
            max_iter=1000, 
            random_state=42
        ))
    ])
    
    print("Fitting model baseline (TF-IDF + Stratified balanced Logistic Regression)...")
    pipeline.fit(X_train, y_train)
    print("Model training completed successfully.")
    
    # 4. Evaluation
    print("\nâ”€â”€ [4] QUANTITATIVE EVALUATION â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€")
    y_pred = pipeline.predict(X_test)
    
    # Print metrics
    print(classification_report(y_test, y_pred))
    
    acc = accuracy_score(y_test, y_pred)
    prec_mac, rec_mac, f1_mac, _ = precision_recall_fscore_support(y_test, y_pred, average='macro')
    prec_wei, rec_wei, f1_wei, _ = precision_recall_fscore_support(y_test, y_pred, average='weighted')
    
    print(f"Accuracy Score  : {acc:.4f}")
    print(f"Macro F1-Score  : {f1_mac:.4f} (Precision: {prec_mac:.4f}, Recall: {rec_mac:.4f})")
    print(f"Weighted F1-Score: {f1_wei:.4f} (Precision: {prec_wei:.4f}, Recall: {rec_wei:.4f})")
    
    # Save confusion matrix plot
    print("\nâ”€â”€ [4B] GENERATING CONFUSION MATRIX PLOT â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€")
    cm = confusion_matrix(y_test, y_pred, labels=['positif', 'negatif', 'netral'])
    
    plt.figure(figsize=(7, 6))
    sns.heatmap(
        cm, annot=True, fmt='d', cmap='Blues', 
        xticklabels=['positif', 'negatif', 'netral'],
        yticklabels=['positif', 'negatif', 'netral']
    )
    plt.title('Confusion Matrix ABSA Baseline (Logistic Regression)')
    plt.ylabel('Actual Label')
    plt.xlabel('Predicted Label')
    plt.tight_layout()
    
    cm_path = OUTPUT_DIR / 'fig6_confusion_matrix.png'
    plt.savefig(cm_path, dpi=150)
    plt.close()
    print(f"Confusion matrix saved as {cm_path}")
    
    # 5. Save Model and Evaluation Metrics
    print("\n-- [5] SAVING MODEL PIPELINE AND EVALUATION METRICS ------------------")
    joblib.dump(pipeline, MODEL_PATH)
    print(f"Saved ABSA model pipeline to: {MODEL_PATH}")
    
    # Save evaluation metrics JSON
    metrics_data = {
        "accuracy": acc,
        "macro_f1": f1_mac,
        "classification_report": classification_report(y_test, y_pred, output_dict=True)
    }
    eval_json_path = BASE_DIR / "data" / "processed" / "absa_evaluation.json"
    eval_json_path.parent.mkdir(parents=True, exist_ok=True)
    with open(eval_json_path, "w", encoding="utf-8") as f:
        json.dump(metrics_data, f, ensure_ascii=False, indent=2)
    print(f"Saved ABSA evaluation metrics to: {eval_json_path}")

    
    # 6. Error Analysis (Identify 5 examples where prediction is incorrect)
    print("\n-- [6] ERROR ANALYSIS (5 EXAMPLES) ------------------------------")
    # Make a temporary dataframe of test predictions
    test_results = X_test.copy()
    test_results['Actual'] = y_test
    test_results['Predicted'] = y_pred
    
    errors = test_results[test_results['Actual'] != test_results['Predicted']]
    print(f"Total error samples in test set: {len(errors)}")
    
    # Stratified or randomized sampling of 5 errors
    sample_errors = errors.sample(min(5, len(errors)), random_state=42)
    
    for idx, (original_idx, row) in enumerate(sample_errors.iterrows(), 1):
        print(f"\nError Example #{idx}:")
        safe_text = str(row['Text']).encode('cp1252', 'replace').decode('cp1252')
        print(f"  Review Text: \"{safe_text}\"")
        print(f"  Aspect     : {row['Aspek']}")
        print(f"  Actual     : {row['Actual'].upper()}")
        print(f"  Predicted  : {row['Predicted'].upper()}")

if __name__ == '__main__':
    main()

