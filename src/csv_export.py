import sys
import csv
import json


def generate_csv(file_path):
    with open(file_path) as f:
        data = json.load(f)

    texts = data["success"]
    results = data["results_from_batch"]
    file_names = data["file_names"]

    csv_path = file_path.rsplit(".", 1)[0] + ".csv"

    with open(csv_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["file_name", "text", "rfi_number", "title", "question", "answer"])
        for file_name, text, result in zip(file_names, texts, results):
            writer.writerow([
                file_name,
                text,
                result.get("rfi_number"),
                result.get("title"),
                result.get("question"),
                result.get("answer"),
            ])

    print(f"Wrote {len(results)} rows to {csv_path}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 -m src.csv_export path_to_output.json")
        sys.exit(1)
    generate_csv(sys.argv[1])
