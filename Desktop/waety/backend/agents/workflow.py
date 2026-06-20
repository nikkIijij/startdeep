"""Agentic AI workflow for flood risk assistance."""

from __future__ import annotations

from dataclasses import dataclass, field

from backend.agents.llm import granite_client
from backend.rag.retriever import retriever


@dataclass
class AgentResult:
    response: str
    sources: list[str] = field(default_factory=list)
    checklist: list[str] = field(default_factory=list)
    risk_notes: list[str] = field(default_factory=list)
    agent_trace: list[str] = field(default_factory=list)


class RiskInformationRetriever:
    """Agent 1: Retrieves relevant flood safety documents."""

    def run(self, query: str) -> tuple[list[dict], str]:
        chunks = retriever.retrieve(query, top_k=4)
        trace = f"Retrieved {len(chunks)} relevant document sections"
        return chunks, trace


class SafetyGuidelineAnalyzer:
    """Agent 2: Analyzes retrieved content for safety themes."""

    PHASE_KEYWORDS = {
        "before": ["prepare", "before", "kit", "plan", "evacuation", "store", "pack"],
        "during": ["during", "safety", "shelter", "evacuate", "floodwater", "avoid"],
        "after": ["after", "recovery", "health", "contamination", "clean", "repair"],
    }

    def run(self, query: str, chunks: list[dict]) -> tuple[list[str], str]:
        query_lower = query.lower()
        phases = []
        for phase, keywords in self.PHASE_KEYWORDS.items():
            if any(kw in query_lower for kw in keywords):
                phases.append(phase)

        themes: list[str] = []
        for chunk in chunks:
            content_lower = chunk["content"].lower()
            for phase in self.PHASE_KEYWORDS:
                if any(kw in content_lower for kw in self.PHASE_KEYWORDS[phase]):
                    label = phase.replace("_", " ").title()
                    if label not in themes:
                        themes.append(label)

        if not phases:
            phases = ["general preparedness"]

        trace = f"Identified phases: {', '.join(phases)}; themes: {', '.join(themes) or 'general safety'}"
        return themes, trace


class PreparednessChecklistGenerator:
    """Agent 4: Generates actionable checklist items from context."""

    DEFAULT_ITEMS = [
        "Store at least 3 days of drinking water (4 litres per person per day)",
        "Pack essential medicines and first-aid supplies",
        "Secure identification documents in waterproof bags",
        "Save emergency contacts including local disaster helpline",
        "Prepare a torch, power bank, and battery-operated radio",
        "Identify evacuation routes to higher ground",
        "Monitor IMD weather alerts and local authority warnings",
    ]

    def run(self, query: str, chunks: list[dict]) -> tuple[list[str], str]:
        query_lower = query.lower()
        items = list(self.DEFAULT_ITEMS)

        if "kit" in query_lower or "pack" in query_lower or "bag" in query_lower:
            items = [
                "Drinking water (minimum 3 litres per person per day)",
                "Non-perishable dry food for 3 days",
                "Essential medicines and first-aid kit",
                "Torch with extra batteries",
                "Power bank and phone charger",
                "Identification documents (Aadhaar, ration card)",
                "Cash in small denominations",
                "Whistle to signal for help",
                "Warm clothing and rain gear",
            ]

        for chunk in chunks:
            bullets = [
                line.strip("- •").strip()
                for line in chunk["content"].split("\n")
                if line.strip().startswith(("-", "•", "*"))
            ]
            for bullet in bullets[:3]:
                if len(bullet) > 10 and bullet not in items:
                    items.append(bullet)

        trace = f"Generated {len(items[:10])} checklist items"
        return items[:10], trace


class ResponseGenerator:
    """Agent 3: Generates final user-facing response via Granite."""

    async def run(
        self,
        query: str,
        context: str,
        language: str,
    ) -> tuple[str, str]:
        response = await granite_client.generate(query, context, language)
        trace = "Generated response using IBM Granite" if context else "Generated fallback response"
        return response, trace


class FloodAssistantWorkflow:
    """Orchestrates all four agents."""

    def __init__(self) -> None:
        self.retriever_agent = RiskInformationRetriever()
        self.analyzer_agent = SafetyGuidelineAnalyzer()
        self.checklist_agent = PreparednessChecklistGenerator()
        self.response_agent = ResponseGenerator()

    async def process(self, query: str, language: str = "English") -> AgentResult:
        trace: list[str] = []

        chunks, t1 = self.retriever_agent.run(query)
        trace.append(f"Agent 1 (Risk Retriever): {t1}")

        themes, t2 = self.analyzer_agent.run(query, chunks)
        trace.append(f"Agent 2 (Safety Analyzer): {t2}")

        checklist, t4 = self.checklist_agent.run(query, chunks)
        trace.append(f"Agent 4 (Checklist Generator): {t4}")

        context = retriever.format_context(chunks)
        if themes:
            context += f"\n\nKey safety themes identified: {', '.join(themes)}"

        response, t3 = await self.response_agent.run(query, context, language)
        trace.append(f"Agent 3 (Response Generator): {t3}")

        sources = list({c["source"] for c in chunks})

        return AgentResult(
            response=response,
            sources=sources,
            checklist=checklist,
            risk_notes=themes,
            agent_trace=trace,
        )


workflow = FloodAssistantWorkflow()
