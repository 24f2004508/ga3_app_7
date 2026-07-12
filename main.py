import os
import json
import requests

from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

AIPIPE_TOKEN = os.environ["eyJhbGciOiJIUzI1NiJ9.eyJlbWFpbCI6IjI0ZjIwMDQ1MDhAZHMuc3R1ZHkuaWl0bS5hYy5pbiIsImlhdCI6MTc4Mzg2NTY0MSwiaXNzIjoiaHR0cHM6Ly9haXBpcGUub3JnIiwiYXVkIjoiYWlwaXBlLWFwaSIsImV4cCI6MTc4NDQ3MDQ0MX0.nOCliySVFiJc-IeUvStBrzxjItrHEHfLt1g6zupySDY"]

SYSTEM_PROMPT = """
Extract invoice information.

Return ONLY valid JSON.

The JSON MUST exactly match the supplied JSON Schema.

Rules:
- vendor exactly as written
- currency as ISO4217
- total_amount integer
- invoice_date YYYY-MM-DD
- due_in_days integer
- is_paid boolean
- priority one of low normal high urgent
- contact_email lowercase
- line_items preserve order
- item_count equals number of line_items
"""

class InvoiceRequest(BaseModel):
    document_id: str
    text: str
    schema: dict


@app.post("/extract")
def extract(req: InvoiceRequest):

    payload = {
        "model": "openai/gpt-4.1-nano",
        "messages": [
            {
                "role": "system",
                "content": SYSTEM_PROMPT,
            },
            {
                "role": "user",
                "content": req.text,
            },
        ],
        "response_format": {
            "type": "json_schema",
            "json_schema": {
                "name": "invoice",
                "strict": True,
                "schema": req.schema,
            },
        },
    }

    response = requests.post(
        "https://aipipe.org/openrouter/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {AIPIPE_TOKEN}",
            "Content-Type": "application/json",
        },
        json=payload,
        timeout=120,
    )

    response.raise_for_status()

    result = response.json()

    return json.loads(
        result["choices"][0]["message"]["content"]
    )