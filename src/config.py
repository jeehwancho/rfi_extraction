import os
from dotenv import load_dotenv

load_dotenv()

AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
BEDROCK_MODEL_ID = os.getenv("BEDROCK_MODEL_ID", "amazon.nova-lite-v1:0")
MAX_BATCH_CHARS = int(os.getenv("MAX_BATCH_CHARS", "5000"))

PROMPT = "Output JSON: {rfi_number (alphanumeric, no prefix), title, question, answer}. Null if absent. Preserve original text exactly, including any grammatical errors. Nothing else."
BATCH_PROMPT = "Multiple RFI documents separated by ===RFI_SEPARATOR===. For each, output a JSON array of objects: {rfi_number (alphanumeric, no prefix), title, question, answer}. Null if absent. Preserve original text exactly, including any grammatical errors. Nothing else."
