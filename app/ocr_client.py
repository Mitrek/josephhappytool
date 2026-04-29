import base64
import json
import os
import re

from openai import OpenAI
from PIL import Image

from app.models import ExtractedFields


class OCRError(Exception):
    pass


_SYSTEM_PROMPT = (
    "You are a financial receipt data extractor. "
    "Extract the requested fields from the receipt image. "
    "Respond ONLY with a valid JSON object. No explanation, no markdown, no code fences."
)

_USER_PROMPT = """\
Extract the following fields from this Brazilian payment receipt image:

1. "amount": the total charged amount as a decimal number (e.g. 149.90).
   Use period as decimal separator. No currency symbol.
2. "date": the transaction date in YYYY-MM-DD format.
3. "card_last4": the last 4 digits of the card number as a string (e.g. "1234").
4. "transaction_number": the NSU, authorization code, or transaction number as a string.

If a field is not visible or unclear, use null.

Respond with exactly this structure:
{
  "amount": <number or null>,
  "date": "<YYYY-MM-DD string or null>",
  "card_last4": "<4-digit string or null>",
  "transaction_number": "<string or null>"
}"""

_MAX_WIDTH = 1024
_client: OpenAI | None = None


def _get_client() -> OpenAI:
    global _client
    if _client is None:
        api_key = os.environ.get("OPENAI_API_KEY")
        if not api_key:
            raise OCRError("OPENAI_API_KEY environment variable is not set.")
        _client = OpenAI(api_key=api_key)
    return _client


def _encode_image(path: str) -> str:
    img = Image.open(path)
    if img.width > _MAX_WIDTH:
        ratio = _MAX_WIDTH / img.width
        img = img.resize((int(img.width * ratio), int(img.height * ratio)), Image.LANCZOS)

    import io
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode("utf-8")


def _strip_fences(text: str) -> str:
    return re.sub(r"```(?:json)?", "", text).strip().rstrip("`").strip()


def extract_receipt_fields(image_path: str) -> ExtractedFields:
    try:
        b64 = _encode_image(image_path)
    except Exception as e:
        raise OCRError(f"Cannot open image: {e}") from e

    try:
        client = _get_client()
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            max_tokens=300,
            temperature=0,
            messages=[
                {"role": "system", "content": _SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": _USER_PROMPT},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/png;base64,{b64}",
                                "detail": "high",
                            },
                        },
                    ],
                },
            ],
        )
    except Exception as e:
        raise OCRError(f"OpenAI API error: {e}") from e

    raw = response.choices[0].message.content or ""
    raw_clean = _strip_fences(raw)

    try:
        data = json.loads(raw_clean)
    except json.JSONDecodeError as e:
        raise OCRError(f"Could not parse API response as JSON: {e}\nRaw: {raw}") from e

    return ExtractedFields(
        amount=float(data["amount"]) if data.get("amount") is not None else None,
        date=data.get("date"),
        card_last4=str(data["card_last4"]) if data.get("card_last4") is not None else None,
        transaction_number=str(data["transaction_number"]) if data.get("transaction_number") is not None else None,
        raw_response=raw,
    )
