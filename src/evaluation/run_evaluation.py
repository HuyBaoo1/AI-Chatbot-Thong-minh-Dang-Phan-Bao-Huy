"""CLI entrypoint for RAG evaluation."""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.evaluation.rag_evaluator import RAGEvaluator
from src.evaluation.config import RESULTS_DIR


def main():
    parser = argparse.ArgumentParser(description="Run RAG evaluation")
    parser.add_argument(
        "--dataset",
        type=str,
        default="v1.jsonl",
        help="Dataset filename in datasets/ directory",
    )
    parser.add_argument(
        "--output",
        type=str,
        default=None,
        help="Output filename for results",
    )
    parser.add_argument(
        "--format",
        choices=["json", "summary"],
        default="summary",
        help="Output format",
    )

    args = parser.parse_args()

    dataset_path = Path(__file__).parent / "datasets" / args.dataset
    output_name = args.output or f"results_{args.dataset.replace('.jsonl', '')}.json"
    output_path = RESULTS_DIR / output_name

    print(f"Loading dataset: {dataset_path}")
    evaluator = RAGEvaluator(dataset_path)

    try:
        records = evaluator.load_dataset()
        print(f"Loaded {len(records)} records")
    except FileNotFoundError as e:
        print(f"Error: {e}")
        sys.exit(1)

    print("Running evaluation...")
    results = evaluator.run_evaluation(records)

    evaluator.save_results(results, output_path)
    print(f"Results saved to: {output_path}")

    if args.format == "summary":
        print("\n=== Evaluation Summary ===")
        if "metrics" in results:
            for key, value in results["metrics"].items():
                if isinstance(value, float):
                    print(f"  {key}: {value:.4f}")
                else:
                    print(f"  {key}: {value}")


if __name__ == "__main__":
    main()