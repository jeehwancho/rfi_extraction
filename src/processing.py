import json
import re
from src.config import PROMPT, BATCH_PROMPT, MAX_BATCH_CHARS
from src.client import call_bedrock, strip_fences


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
    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError:
        objects = re.findall(r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}', raw)
        parsed = [json.loads(obj) for obj in objects]
    if not isinstance(parsed, list):
        parsed = [parsed]
    # Flatten nested arrays (model may return [[{...}, ...]])
    while parsed and isinstance(parsed[0], list):
        parsed = [item for sublist in parsed for item in sublist]
    for item in parsed:
        item["inputTokens"] = usage["inputTokens"]
        item["outputTokens"] = usage["outputTokens"]
        item["totalTokens"] = usage["totalTokens"]
    print(json.dumps(parsed, indent=2))
    return parsed, {"inputTokens": usage["inputTokens"], "outputTokens": usage["outputTokens"], "totalTokens": usage["totalTokens"]}
