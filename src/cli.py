import sys
import json
from src.processing import process_batch, process_individual
from src.csv_export import generate_csv


def main():
    if len(sys.argv) < 2:
        print("Usage: python3 main.py path_to_output.json [use_batch=true]")
        sys.exit(1)

    file_path = sys.argv[1]
    use_batch = len(sys.argv) >= 3 and sys.argv[2].lower() == "use_batch=true"

    with open(file_path) as f:
        data = json.load(f)

    texts = data["success"]

    if use_batch:
        results, usage_totals = process_batch(texts)
        data["results_from_batch"] = results
        data["inputTokensBatch"] = usage_totals["inputTokens"]
        data["outputTokensBatch"] = usage_totals["outputTokens"]
        data["totalTokensBatch"] = usage_totals["totalTokens"]
        data["totalLatency_msBatch"] = usage_totals["totalLatency_ms"]
    else:
        results, usage_totals = process_individual(texts)
        data["results_from_no_batch"] = results
        data["inputTokensNonBatch"] = usage_totals["inputTokens"]
        data["outputTokensNonBatch"] = usage_totals["outputTokens"]
        data["totalTokensNonBatch"] = usage_totals["totalTokens"]
        data["totalLatency_msNonBatch"] = usage_totals["totalLatency_ms"]

    with open(file_path, "w") as f:
        json.dump(data, f, indent=2)

    print(f"\nDone. Wrote {len(results)} results to {file_path}")
    print(f"Total latency: {usage_totals['totalLatency_ms']}ms")

    generate_csv(file_path)
