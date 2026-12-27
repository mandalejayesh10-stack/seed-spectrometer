"""
Core AI Startup Intelligence Services for SEED SPECTROMETER.
Implements:
1. Startup Analyzer (VC-style evaluation)
2. AI Pitch Coach (slide-by-slide & financial & Q&A)
3. Investor Matching
4. Investor Outreach
5. Investor Intelligence (Due Diligence)
6. Multi-Agent Startup Simulation (6 specialized agents + multi-round debate)
7. Future Scenario Simulation (what-if strategic modeling)
"""

import json
from typing import Any, Dict, List, Optional

from ..utils.llm_client import LLMClient


def build_startup_context(
    startup: Dict[str, Any],
    documents: List[Dict[str, Any]],
    max_chars: int = 18000,
) -> str:
    """Assemble all submitted startup inputs into a structured context string."""
    sections: List[str] = []

    meta_lines = [
        f"Startup Name: {startup.get('name') or 'Unnamed Startup'}",
    ]
    if startup.get("tagline"):
        meta_lines.append(f"Tagline: {startup['tagline']}")
    if startup.get("industry"):
        meta_lines.append(f"Industry: {startup['industry']}")
    if startup.get("stage"):
        meta_lines.append(f"Stage: {startup['stage']}")
    if startup.get("location"):
        meta_lines.append(f"Location: {startup['location']}")
    sections.append("=== STARTUP PROFILE ===\n" + "\n".join(meta_lines))

    if startup.get("custom_prompt"):
        sections.append(f"=== FOUNDER DESCRIPTION & CUSTOM PROMPT ===\n{startup['custom_prompt']}")

    web = startup.get("website_analysis") or {}
    if startup.get("website_url"):
        web_lines = [f"URL: {startup['website_url']}", f"Fetch Status: {web.get('status', 'unknown')}"]
        if web.get("title"):
            web_lines.append(f"Page Title: {web['title']}")
        if web.get("description"):
            web_lines.append(f"Meta Description: {web['description']}")
        if web.get("headings"):
            web_lines.append("Key Headings: " + " | ".join(web["headings"][:12]))
        if web.get("text_excerpt"):
            web_lines.append(f"Website Content:\n{web['text_excerpt'][:4500]}")
        elif web.get("error"):
            web_lines.append(f"Note: {web['error']}")
        sections.append("=== STARTUP WEBSITE ANALYSIS ===\n" + "\n".join(web_lines))

    proto = startup.get("prototype_analysis") or {}
    if startup.get("prototype_url"):
        proto_lines = [
            f"Prototype URL: {startup['prototype_url']}",
            f"Platform: {proto.get('platform', 'Web Prototype')}",
            f"Fetch Status: {proto.get('status', 'unknown')}",
        ]
        if proto.get("title"):
            proto_lines.append(f"Prototype Title: {proto['title']}")
        if proto.get("description"):
            proto_lines.append(f"Prototype Description: {proto['description']}")
        if proto.get("headings"):
            proto_lines.append("UI/Flow Headings: " + " | ".join(proto["headings"][:10]))
        if proto.get("text_excerpt"):
            proto_lines.append(f"Prototype Content:\n{proto['text_excerpt'][:3500]}")
        elif proto.get("error"):
            proto_lines.append(f"Note: {proto['error']}")
        sections.append("=== PROTOTYPE EVALUATION INPUT ===\n" + "\n".join(proto_lines))

    if documents:
        doc_parts = []
        per_doc_budget = max(2000, 9000 // max(1, len(documents)))
        for doc in documents:
            txt = (doc.get("extracted_text") or "").strip()
            doc_parts.append(
                f"--- Document: {doc.get('filename')} ({doc.get('file_type')}) ---\n"
                f"{txt[:per_doc_budget]}"
            )
        sections.append("=== UPLOADED DOCUMENTS ===\n" + "\n\n".join(doc_parts))

    combined = "\n\n".join(sections)
    return combined[:max_chars]


class StartupIntelligenceService:
    """Orchestrates real LLM-powered startup analysis, coaching, matching, and simulation."""

    def __init__(self, llm_client: Optional[LLMClient] = None):
        self.llm = llm_client or LLMClient()

    def analyze_startup(
        self, startup: Dict[str, Any], documents: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        context = build_startup_context(startup, documents)
        system_prompt = (
            "You are a senior Venture Capital Partner and Startup Strategist at SEED SPECTROMETER. "
            "Analyze all provided startup inputs (documents, website, prototype, custom prompt) objectively and rigorously. "
            "Be specific, candid, and constructive—cite concrete details from the inputs and explicitly note any gaps where information is missing. "
            "Return ONLY a valid JSON object matching the exact schema requested."
        )
        user_prompt = f"""Analyze the following startup and generate a comprehensive VC-style evaluation report.

{context}

Return a JSON object with this exact structure:
{{
  "extracted_profile": {{
    "name": "Inferred or provided startup name",
    "tagline": "Concise one-line value proposition",
    "industry": "Primary industry / sector",
    "stage": "Estimated stage (e.g., Idea, Pre-Seed, Seed, Series A)",
    "location": "Inferred or provided location, or 'Global / Unspecified'"
  }},
  "readiness_score": 0,
  "verdict": "Short 3-6 word VC verdict",
  "executive_summary": "3-4 sentence synthesis of the opportunity and current state",
  "problem": {{
    "score": 0,
    "analysis": "Detailed evaluation of the problem severity and urgency",
    "gaps": ["Missing proof or clarity point"]
  }},
  "solution": {{
    "score": 0,
    "analysis": "Evaluation of the product/prototype/technical approach",
    "differentiation": "What makes it distinct"
  }},
  "market": {{
    "score": 0,
    "tam_sam_som_assessment": "Market size, growth drivers, and timing analysis",
    "tailwinds": ["Key market tailwind"]
  }},
  "competitors": {{
    "score": 0,
    "landscape": "Direct and indirect competitors and competitive moat assessment",
    "identified_competitors": ["Competitor 1", "Competitor 2"]
  }},
  "customers": {{
    "score": 0,
    "icp": "Ideal customer profile and buyer persona",
    "acquisition_challenges": "Willingness to pay and GTM friction"
  }},
  "business_model": {{
    "score": 0,
    "revenue_streams": "Pricing, monetization, and unit economics assessment",
    "revenue_potential": "Upside and margin profile"
  }},
  "scalability": {{
    "score": 0,
    "analysis": "Operational, technical, and distribution scalability"
  }},
  "product_market_fit": {{
    "score": 0,
    "stage_assessment": "Pre-PMF / Early Signals / Emerging PMF / Strong PMF",
    "evidence_and_gaps": "What signals exist and what needs validation"
  }},
  "risks": [
    {{"title": "Risk name", "severity": "High|Medium|Low", "detail": "Why it matters"}}
  ],
  "strengths": ["Key strength 1", "Key strength 2"],
  "recommendations": [
    {{"priority": "P0|P1|P2", "action": "Concrete next step", "expected_impact": "Why it moves the needle"}}
  ]
}}
All scores must be integers from 0 to 100."""
        return self.llm.chat_json(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.3,
            max_tokens=4096,
            max_attempts=2,
        )

    def coach_pitch(
        self,
        startup: Dict[str, Any],
        documents: List[Dict[str, Any]],
        focus_notes: str = "",
    ) -> Dict[str, Any]:
        context = build_startup_context(startup, documents, max_chars=10000)

        slides_payload: List[Dict[str, Any]] = []
        for doc in documents:
            for s in doc.get("slides") or []:
                slides_payload.append(
                    {
                        "source": doc.get("filename"),
                        "index": s.get("index"),
                        "title": s.get("title"),
                        "content": (s.get("content") or "")[:900],
                    }
                )
        slides_payload = slides_payload[:20]

        slides_block = (
            json.dumps(slides_payload, ensure_ascii=False, indent=2)
            if slides_payload
            else "No separate slide deck was uploaded; evaluate the startup narrative and business plan sections from the context above."
        )

        system_prompt = (
            "You are an elite Startup Pitch Coach and former Tier-1 VC Partner. "
            "Evaluate pitch decks slide-by-slide, sharpen storytelling, stress-test financial projections, "
            "and prepare founders for tough investor Q&A. Return ONLY valid JSON."
        )
        user_prompt = f"""Evaluate this startup's pitch materials.

{context}

Founder Focus Notes: {focus_notes or 'General investor readiness review'}

Extracted Slides / Sections:
{slides_block}

Return a JSON object with this exact structure:
{{
  "investor_readiness_score": 0,
  "headline_feedback": "2-3 sentence summary of pitch readiness",
  "storytelling_analysis": {{
    "narrative_flow_score": 0,
    "what_works": ["Strength in narrative"],
    "gaps_in_arc": ["Missing or weak story beat"],
    "recommended_narrative_order": ["1. Hook/Problem", "2. Solution", "..."]
  }},
  "slide_by_slide": [
    {{
      "slide_number": 1,
      "slide_title": "Slide title",
      "clarity_score": 0,
      "strengths": ["What works on this slide"],
      "weaknesses": ["What is unclear, missing, or unconvincing"],
      "rewrite_suggestion": "Specific improved headline or copy recommendation"
    }}
  ],
  "financial_projections_review": {{
    "credibility_score": 0,
    "assessment": "Evaluation of revenue assumptions, CAC/LTV, burn, and milestones",
    "red_flags": ["Financial assumption that VCs will challenge"],
    "improvements": ["How to make the numbers defensible"]
  }},
  "simulated_investor_qa": [
    {{
      "question": "Tough, realistic VC question",
      "why_investors_ask": "Underlying concern behind the question",
      "strong_answer_framework": "How the founder should answer concisely with data"
    }}
  ],
  "top_action_items": ["Immediate fix 1", "Immediate fix 2", "Immediate fix 3"]
}}"""
        return self.llm.chat_json(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.35,
            max_tokens=4096,
            max_attempts=2,
        )

    def match_investors(
        self,
        startup: Dict[str, Any],
        documents: List[Dict[str, Any]],
        preferences: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        context = build_startup_context(startup, documents, max_chars=12000)
        prefs = preferences or {}
        pref_text = json.dumps(prefs, ensure_ascii=False)

        system_prompt = (
            "You are an Institutional Fundraising Advisor at SEED SPECTROMETER. "
            "Identify real, well-known angel investors, venture capital firms, and startup funds that genuinely match "
            "the startup's industry, stage, geography, check size, and business model. "
            "Explain the thesis fit clearly and never fabricate fake contact emails. Return ONLY valid JSON."
        )
        user_prompt = f"""Find the best-matching investors for this startup.

{context}

Founder Fundraising Preferences: {pref_text}

Return a JSON object with this exact structure:
{{
  "fundraising_strategy_summary": "Brief recommendation on target round type, check sizes, and sequencing",
  "matches": [
    {{
      "investor_name": "Partner or Angel Name (or 'Investment Team' for fund-level)",
      "firm_name": "VC Firm / Fund / Syndicate Name",
      "investor_type": "VC|Angel|Accelerator|Corporate VC|Micro-VC",
      "stage_focus": "e.g., Pre-Seed, Seed",
      "industry_focus": "Sectors they invest in",
      "location": "HQ / Primary geography",
      "check_size": "Typical check size range",
      "match_score": 88,
      "rationale": "Specific explanation of why this investor fits this startup's model, stage, and market",
      "thesis_highlights": ["Thesis point 1", "Thesis point 2"],
      "portfolio_examples": ["Relevant portfolio company 1", "Relevant portfolio company 2"],
      "website_or_profile": "Official firm website URL"
    }}
  ]
}}
Provide 6 to 8 high-fit investor matches sorted by match_score descending."""
        return self.llm.chat_json(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.3,
            max_tokens=4096,
            max_attempts=2,
        )

    def generate_outreach(
        self,
        startup: Dict[str, Any],
        documents: List[Dict[str, Any]],
        investor: Dict[str, Any],
        tone: str = "concise_founder",
    ) -> Dict[str, Any]:
        context = build_startup_context(startup, documents, max_chars=9000)
        investor_block = json.dumps(investor, ensure_ascii=False, indent=2)

        system_prompt = (
            "You are a Fundraising Communications Strategist. Craft sharp, high-conversion, zero-fluff investor outreach "
            "tailored to the specific investor's thesis and portfolio. Return ONLY valid JSON."
        )
        user_prompt = f"""Generate personalized outreach assets for this investor.

Startup Context:
{context}

Target Investor:
{investor_block}

Preferred Tone: {tone}

Return a JSON object with this exact structure:
{{
  "personalization_hooks": ["Specific thesis/portfolio connection used in the outreach"],
  "cold_email": {{
    "subject": "Crisp, high-open-rate subject line",
    "body": "Short, high-signal cold email (under 150 words) with hook, traction/insight, and clear CTA"
  }},
  "linkedin_connection_note": "Under 280 characters connection request note",
  "linkedin_dm": "Direct message after connecting",
  "warm_intro_blurb": "Forwardable 3-4 sentence blurb a mutual connection can send",
  "follow_up_1": "Value-add follow-up 5-7 days later",
  "follow_up_2": "Final polite bump / milestone update 10-14 days later"
}}"""
        return self.llm.chat_json(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.4,
            max_tokens=3000,
            max_attempts=2,
        )

    def run_investor_intelligence(
        self, startup: Dict[str, Any], documents: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        context = build_startup_context(startup, documents)
        system_prompt = (
            "You are an Institutional Venture Due-Diligence Committee Lead. "
            "Conduct a rigorous, unbiased investor-grade due diligence assessment. "
            "Highlight unverified claims, unit economic risks, technical moats, and capital efficiency. Return ONLY valid JSON."
        )
        user_prompt = f"""Conduct complete investor due diligence on this startup.

{context}

Return a JSON object with this exact structure:
{{
  "conviction_score": 0,
  "investment_recommendation": "Strong Pass|Proceed to Partner Meeting|Deep Diligence Required|Watchlist|Pass",
  "executive_memo": "Institutional-grade IC memo summary",
  "dimensions": {{
    "founding_team": {{"score": 0, "assessment": "Team capability, founder-market fit, and missing roles"}},
    "market_opportunity": {{"score": 0, "assessment": "Market size, timing, and structural growth"}},
    "business_model": {{"score": 0, "assessment": "Monetization, pricing power, and unit economics"}},
    "financial_sustainability": {{"score": 0, "assessment": "Capital efficiency, burn, runway, and path to profitability"}},
    "competition_and_moat": {{"score": 0, "assessment": "Defensibility, switching costs, and incumbent threat"}},
    "technology_and_prototype": {{"score": 0, "assessment": "Technical feasibility, IP, and product execution"}},
    "scalability": {{"score": 0, "assessment": "Distribution leverage and margin expansion at scale"}}
  }},
  "risk_matrix": [
    {{
      "risk": "Specific risk",
      "category": "Market|Product|Financial|Execution|Regulatory|Competitive",
      "severity": "High|Medium|Low",
      "likelihood": "High|Medium|Low",
      "mitigation": "How to verify or mitigate"
    }}
  ],
  "diligence_questions": [
    "Sharp due diligence question to ask founders in data-room review"
  ],
  "deal_breakers_or_conditions": ["Condition required before term sheet"]
}}"""
        return self.llm.chat_json(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.25,
            max_tokens=4096,
            max_attempts=2,
        )

    def run_multi_agent_simulation(
        self,
        startup: Dict[str, Any],
        documents: List[Dict[str, Any]],
        question: str = "",
        rounds: int = 2,
    ) -> Dict[str, Any]:
        context = build_startup_context(startup, documents, max_chars=12000)
        focus_q = question.strip() or "Evaluate overall viability, biggest blind spots, and optimal go-to-market strategy."

        agents = [
            {
                "id": "customer",
                "name": "Target Customer Agent",
                "role": "Skeptical Ideal Customer & Buyer",
                "focus": "pain urgency, willingness to pay, switching friction, UX",
            },
            {
                "id": "competitor",
                "name": "Competitor Strategist Agent",
                "role": "Incumbent & Rival Head of Strategy",
                "focus": "how competitors will retaliate, moat weaknesses, feature parity",
            },
            {
                "id": "investor",
                "name": "Venture Partner Agent",
                "role": "Seed/Series A VC Partner",
                "focus": "venture-scale return potential, founder-market fit, fundability",
            },
            {
                "id": "financial",
                "name": "Financial Analyst Agent",
                "role": "Unit Economics & CFO Specialist",
                "focus": "CAC/LTV, gross margins, burn rate, pricing sustainability",
            },
            {
                "id": "marketing",
                "name": "Growth & GTM Expert Agent",
                "role": "B2B/B2C Distribution & Positioning Lead",
                "focus": "acquisition channels, messaging clarity, viral/sales loops",
            },
            {
                "id": "industry",
                "name": "Industry Specialist Agent",
                "role": "Domain Veteran & Regulatory Observer",
                "focus": "macro trends, compliance, ecosystem partnerships, timing",
            },
        ]

        r1_prompt = f"""You are simulating 6 independent specialized AI agents evaluating a startup.
Startup Context:
{context}

Founder's Simulation Question:
{focus_q}

Agents:
{json.dumps(agents, indent=2)}

Return a JSON object where each agent gives an authentic, opinionated Round 1 assessment from their distinct persona:
{{
  "round_1": [
    {{
      "agent_id": "customer|competitor|investor|financial|marketing|industry",
      "agent_name": "Agent Name",
      "stance": "Bullish|Cautious|Skeptical|Critical",
      "confidence_score": 0,
      "opening_statement": "2-4 sentence sharp critique or endorsement from this persona",
      "key_challenge": "The #1 assumption this agent challenges"
    }}
  ]
}}"""
        r1_data = self.llm.chat_json(
            messages=[
                {
                    "role": "system",
                    "content": "You orchestrate a multi-agent startup war-room simulation. Each agent must stay strictly in character and disagree where their incentives conflict. Return ONLY valid JSON.",
                },
                {"role": "user", "content": r1_prompt},
            ],
            temperature=0.45,
            max_tokens=3500,
            max_attempts=2,
        )

        round_1 = r1_data.get("round_1", [])

        r2_prompt = f"""Continue the Multi-Agent Startup Simulation into Round 2 (Cross-Examination & Synthesis).
Startup Context (summary):
{context[:5000]}

Founder's Question:
{focus_q}

Round 1 Statements:
{json.dumps(round_1, ensure_ascii=False, indent=2)}

Have the agents directly respond to, challenge, or build upon each other's Round 1 arguments, then synthesize the debate.
Return ONLY a valid JSON object:
{{
  "round_2_debate": [
    {{
      "speaker_id": "agent_id",
      "speaker_name": "Agent Name",
      "responding_to": "Target Agent Name",
      "argument": "Direct rebuttal or synthesis (2-3 sentences)"
    }}
  ],
  "synthesis": {{
    "overall_viability_score": 0,
    "consensus_points": ["Where most agents agreed"],
    "unresolved_tensions": ["Core trade-off or disagreement"],
    "blind_spots_uncovered": ["Critical blind spot surfaced by the debate"],
    "recommended_strategy": "Concrete strategic path forward reconciling the agent perspectives"
  }}
}}"""
        r2_data = self.llm.chat_json(
            messages=[
                {
                    "role": "system",
                    "content": "You orchestrate Round 2 cross-examination between specialized startup simulation agents and synthesize the final strategic consensus. Return ONLY valid JSON.",
                },
                {"role": "user", "content": r2_prompt},
            ],
            temperature=0.4,
            max_tokens=3500,
            max_attempts=2,
        )

        return {
            "question": focus_q,
            "agents": agents,
            "rounds_executed": max(1, min(rounds, 2)),
            "round_1": round_1,
            "round_2_debate": r2_data.get("round_2_debate", []),
            "synthesis": r2_data.get("synthesis", {}),
        }

    def run_future_scenario(
        self,
        startup: Dict[str, Any],
        documents: List[Dict[str, Any]],
        scenario_type: str,
        scenario_params: Dict[str, Any],
    ) -> Dict[str, Any]:
        context = build_startup_context(startup, documents, max_chars=12000)
        params_text = json.dumps(scenario_params, ensure_ascii=False, indent=2)

        system_prompt = (
            "You are a Strategic Scenario Modeling Engine at SEED SPECTROMETER. "
            "Simulate how a startup performs under injected future market shocks or strategic decisions. "
            "Provide concrete second-order effects, quantitative-style directional KPI impacts, risks, opportunities, and actionable playbooks. Return ONLY valid JSON."
        )
        user_prompt = f"""Simulate the following future scenario for this startup.

{context}

Scenario Type: {scenario_type}
Scenario Parameters / Variables Injected:
{params_text}

Return a JSON object with this exact structure:
{{
  "scenario_title": "Clear descriptive title of the simulated scenario",
  "executive_forecast": "3-4 sentence overview of how this scenario reshapes the startup's trajectory",
  "kpi_impacts": {{
    "runway_impact": "e.g., -3 to -5 months unless burn cut 20%",
    "cac_ltv_impact": "Directional impact on acquisition cost and lifetime value",
    "growth_velocity_impact": "Impact on user/revenue growth",
    "burn_and_margin_impact": "Impact on gross margin and monthly burn"
  }},
  "outcomes": {{
    "best_case": {{"probability": "e.g., 25%", "narrative": "Upside outcome", "key_drivers": ["Driver 1"]}},
    "base_case": {{"probability": "e.g., 50%", "narrative": "Most likely outcome", "key_drivers": ["Driver 1"]}},
    "bear_case": {{"probability": "e.g., 25%", "narrative": "Downside outcome", "key_drivers": ["Driver 1"]}}
  }},
  "risks": [
    {{"risk": "Scenario-specific risk", "severity": "High|Medium|Low", "early_warning_signal": "Metric or event to watch"}}
  ],
  "opportunities": [
    {{"opportunity": "Strategic opening created by this scenario", "how_to_capture": "Concrete move"}}
  ],
  "recommended_strategies": [
    {{"horizon": "Immediate (0-30d)|Near-term (1-3m)|Medium-term (3-9m)", "action": "Specific strategic action", "rationale": "Why this works"}}
  ]
}}"""
        return self.llm.chat_json(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.35,
            max_tokens=4096,
            max_attempts=2,
        )
