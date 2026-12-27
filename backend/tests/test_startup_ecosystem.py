"""
Comprehensive tests for SEED SPECTROMETER:
- Multi-format FileParser (DOCX, PPTX, TXT, slide extraction)
- Web ingestor SSRF protection
- SQLite StartupRepository & Unified Startup Workspace
- Flask /api/startup/* endpoints with independent & combined inputs
"""

import io
from pathlib import Path
from unittest.mock import patch

import pytest
from docx import Document
from pptx import Presentation

from app import create_app
from app.config import Config
from app.db import StartupRepository, init_db
from app.services.web_ingestor import UnsafeURLError, validate_public_url
from app.utils.file_parser import FileParser


@pytest.fixture()
def isolated_env(tmp_path, monkeypatch):
    db_path = tmp_path / "test_seed.db"
    upload_dir = tmp_path / "uploads"
    upload_dir.mkdir(parents=True, exist_ok=True)
    monkeypatch.setattr(Config, "DATABASE_PATH", str(db_path))
    monkeypatch.setattr(Config, "UPLOAD_FOLDER", str(upload_dir))
    init_db()
    return tmp_path


@pytest.fixture()
def client(isolated_env):
    app = create_app(Config)
    app.config["TESTING"] = True
    return app.test_client()


def test_health_endpoint_branded(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["status"] == "ok"
    assert data["service"] == "SEED SPECTROMETER Backend"


def test_ssrf_protection_blocks_internal_urls():
    for bad in [
        "http://localhost:5001",
        "http://127.0.0.1/admin",
        "http://10.0.0.5/secret",
        "http://192.168.1.1",
        "http://169.254.169.254/latest/meta-data/",
        "https://service.internal/api",
        "ftp://example.com/file",
    ]:
        with pytest.raises(UnsafeURLError):
            validate_public_url(bad)


def test_file_parser_docx_and_pptx(tmp_path):
    docx_path = tmp_path / "plan.docx"
    doc = Document()
    doc.add_heading("Seed Spectrometer Plan", level=1)
    doc.add_paragraph("AI startup evaluation platform for early-stage founders.")
    doc.save(str(docx_path))

    extracted_docx = FileParser.extract_text(str(docx_path))
    assert "Seed Spectrometer Plan" in extracted_docx
    assert "early-stage founders" in extracted_docx

    pptx_path = tmp_path / "deck.pptx"
    prs = Presentation()
    slide = prs.slides.add_slide(prs.slides.add_slide.__self__.slide_layouts[0] if False else prs.slide_layouts[0])
    slide.shapes.title.text = "Problem"
    slide.placeholders[1].text = "Founders lack objective pre-market simulation."
    prs.save(str(pptx_path))

    slides = FileParser.extract_slides(str(pptx_path))
    assert len(slides) == 1
    assert slides[0]["title"] == "Problem"
    assert "pre-market simulation" in slides[0]["content"]


def test_workspace_requires_at_least_one_input(client):
    resp = client.post("/api/startup/workspaces", json={"name": "Empty Startup"})
    assert resp.status_code == 400
    assert resp.get_json()["success"] is False


def test_workspace_create_with_prompt_only_and_crud(client):
    resp = client.post(
        "/api/startup/workspaces",
        json={
            "name": "NovaGrid",
            "industry": "CleanTech",
            "stage": "Seed",
            "custom_prompt": "Autonomous microgrid orchestration for commercial warehouses.",
        },
    )
    assert resp.status_code == 201
    data = resp.get_json()["data"]
    startup_id = data["startup"]["id"]
    assert data["startup"]["name"] == "NovaGrid"

    list_resp = client.get("/api/startup/workspaces")
    assert list_resp.status_code == 200
    assert any(w["id"] == startup_id for w in list_resp.get_json()["data"])

    del_resp = client.delete(f"/api/startup/workspaces/{startup_id}")
    assert del_resp.status_code == 200


def test_workspace_create_with_file_upload_and_all_ai_features(client, tmp_path):
    # Create a real PPTX in memory
    pptx_buf = io.BytesIO()
    prs = Presentation()
    slide = prs.slides.add_slide(prs.slide_layouts[0])
    slide.shapes.title.text = "NovaGrid Pitch"
    slide.placeholders[1].text = "Reducing warehouse energy spend by 32%."
    prs.save(pptx_buf)
    pptx_buf.seek(0)

    with patch("app.api.startup.fetch_url_content") as mock_fetch:
        mock_fetch.return_value = {
            "url": "https://novagrid.example.com",
            "status": "fetched",
            "title": "NovaGrid AI",
            "description": "Smart microgrids",
            "headings": ["Cut energy bills 32%"],
            "text_excerpt": "NovaGrid automates battery dispatch.",
            "platform": "Vercel Web App",
        }
        create_resp = client.post(
            "/api/startup/workspaces",
            data={
                "name": "NovaGrid",
                "website_url": "https://novagrid.example.com",
                "prototype_url": "https://novagrid-demo.vercel.app",
                "custom_prompt": "Stress test B2B SaaS + hardware pricing.",
                "files": (pptx_buf, "novagrid_deck.pptx"),
            },
            content_type="multipart/form-data",
        )
    assert create_resp.status_code == 201
    ws = create_resp.get_json()["data"]
    sid = ws["startup"]["id"]
    assert len(ws["documents"]) == 1
    assert ws["documents"][0]["slides"][0]["title"] == "NovaGrid Pitch"

    # Mock LLMClient.chat_json for all 7 AI endpoints
    with patch("app.services.startup_intelligence.LLMClient") as MockLLM:
        instance = MockLLM.return_value

        # 1. Startup Analyzer
        instance.chat_json.return_value = {
            "extracted_profile": {"name": "NovaGrid", "industry": "CleanTech", "stage": "Seed"},
            "readiness_score": 78,
            "verdict": "Promising Seed Candidate",
            "executive_summary": "Strong ROI value proposition.",
            "problem": {"score": 82, "analysis": "High energy costs.", "gaps": []},
            "solution": {"score": 79, "analysis": "Automated dispatch.", "differentiation": "Edge AI"},
            "market": {"score": 85, "tam_sam_som_assessment": "$12B TAM", "tailwinds": ["Grid congestion"]},
            "competitors": {"score": 70, "landscape": "Fragmented", "identified_competitors": ["Legacy EMS"]},
            "customers": {"score": 76, "icp": "3PL Warehouses", "acquisition_challenges": "Long sales cycles"},
            "business_model": {"score": 74, "revenue_streams": "SaaS + rev share", "revenue_potential": "High"},
            "scalability": {"score": 75, "analysis": "Software-led"},
            "product_market_fit": {"score": 72, "stage_assessment": "Early Signals", "evidence_and_gaps": "Need 5 pilots"},
            "risks": [{"title": "Hardware dependency", "severity": "Medium", "detail": "Inverter integration"}],
            "strengths": ["Clear 32% savings"],
            "recommendations": [{"priority": "P0", "action": "Close 3 paid pilots", "expected_impact": "Proves ROI"}],
        }
        r1 = client.post(f"/api/startup/workspaces/{sid}/analyze")
        assert r1.status_code == 200
        assert r1.get_json()["data"]["result"]["readiness_score"] == 78

        # 2. AI Pitch Coach
        instance.chat_json.return_value = {
            "investor_readiness_score": 74,
            "headline_feedback": "Clear hook, add unit economics slide.",
            "storytelling_analysis": {"narrative_flow_score": 76, "what_works": [], "gaps_in_arc": [], "recommended_narrative_order": []},
            "slide_by_slide": [{"slide_number": 1, "slide_title": "NovaGrid Pitch", "clarity_score": 80, "strengths": ["Clear metric"], "weaknesses": ["Add TAM"], "rewrite_suggestion": "Lead with $40k/yr saved per site."}],
            "financial_projections_review": {"credibility_score": 68, "assessment": "Needs churn assumptions", "red_flags": [], "improvements": []},
            "simulated_investor_qa": [{"question": "How do you handle utility interconnection?", "why_investors_ask": "Deployment bottleneck", "strong_answer_framework": "Behind-the-meter first."}],
            "top_action_items": ["Add unit economics"],
        }
        r2 = client.post(f"/api/startup/workspaces/{sid}/pitch-coach", json={"focus_notes": "Seed round"})
        assert r2.status_code == 200
        assert r2.get_json()["data"]["result"]["investor_readiness_score"] == 74

        # 3. Investor Matching
        instance.chat_json.return_value = {
            "fundraising_strategy_summary": "Target climate-focused Seed funds.",
            "matches": [
                {
                    "investor_name": "Alex Rivera",
                    "firm_name": "Gridline Ventures",
                    "investor_type": "VC",
                    "stage_focus": "Seed",
                    "industry_focus": "ClimateTech",
                    "location": "San Francisco",
                    "check_size": "$500k - $2M",
                    "match_score": 91,
                    "rationale": "Invests in commercial energy software.",
                    "thesis_highlights": ["Grid edge AI"],
                    "portfolio_examples": ["WattFlow"],
                    "website_or_profile": "https://gridline.example.com",
                }
            ],
        }
        r3 = client.post(f"/api/startup/workspaces/{sid}/investors/match", json={"stage": "Seed"})
        assert r3.status_code == 200
        matches = r3.get_json()["data"]["matches"]
        assert len(matches) == 1
        assert matches[0]["firm_name"] == "Gridline Ventures"

        # 4. Investor Outreach
        instance.chat_json.return_value = {
            "personalization_hooks": ["WattFlow portfolio synergy"],
            "cold_email": {"subject": "NovaGrid: 32% warehouse energy reduction", "body": "Hi Alex..."},
            "linkedin_connection_note": "Hi Alex, building NovaGrid...",
            "linkedin_dm": "Thanks for connecting!",
            "warm_intro_blurb": "NovaGrid cuts warehouse energy bills 32%.",
            "follow_up_1": "Sharing our Q1 pilot update.",
            "follow_up_2": "Closing our Seed allocation soon.",
        }
        r4 = client.post(
            f"/api/startup/workspaces/{sid}/investors/outreach",
            json={"investor": matches[0], "tone": "concise_founder"},
        )
        assert r4.status_code == 200
        assert "NovaGrid" in r4.get_json()["data"]["outreach"]["cold_email"]["subject"]

        # 5. Investor Intelligence
        instance.chat_json.return_value = {
            "conviction_score": 77,
            "investment_recommendation": "Proceed to Partner Meeting",
            "executive_memo": "Compelling wedge in commercial microgrids.",
            "dimensions": {"founding_team": {"score": 75, "assessment": "Strong domain depth"}},
            "risk_matrix": [{"risk": "Hardware lead times", "category": "Execution", "severity": "Medium", "likelihood": "Medium", "mitigation": "Dual-source"}],
            "diligence_questions": ["What is payback period?"],
            "deal_breakers_or_conditions": ["Verify 2 pilot LOIs"],
        }
        r5 = client.post(f"/api/startup/workspaces/{sid}/investor-intelligence")
        assert r5.status_code == 200
        assert r5.get_json()["data"]["result"]["conviction_score"] == 77

        # 6. Multi-Agent Startup Simulation (2 LLM calls: round 1 + round 2)
        instance.chat_json.side_effect = [
            {
                "round_1": [
                    {
                        "agent_id": "customer",
                        "agent_name": "Target Customer Agent",
                        "stance": "Cautious",
                        "confidence_score": 72,
                        "opening_statement": "32% savings is attractive if installation takes <1 day.",
                        "key_challenge": "Downtime during setup",
                    }
                ]
            },
            {
                "round_2_debate": [
                    {
                        "speaker_id": "investor",
                        "speaker_name": "Venture Partner Agent",
                        "responding_to": "Target Customer Agent",
                        "argument": "Zero-downtime onboarding is the key wedge.",
                    }
                ],
                "synthesis": {
                    "overall_viability_score": 80,
                    "consensus_points": ["Strong ROI"],
                    "unresolved_tensions": ["Hardware vs pure SaaS"],
                    "blind_spots_uncovered": ["Utility tariff complexity"],
                    "recommended_strategy": "Lead with software-only audit first.",
                },
            },
        ]
        r6 = client.post(f"/api/startup/workspaces/{sid}/simulate/agents", json={"question": "Test pricing"})
        assert r6.status_code == 200
        assert r6.get_json()["data"]["result"]["synthesis"]["overall_viability_score"] == 80

        # 7. Future Scenario Simulation
        instance.chat_json.side_effect = None
        instance.chat_json.return_value = {
            "scenario_title": "Incumbent Enters With Free Tier",
            "executive_forecast": "Margin pressure in SMB, enterprise unaffected.",
            "kpi_impacts": {"runway_impact": "-2 months", "cac_ltv_impact": "CAC +18%", "growth_velocity_impact": "Slower SMB", "burn_and_margin_impact": "Stable"},
            "outcomes": {
                "best_case": {"probability": "25%", "narrative": "Enterprise pivot succeeds", "key_drivers": ["SLAs"]},
                "base_case": {"probability": "55%", "narrative": "Steady growth", "key_drivers": ["Pilots"]},
                "bear_case": {"probability": "20%", "narrative": "Price war", "key_drivers": ["Churn"]},
            },
            "risks": [{"risk": "SMB churn", "severity": "High", "early_warning_signal": "Trial conversion drop"}],
            "opportunities": [{"opportunity": "Bundle compliance reporting", "how_to_capture": "Add ESG module"}],
            "recommended_strategies": [{"horizon": "Immediate (0-30d)", "action": "Lock annual contracts", "rationale": "Secures ARR"}],
        }
        r7 = client.post(
            f"/api/startup/workspaces/{sid}/simulate/scenario",
            json={"scenario_type": "competitor_entry", "params": {"severity": "High"}},
        )
        assert r7.status_code == 200
        assert r7.get_json()["data"]["result"]["scenario_title"] == "Incumbent Enters With Free Tier"

    # Verify Unified Workspace has all persisted artifacts
    final_ws = client.get(f"/api/startup/workspaces/{sid}").get_json()["data"]
    assert "analyzer" in final_ws["analyses"]["latest"]
    assert "pitch_coach" in final_ws["analyses"]["latest"]
    assert "investor_intelligence" in final_ws["analyses"]["latest"]
    assert len(final_ws["investor_matches"]) == 1
    assert len(final_ws["investor_outreach"]) == 1
    assert len(final_ws["simulations"]) == 2


def test_llm_settings_get_update_and_test(client, tmp_path, monkeypatch):
    env_file = tmp_path / ".env"
    monkeypatch.setattr(Config, "ENV_FILE_PATH", str(env_file), raising=False)
    monkeypatch.setattr(Config, "LLM_API_KEY", "AIzaSyTestKey123456")
    monkeypatch.setattr(Config, "LLM_BASE_URL", "https://generativelanguage.googleapis.com/v1beta/openai/")
    monkeypatch.setattr(Config, "LLM_MODEL_NAME", "gemini-2.5-flash")

    get_resp = client.get("/api/startup/settings/llm")
    assert get_resp.status_code == 200
    data = get_resp.get_json()["data"]
    assert data["has_api_key"] is True
    assert data["masked_api_key"] == "AIza...3456"
    assert data["provider"] == "gemini"

    post_resp = client.post(
        "/api/startup/settings/llm",
        json={
            "provider": "gemini",
            "api_key": "AIzaSyNewGeminiKey9999",
            "model_name": "gemini-2.5-pro",
        },
    )
    assert post_resp.status_code == 200
    assert post_resp.get_json()["data"]["masked_api_key"] == "AIza...9999"
    assert "LLM_API_KEY=AIzaSyNewGeminiKey9999" in env_file.read_text(encoding="utf-8")

    with patch("app.api.startup.LLMClient") as MockLLM:
        MockLLM.return_value.model = "gemini-2.5-pro"
        MockLLM.return_value.base_url = "https://generativelanguage.googleapis.com/v1beta/openai/"
        MockLLM.return_value.chat.return_value = "OK"
        test_resp = client.post("/api/startup/settings/llm/test")
        assert test_resp.status_code == 200
        assert test_resp.get_json()["data"]["reply"] == "OK"
