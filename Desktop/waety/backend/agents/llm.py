"""IBM Granite LLM client via watsonx.ai with demo-mode fallback."""

from __future__ import annotations

import httpx

from backend.config import settings

SYSTEM_PROMPT = """You are a disaster preparedness assistant for flood-prone communities in India.
Provide clear, simple, actionable flood safety guidance.
Base your answers ONLY on the provided context from verified disaster management guidelines.
If the context does not contain enough information, say so and give general safety advice.
Never claim to be an official emergency service. Always remind users to follow local authorities during emergencies.
Respond in the language requested by the user (English, Hindi, or Gujarati)."""


class GraniteClient:
    def __init__(self) -> None:
        self._token: str | None = None

    async def _get_token(self) -> str:
        if self._token:
            return self._token

        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                "https://iam.cloud.ibm.com/identity/token",
                data={
                    "grant_type": "urn:ibm:params:oauth:grant-type:apikey",
                    "apikey": settings.watsonx_api_key,
                },
                headers={"Content-Type": "application/x-www-form-urlencoded"},
            )
            response.raise_for_status()
            self._token = response.json()["access_token"]
            return self._token

    async def generate(
        self,
        user_message: str,
        context: str,
        language: str = "English",
    ) -> str:
        if not settings.granite_enabled:
            return self._demo_response(user_message, context, language)

        prompt = (
            f"{SYSTEM_PROMPT}\n\n"
            f"Language: {language}\n\n"
            f"Context from knowledge base:\n{context}\n\n"
            f"User question: {user_message}\n\n"
            f"Provide a helpful, structured response:"
        )

        token = await self._get_token()
        url = (
            f"{settings.watsonx_url}/ml/v1/text/generation"
            f"?version=2023-05-29"
        )

        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(
                url,
                headers={
                    "Authorization": f"Bearer {token}",
                    "Content-Type": "application/json",
                },
                json={
                    "model_id": settings.watsonx_model,
                    "project_id": settings.watsonx_project_id,
                    "input": prompt,
                    "parameters": {
                        "decoding_method": "greedy",
                        "max_new_tokens": 800,
                        "temperature": 0.3,
                    },
                },
            )
            response.raise_for_status()
            data = response.json()
            results = data.get("results", [])
            if results:
                return results[0].get("generated_text", "").strip()
            return self._demo_response(user_message, context, language)

    def _demo_response(self, user_message: str, context: str, language: str) -> str:
        """Rule-based fallback when Granite API is not configured."""
        lang_note = {
            "Hindi": " (हिंदी में)",
            "Gujarati": " (ગુજરાતીમાં)",
        }.get(language, "")

        footer = (
            "\n\n---\n"
            "⚠️ **Important:** This assistant provides preparedness guidance only. "
            "During an emergency, contact local disaster management authorities "
            "or dial **112** (India emergency number)."
        )

        header = (
            f"**Flood Safety Guidance{lang_note}**\n\n"
            "_Based on verified disaster preparedness guidelines._\n\n"
        )

        if context.strip():
            body = context.strip()
            if len(body) > 1200:
                body = body[:1200] + "..."
            return header + body + footer

        return (
            header
            + "I could not find specific information for your question in the knowledge base. "
            "General advice: move to higher ground, avoid floodwater, keep emergency supplies ready, "
            "and monitor official weather alerts from IMD."
            + footer
        )


granite_client = GraniteClient()
