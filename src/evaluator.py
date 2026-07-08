"""
Modul Evaluasi
===============
Evaluasi performa sistem retrieval menggunakan metrik:
  - Recall@K : berapa persen tempat relevan masuk top-K
  - NDCG@K   : kualitas ranking (tempat relevan harus di atas)
  - HR@K     : apakah minimal 1 tempat relevan masuk top-K

Mengikuti protokol evaluasi dari paper SAGCN (Liu et al., 2025).
"""

import json
import numpy as np
from pathlib import Path
from typing import Optional

# ── Path ──────────────────────────────────────────────────────────────────
BASE_DIR        = Path(__file__).resolve().parent.parent
GROUND_TRUTH_PATH = BASE_DIR / "evaluation" / "ground_truth.json"
RESULTS_PATH    = BASE_DIR / "evaluation" / "results.json"


# ─────────────────────────────────────────────────────────────────────────
# Metrik
# ─────────────────────────────────────────────────────────────────────────

def recall_at_k(retrieved: list[str], relevant: list[str], k: int) -> float:
    """
    Recall@K: proporsi item relevan yang berhasil di-retrieve di top-K.

    Recall@K = |retrieved_top_k ∩ relevant| / |relevant|
    """
    if not relevant:
        return 0.0
    top_k    = set(retrieved[:k])
    relevant_set = set(relevant)
    hits     = len(top_k & relevant_set)
    return hits / len(relevant_set)


def ndcg_at_k(retrieved: list[str], relevant: list[str], k: int) -> float:
    """
    NDCG@K: Normalized Discounted Cumulative Gain.

    Mengukur kualitas ranking — item relevan yang muncul di posisi
    atas mendapat skor lebih tinggi.
    """
    if not relevant:
        return 0.0
    relevant_set = set(relevant)
    top_k        = retrieved[:k]

    # DCG
    dcg = 0.0
    for i, item in enumerate(top_k):
        if item in relevant_set:
            dcg += 1.0 / np.log2(i + 2)  # +2 karena i mulai dari 0

    # Ideal DCG (semua relevant di posisi atas)
    n_relevant_in_k = min(len(relevant_set), k)
    idcg = sum(1.0 / np.log2(i + 2) for i in range(n_relevant_in_k))

    return dcg / idcg if idcg > 0 else 0.0


def hit_rate_at_k(retrieved: list[str], relevant: list[str], k: int) -> float:
    """
    HR@K (Hit Rate): 1 jika minimal 1 item relevan masuk top-K, else 0.
    """
    if not relevant:
        return 0.0
    top_k        = set(retrieved[:k])
    relevant_set = set(relevant)
    return 1.0 if (top_k & relevant_set) else 0.0


# ─────────────────────────────────────────────────────────────────────────
# Main Evaluation
# ─────────────────────────────────────────────────────────────────────────

def run_evaluation(
    ground_truth_path: Path = GROUND_TRUTH_PATH,
    results_path:      Path = RESULTS_PATH,
    k_values:          list = [10, 20],
    verbose:           bool = True,
) -> dict:
    """
    Jalankan evaluasi lengkap pada semua query di ground truth.

    Returns:
        Dict berisi metrik per K dan per query.
    """
    import sys
    sys.path.insert(0, str(BASE_DIR / "src"))
    from retriever import retrieve

    # ── Load ground truth ──────────────────────────────────────────────────
    with open(ground_truth_path, 'r', encoding='utf-8') as f:
        ground_truth = json.load(f)
    if verbose:
        print(f"[Eval] Loaded {len(ground_truth)} query ground truth")

    # ── Inisialisasi metrik ────────────────────────────────────────────────
    metrics_per_k = {k: {"recall": [], "ndcg": [], "hr": []} for k in k_values}
    detailed_results = []

    max_k = max(k_values)

    for gt in ground_truth:
        query_id     = gt['query_id']
        query        = gt['query']
        tempat_relevan = gt['tempat_relevan']

        if verbose:
            print(f"\n[Eval] Query {query_id}: {query[:60]}...")

        # Retrieve
        results = retrieve(query, k=max_k)
        retrieved_names = [r['nama_tempat'] for r in results]

        # Hitung metrik per K
        query_metrics = {"query_id": query_id, "query": query, "metrics": {}}
        for k in k_values:
            rec  = recall_at_k(retrieved_names, tempat_relevan, k)
            ndcg = ndcg_at_k(retrieved_names, tempat_relevan, k)
            hr   = hit_rate_at_k(retrieved_names, tempat_relevan, k)

            metrics_per_k[k]["recall"].append(rec)
            metrics_per_k[k]["ndcg"].append(ndcg)
            metrics_per_k[k]["hr"].append(hr)

            query_metrics["metrics"][f"K={k}"] = {
                "recall": round(rec, 4),
                "ndcg":   round(ndcg, 4),
                "hr":     round(hr, 4),
            }

        # Detail retrieved
        query_metrics["retrieved"] = retrieved_names[:10]
        query_metrics["relevant"]  = tempat_relevan
        detailed_results.append(query_metrics)

        if verbose:
            hits = [n for n in retrieved_names[:max_k] if n in tempat_relevan]
            print(f"   Relevan: {tempat_relevan}")
            print(f"   Hit     : {hits}")

    # ── Aggregate ────────────────────────────────────────────────────────
    aggregate = {}
    for k in k_values:
        aggregate[f"K={k}"] = {
            "Recall@K": round(float(np.mean(metrics_per_k[k]["recall"])), 4),
            "NDCG@K":   round(float(np.mean(metrics_per_k[k]["ndcg"])), 4),
            "HR@K":     round(float(np.mean(metrics_per_k[k]["hr"])), 4),
            "n_queries": len(ground_truth),
        }

    # ── Print summary ─────────────────────────────────────────────────────
    if verbose:
        print(f"\n{'='*55}")
        print("📊 HASIL EVALUASI")
        print(f"{'='*55}")
        print(f"{'Metrik':<15} {'@10':>10} {'@20':>10}")
        print(f"{'-'*35}")

        target = {"Recall@K": 0.40, "NDCG@K": 0.30, "HR@K": 0.60}
        for metric in ["Recall@K", "NDCG@K", "HR@K"]:
            vals = [aggregate.get(f"K={k}", {}).get(metric, 0) for k in k_values]
            status = "✅" if vals[0] >= target.get(metric, 0) else "❌"
            val_str = "  ".join(f"{v:.4f}" for v in vals)
            print(f"  {metric:<13} {val_str}  {status}")
        print(f"{'='*55}")
        print(f"Target: Recall@10 ≥ 0.40 | NDCG@10 ≥ 0.30 | HR@10 ≥ 0.60")

    # ── Simpan hasil ──────────────────────────────────────────────────────
    results_path.parent.mkdir(parents=True, exist_ok=True)
    output = {
        "aggregate":  aggregate,
        "per_query":  detailed_results,
    }
    with open(results_path, 'w', encoding='utf-8') as f:
        json.dump(output, f, ensure_ascii=False, indent=2)
    if verbose:
        print(f"\n✅ Hasil evaluasi disimpan ke: {results_path}")

    return output


# ─────────────────────────────────────────────────────────────────────────
# CLI Entry Point
# ─────────────────────────────────────────────────────────────────────────

if __name__ == '__main__':
    run_evaluation()
