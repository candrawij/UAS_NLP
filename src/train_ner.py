"""
src/train_ner.py
Script pelatihan dan evaluasi model Named Entity Recognition (NER).
Membaca dataset BIO, melakukan evaluasi RuleBasedNER, melakukan analisis error,
dan menyimpan model serta berkas evaluasi JSON.
"""
import sys
import json
import warnings
from pathlib import Path
from collections import Counter, defaultdict

warnings.filterwarnings('ignore')

BASE_DIR = Path(__file__).resolve().parent.parent
TSV_PATH = BASE_DIR / 'data' / 'ner' / 'ner_dataset.tsv'
MODEL_PATH = BASE_DIR / 'models' / 'ner_model.joblib'
EVAL_PATH = BASE_DIR / 'data' / 'ner' / 'ner_evaluation.json'

sys.path.insert(0, str(BASE_DIR / 'src'))
from ner_entity_extractor import RuleBasedNER

def train_ner_model():
    print("--- [1] Loading and Parsing BIO Dataset ---")
    if not TSV_PATH.exists():
        raise FileNotFoundError(f"BIO Dataset not found at: {TSV_PATH}")
    
    sentences = RuleBasedNER._load_tsv(TSV_PATH)
    print(f"Total sentences: {len(sentences)}")
    
    all_tokens = [(tok, lbl) for sent in sentences for tok, lbl in sent]
    all_labels = [lbl for _, lbl in all_tokens]
    label_counts = Counter(all_labels)
    
    # Entity distribution
    entity_dist = {}
    for label in label_counts:
        if label != 'O' and '-' in label:
            etype = label.split('-')[1]
            entity_dist[etype] = entity_dist.get(etype, 0) + label_counts[label]
            
    print("--- [2] Initializing RuleBasedNER Model ---")
    ner = RuleBasedNER()
    print("Model initialized successfully.")
    
    print("--- [3] Evaluating NER Model ---")
    eval_results = ner.evaluate(TSV_PATH)
    
    print(f"Token Accuracy  : {eval_results['token_accuracy']:.4f}")
    print(f"Macro F1-Score  : {eval_results['macro_f1']:.4f}")
    
    print("\nMetrics per Label:")
    for label, m in sorted(eval_results['per_label'].items()):
        print(f"  {label:<10} | Precision: {m['precision']:.4f} | Recall: {m['recall']:.4f} | F1: {m['f1']:.4f} | Support: {m['support']}")
        
    print("--- [4] Performing Error Analysis ---")
    errors_found = []
    for sent in sentences:
        tokens    = [t for t, _ in sent]
        true_lbls = [l for _, l in sent]
        text      = ' '.join(tokens)
        pred_bio  = ner.predict_bio(text)
        pred_lbls = [l for _, l in pred_bio]

        min_len = min(len(true_lbls), len(pred_lbls))
        for i in range(min_len):
            if true_lbls[i] != pred_lbls[i]:
                errors_found.append({
                    'sentence': text,
                    'token':    tokens[i],
                    'true':     true_lbls[i],
                    'pred':     pred_lbls[i],
                    'context':  tokens[max(0, i-2): min(len(tokens), i+3)],
                })
        if len(errors_found) >= 20:
            break
            
    print(f"Sampled {len(errors_found)} error tokens for evaluation report.")

    print("--- [5] Saving Model and Metrics ---")
    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    ner.save(MODEL_PATH)
    print(f"Model saved to: {MODEL_PATH}")
    
    eval_output = {
        'model_type': 'RuleBasedNER',
        'method': 'Regex Pattern Matching',
        'dataset': {
            'file': 'data/ner/ner_dataset.tsv',
            'total_sentences': len(sentences),
            'total_tokens': eval_results['total_tokens'],
            'entity_distribution': entity_dist,
        },
        'metrics': {
            'token_accuracy': eval_results['token_accuracy'],
            'macro_precision': eval_results['macro_precision'],
            'macro_recall': eval_results['macro_recall'],
            'macro_f1': eval_results['macro_f1'],
            'per_label': eval_results['per_label'],
        },
        'error_analysis': {
            'total_errors_sampled': len(errors_found),
            'top_error_causes': [
                'Tokenisasi boundary tidak presisi (tanda baca melekat)',
                'Ambiguitas nama kota umum sebagai LOC',
                'PRICE multi-token tidak tertangkap penuh',
                'Overlap pattern antar entitas',
                'Regex tidak paham konteks kalimat',
            ],
        },
        'model_saved': str(MODEL_PATH),
    }
    
    EVAL_PATH.parent.mkdir(parents=True, exist_ok=True)
    EVAL_PATH.write_text(json.dumps(eval_output, ensure_ascii=False, indent=2), encoding='utf-8')
    print(f"Saved NER evaluation JSON to: {EVAL_PATH}")

if __name__ == '__main__':
    train_ner_model()
