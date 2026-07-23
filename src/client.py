import json
import time
import boto3
from src.config import AWS_REGION, BEDROCK_MODEL_ID

client = boto3.client("bedrock-runtime", region_name=AWS_REGION)


def strip_fences(text):
    if text.startswith("```"):
        text = "\n".join(text.split("\n")[1:])
    if text.endswith("```"):
        text = "\n".join(text.split("\n")[:-1])
    return text


def call_bedrock(system_prompt, user_text):
    start = time.time()
    response = client.invoke_model(
        modelId=BEDROCK_MODEL_ID,
        body=json.dumps({
            "system": [{"text": system_prompt}],
            "messages": [{"role": "user", "content": [{"text": user_text}]}],
        }),
    )
    latency_ms = round((time.time() - start) * 1000)
    result = json.loads(response["body"].read())
    result["latency_ms"] = latency_ms
    return result
