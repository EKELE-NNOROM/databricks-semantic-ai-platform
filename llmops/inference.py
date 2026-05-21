"""
LLM inference abstraction with stub and optional OpenAI backend.
"""

from shared.config import Settings, get_settings
from shared.models import RetrievalHit


class LLMInferenceService:
    """
    Generates answers from grounded prompts.

    Uses a deterministic stub unless ``DSAP_LLM_PROVIDER=openai`` and
    ``OPENAI_API_KEY`` are configured.
    """

    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()

    def generate(self, prompt: str, citations: list[RetrievalHit]) -> tuple[str, int]:
        """
        Run inference and return answer with token estimate.

        Args:
            prompt: Fully assembled grounded prompt.
            citations: Retrieval hits for stub synthesis.

        Returns:
            Tuple of answer text and estimated token count.
        """
        if self.settings.llm_provider == "openai" and self.settings.openai_api_key:
            return self._generate_openai(prompt)
        return self._generate_stub(prompt, citations)

    def _generate_stub(self, prompt: str, citations: list[RetrievalHit]) -> tuple[str, int]:
        """Produce a concise grounded summary without external APIs."""
        lines = []
        if "Metrics:" in prompt:
            metric_section = prompt.split("Metrics:", 1)[1].strip()
            for line in metric_section.splitlines()[:4]:
                if line.startswith("- "):
                    lines.append(line[2:])
        if citations:
            top = citations[0]
            title = top.metadata.get("title", "document")
            lines.append(f"Based on {title}: {top.text[:200]}...")
        if not lines:
            lines.append("Insufficient context to answer confidently.")
        answer = " ".join(lines)
        return answer, max(1, len(prompt.split()) // 4)

    def _generate_openai(self, prompt: str) -> tuple[str, int]:
        """
        Call OpenAI chat completions when the optional dependency is installed.

        Raises:
            ImportError: If openai package is not installed.
        """
        try:
            from openai import OpenAI
        except ImportError as exc:
            raise ImportError("Install with: pip install 'databricks-semantic-ai-platform[openai]'") from exc

        client = OpenAI(api_key=self.settings.openai_api_key)
        response = client.chat.completions.create(
            model=self.settings.llm_model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.2,
        )
        text = response.choices[0].message.content or ""
        tokens = response.usage.total_tokens if response.usage else len(prompt.split()) // 4
        return text, tokens
