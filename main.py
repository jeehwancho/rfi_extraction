import sys
import json
import boto3

PROMPT = "Output JSON: {rfi_number (alphanumeric, no prefix), title, question, answer}. Null if absent. Preserve original text exactly, including any grammatical errors. Nothing else."
BATCH_PROMPT = "Multiple RFI documents separated by ===RFI_SEPARATOR===. For each, output a JSON array of objects: {rfi_number (alphanumeric, no prefix), title, question, answer}. Null if absent. Preserve original text exactly, including any grammatical errors. Nothing else."

MAX_BATCH_CHARS = 5000

client = boto3.client("bedrock-runtime", region_name="us-east-1")


def strip_fences(text):
    if text.startswith("```"):
        text = "\n".join(text.split("\n")[1:])
    if text.endswith("```"):
        text = "\n".join(text.split("\n")[:-1])
    return text


def call_bedrock(system_prompt, user_text):
    response = client.invoke_model(
        modelId="amazon.nova-lite-v1:0",
        body=json.dumps({
            "system": [{"text": system_prompt}],
            "messages": [{"role": "user", "content": [{"text": user_text}]}],
        }),
    )
    return json.loads(response["body"].read())


def process_individual(texts):
    results = []
    total_input = 0
    total_output = 0
    total_tokens = 0
    for i, text in enumerate(texts):
        print(f"Processing RFI {i + 1}/{len(texts)}...")
        result = call_bedrock(PROMPT, text)
        usage = result["usage"]
        parsed = json.loads(strip_fences(result["output"]["message"]["content"][0]["text"]))
        parsed["inputTokens"] = usage["inputTokens"]
        parsed["outputTokens"] = usage["outputTokens"]
        parsed["totalTokens"] = usage["totalTokens"]
        total_input += usage["inputTokens"]
        total_output += usage["outputTokens"]
        total_tokens += usage["totalTokens"]
        results.append(parsed)
        print(json.dumps(parsed, indent=2))
    return results, {"inputTokens": total_input, "outputTokens": total_output, "totalTokens": total_tokens}


def process_batch(texts):
    results = []
    total_input = 0
    total_output = 0
    total_tokens = 0
    batch = []
    batch_len = 0
    sep = "\n===RFI_SEPARATOR===\n"

    for text in texts:
        added_len = len(text) + (len(sep) if batch else 0)
        if batch and batch_len + added_len > MAX_BATCH_CHARS:
            items, usage = _flush_batch(batch)
            results.extend(items)
            total_input += usage["inputTokens"]
            total_output += usage["outputTokens"]
            total_tokens += usage["totalTokens"]
            batch = []
            batch_len = 0
        batch.append(text)
        batch_len += added_len

    if batch:
        items, usage = _flush_batch(batch)
        results.extend(items)
        total_input += usage["inputTokens"]
        total_output += usage["outputTokens"]
        total_tokens += usage["totalTokens"]

    return results, {"inputTokens": total_input, "outputTokens": total_output, "totalTokens": total_tokens}


def _flush_batch(batch):
    sep = "\n===RFI_SEPARATOR===\n"
    merged = sep.join(batch)
    print(f"Batch processing {len(batch)} RFIs ({len(merged)} chars)...")
    result = call_bedrock(BATCH_PROMPT, merged)
    usage = result["usage"]
    raw = strip_fences(result["output"]["message"]["content"][0]["text"]).strip()
    # Model may return concatenated objects instead of an array; parse iteratively
    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError:
        # Try wrapping in array brackets after removing any separating text
        import re
        # Find all top-level JSON objects by matching balanced braces
        objects = re.findall(r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}', raw)
        parsed = [json.loads(obj) for obj in objects]
    if not isinstance(parsed, list):
        parsed = [parsed]
    for item in parsed:
        item["inputTokens"] = usage["inputTokens"]
        item["outputTokens"] = usage["outputTokens"]
        item["totalTokens"] = usage["totalTokens"]
    print(json.dumps(parsed, indent=2))
    return parsed, {"inputTokens": usage["inputTokens"], "outputTokens": usage["outputTokens"], "totalTokens": usage["totalTokens"]}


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
else:
    results, usage_totals = process_individual(texts)
    data["results_from_no_batch"] = results
    data["inputTokensNonBatch"] = usage_totals["inputTokens"]
    data["outputTokensNonBatch"] = usage_totals["outputTokens"]
    data["totalTokensNonBatch"] = usage_totals["totalTokens"]

with open(file_path, "w") as f:
    json.dump(data, f, indent=2)

print(f"\nDone. Wrote {len(results)} results to {file_path}")

# Generate CSV
import subprocess
import os
subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), "generate_csv.py"), file_path])
