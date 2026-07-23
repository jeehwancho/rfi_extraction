import os
from dotenv import load_dotenv

load_dotenv()

AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
BEDROCK_MODEL_ID = os.getenv("BEDROCK_MODEL_ID", "amazon.nova-lite-v1:0")
MAX_BATCH_CHARS = int(os.getenv("MAX_BATCH_CHARS", "5000"))

PROMPT = "Output JSON: {rfi_number (alphanumeric, no prefix), title, question, answer}. Null if absent. Preserve original text exactly, including any grammatical errors. Nothing else."
BATCH_PROMPT = """Multiple RFI documents are separated by ===RFI_SEPARATOR===. Output only a valid JSON array with one object per document: {"rfi_number": string|null, "title": string|null, "question": string|null, "answer": string|null}. Copy field values verbatim without correcting, rewriting, or inferring; remove only explicit structural labels immediately preceding a value (e.g., "RFI #", "Name", "Question", "Response"), preserve identifier prefixes, exclude metadata and suggestions, join visually wrapped lines, and use null if absent."""
