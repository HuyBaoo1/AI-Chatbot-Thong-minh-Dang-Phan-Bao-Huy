"""RAG evaluator using RAGAS metrics."""
import json
from pathlib import Path
from typing import Any

try:
    from ragas import evaluate
    from ragas.metrics import (
        faithfulness,
        answer_relevancy,
        context_precision,
        context_recall,
    )

    HAS_RAGAS = True
except ImportError:
    HAS_RAGAS = False

from src.evaluation.config import EVAL_METRICS


class RAGEvaluator:
    def __init__(self, dataset_path: str | Path):
        self.dataset_path = Path(dataset_path)
        self.results: list[dict[str, Any]] = []

    def load_dataset(self) -> list[dict[str, Any]]:
        """Load dataset from JSONL file."""
        if not self.dataset_path.exists():
            raise FileNotFoundError(f"Dataset not found: {self.dataset_path}")

        records = []
        with open(self.dataset_path) as f:
            for line in f:
                line = line.strip()
                if line:
                    records.append(json.loads(line))
        return records

    def run_evaluation(self, records: list[dict[str, Any]]) -> dict[str, Any]:
        """Run RAGAS evaluation on dataset."""
        if not HAS_RAGAS:
            return self._run_lightweight_evaluation(records)

        dataset = self._build_ragas_dataset(records)
        metrics = self._get_metrics()

        result = evaluate(dataset, metrics=metrics)
        return result

    def _run_lightweight_evaluation(self, records: list[dict[str, Any]]) -> dict[str, Any]:
        """Fallback evaluation without RAGAS - uses embedding similarity."""
        from src.integrations.embedding_client import get_embeddings_client

        embeddings = get_embeddings_client()
        results = []

        for record in records:
            question = record["question"]
            ground_truth = record.get("ground_truth", "")
            retrieved_contexts = record.get("retrieved_contexts", [])
            generated_answer = record.get("answer", "")

            q_embedding = embeddings.embed_query(question)
            gt_embedding = embeddings.embed_query(ground_truth)

            retrieval_score = self._compute_retrieval_score(
                q_embedding, retrieved_contexts, embeddings
            )
            answer_score = self._compute_answer_similarity(
                gt_embedding, generated_answer, embeddings
            )

            results.append({
                "question": question,
                "retrieval_score": retrieval_score,
                "answer_score": answer_score,
                "combined_score": (retrieval_score + answer_score) / 2,
            })

        avg_scores = {
            "retrieval_score": sum(r["retrieval_score"] for r in results) / len(results),
            "answer_score": sum(r["answer_score"] for r in results) / len(results),
            "combined_score": sum(r["combined_score"] for r in results) / len(results),
        }

        return {"metrics": avg_scores, "per_record": results}

    def _compute_retrieval_score(
        self, query_embedding: list[float], contexts: list[str], embeddings
    ) -> float:
        """Compute retrieval score using embedding similarity."""
        if not contexts:
            return 0.0

        scores = []
        for ctx in contexts:
            ctx_embedding = embeddings.embed_query(ctx)
            sim = self._cosine_similarity(query_embedding, ctx_embedding)
            scores.append(sim)

        return sum(scores) / len(scores) if scores else 0.0

    def _compute_answer_similarity(
        self, ground_truth_embedding: list[float], answer: str, embeddings
    ) -> float:
        """Compute answer similarity to ground truth."""
        if not answer:
            return 0.0

        answer_embedding = embeddings.embed_query(answer)
        return self._cosine_similarity(ground_truth_embedding, answer_embedding)

    def _cosine_similarity(self, a: list[float], b: list[float]) -> float:
        """Compute cosine similarity between two vectors."""
        dot = sum(x * y for x, y in zip(a, b))
        norm_a = sum(x * x for x in a) ** 0.5
        norm_b = sum(y * y for y in b) ** 0.5
        if norm_a == 0 or norm_b == 0:
            return 0.0
        return dot / (norm_a * norm_b)

    def _build_ragas_dataset(self, records: list[dict[str, Any]]):
        """Convert records to RAGAS dataset format."""
        from ragas.dataset import Dataset

        return Dataset.from_records(records)

    def _get_metrics(self):
        """Get RAGAS metrics."""
        if not HAS_RAGAS:
            return []

        return [
            faithfulness,
            answer_relevancy,
            context_precision,
            context_recall,
        ]

    def save_results(self, results: dict[str, Any], output_path: Path):
        """Save evaluation results to JSON."""
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, "w") as f:
            json.dump(results, f, indent=2, ensure_ascii=False)