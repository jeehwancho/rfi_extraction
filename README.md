# Bedrock RFI Extractor

Extracts structured data (RFI number, title, question, answer) from construction RFI text using Amazon Bedrock Nova Lite.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install boto3
```

Requires AWS credentials configured with access to `amazon.nova-lite-v1:0` in `us-east-1`.

## Usage

```bash
python3 main.py <path_to_json> [use_batch=true]
```

### Input format

JSON file with a `success` array of RFI text strings:

```json
{
  "success": ["RFI text 1...", "RFI text 2..."],
  "errors": [null, null]
}
```

### Individual mode (default)

```bash
python3 main.py output.json
```

Makes one Bedrock call per RFI. Results written to `results_from_no_batch`.

### Batch mode

```bash
python3 main.py output.json use_batch=true
```

Merges RFIs (separated by `===RFI_SEPARATOR===`) into chunks under 5000 chars each, making fewer API calls. Results written to `results_from_batch`.

### Output

Results and token usage are written back to the same JSON file:

```json
{
  "success": [...],
  "results_from_batch": [
    {"rfi_number": "100", "title": "...", "question": "...", "answer": "...", "inputTokens": 1234, "outputTokens": 148, "totalTokens": 1382}
  ],
  "inputTokensBatch": 1234,
  "outputTokensBatch": 148,
  "totalTokensBatch": 1382
}
```

### Generate CSV

```bash
python3 generate_csv.py output.json
```

Reads `success` and `results_from_batch` from the JSON file and writes a CSV (same path, `.csv` extension) with columns: `text`, `rfi_number`, `title`, `question`, `answer`.
