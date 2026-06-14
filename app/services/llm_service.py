import time
import json

import google.generativeai as genai

from app.core.config import GEMINI_API_KEY

genai.configure(
    api_key=GEMINI_API_KEY
)

model = genai.GenerativeModel(
    "gemini-1.5-flash"
)


def call_gemini(prompt):

    for attempt in range(3):

        try:

            response = model.generate_content(
                prompt
            )

            return response.text

        except Exception:

            time.sleep(
                2 ** attempt
            )

    return None


def generate_summary(df):

    sample = df.to_dict(
        orient="records"
    )

    prompt = f"""
Return valid JSON only.

Transactions:

{sample}

Output:

{{
 "top_merchants":[],
 "anomaly_count":0,
 "narrative":"",
 "risk_level":"low"
}}
"""

    result = call_gemini(prompt)

    return result