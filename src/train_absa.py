"""
src/train_absa.py
Script pelatihan model Aspect-Based Sentiment Analysis (ABSA).
Membaca data teranotasi, melatih pipeline TF-IDF + Logistic Regression,
dan menyimpan model serta laporan evaluasi.
"""
import json
import warnings
import pandas as pd
from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_recall_fscore_support, classification_report
import joblib

warnings.filterwarnings('ignore')

BASE_DIR    = Path(__file__).resolve().parent.parent
TAGGED_PATH = BASE_DIR / 'data' / 'processed' / 'reviews_tagged.csv'
MODEL_PATH  = BASE_DIR / 'models' / 'absa_model.joblib'
EVAL_PATH   = BASE_DIR / 'data' / 'processed' / 'absa_evaluation.json'

def train_absa_model():
    print("--- [1] Loading Data ---")
    if not TAGGED_PATH.exists():
        raise FileNotFoundError(f"Tagged reviews not found at {TAGGED_PATH}")
    
    df = pd.read_csv(TAGGED_PATH)
    
    # Parse Aspek_Relevan from JSON string to list
    df['Aspek_List'] = df['Aspek_Relevan'].apply(
        lambda x: json.loads(x) if isinstance(x, str) else []
    )
    
    # Explode aspects
    df_exploded = df.explode('Aspek_List')
    df_exploded = df_exploded.dropna(subset=['Aspek_List'])
    df_exploded = df_exploded[df_exploded['Aspek_List'] != '']
    df_exploded = df_exploded[df_exploded['Sentimen'].isin(['positif', 'negatif', 'netral'])]
    
    data = df_exploded[['Teks_Bersih', 'Aspek_List', 'Sentimen']].rename(
        columns={'Aspek_List': 'Aspek', 'Teks_Bersih': 'Text'}
    )
    
    print(f"Total records for training: {len(data)}")
    
    print("--- [2] Train-Test Split ---")
    X = data[['Text', 'Aspek']]
    y = data['Sentimen']
    
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    print("--- [3] Building Pipeline & Fitting ---")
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
    
    pipeline = Pipeline(steps=[
        ('preprocessor', preprocessor),
        ('classifier', LogisticRegression(
            class_weight='balanced', 
            C=1.0, 
            max_iter=1000, 
            random_state=42
        ))
    ])
    
    pipeline.fit(X_train, y_train)
    
    print("--- [4] Evaluating Model ---")
    y_pred = pipeline.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    prec_mac, rec_mac, f1_mac, _ = precision_recall_fscore_support(y_test, y_pred, average='macro')
    
    print(classification_report(y_test, y_pred))
    print(f"Accuracy: {acc:.4f} | Macro F1: {f1_mac:.4f}")
    
    print("--- [5] Saving Model & Metrics ---")
    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(pipeline, MODEL_PATH)
    print(f"Saved ABSA model to: {MODEL_PATH}")
    
    metrics_data = {
        "accuracy": acc,
        "macro_f1": f1_mac,
        "classification_report": classification_report(y_test, y_pred, output_dict=True)
    }
    EVAL_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(EVAL_PATH, "w", encoding="utf-8") as f:
        json.dump(metrics_data, f, ensure_ascii=False, indent=2)
    print(f"Saved ABSA metrics to: {EVAL_PATH}")

if __name__ == '__main__':
    train_absa_model()
