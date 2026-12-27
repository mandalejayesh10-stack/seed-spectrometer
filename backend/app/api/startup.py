"""
SEED SPECTROMETER API Blueprint
Handles Unified Startup Workspaces, multi-input ingestion (website, prototype,
documents, custom prompt), and all 7 AI evaluation/simulation engines.
"""

import os
import traceback
from pathlib import Path
from typing import Any, Dict, List

from flask import Blueprint, jsonify, request
from werkzeug.utils import secure_filename

from ..config import Config
from ..db import StartupRepository, init_db
from ..services.startup_intelligence import StartupIntelligenceService, build_startup_context
from ..services.web_ingestor import fetch_url_content
from ..utils.file_parser import FileParser
from ..utils.llm_client import LLMClient
from ..utils.logger import get_logger

logger = get_logger("seed_spectrometer.api.startup")
startup_bp = Blueprint("startup", __name__)


def _allowed_file(filename: str) -> bool:
    if "." not in filename:
        return False
    ext = filename.rsplit(".", 1)[1].lower()
    return ext in Config.ALLOWED_EXTENSIONS


def _save_uploaded_files(startup_id: str, files) -> List[Dict[str, Any]]:
    upload_dir = Path(Config.UPLOAD_FOLDER) / "startups" / startup_id
    upload_dir.mkdir(parents=True, exist_ok=True)
    saved_docs = []

    for f in files:
        if not f or not f.filename:
            continue
        if not _allowed_file(f.filename):
            raise ValueError(
                f"Unsupported file type for '{f.filename}'. Allowed: {', '.join(sorted(Config.ALLOWED_EXTENSIONS))}"
            )
        safe_name = secure_filename(f.filename) or "document.txt"
        dest_path = upload_dir / safe_name
        counter = 1
        while dest_path.exists():
            stem = Path(safe_name).stem
            suffix = Path(safe_name).suffix
            dest_path = upload_dir / f"{stem}_{counter}{suffix}"
            counter += 1

        f.save(str(dest_path))
        file_size = dest_path.stat().st_size
        ext = dest_path.suffix.lower()

        extracted_text = FileParser.extract_text(str(dest_path))
        slides = FileParser.extract_slides(str(dest_path))
        doc = StartupRepository.add_document(
            startup_id=startup_id,
            filename=f.filename,
            file_type=ext.lstrip("."),
            file_size=file_size,
            file_path=str(dest_path),
            extracted_text=extracted_text,
            slides=slides,
        )
        saved_docs.append(doc)
    return saved_docs


def _workspace_payload(startup_id: str) -> Dict[str, Any]:
    startup = StartupRepository.get_startup(startup_id)
    if not startup:
        return {}
    documents = StartupRepository.list_documents(startup_id)
    analyses = StartupRepository.get_analyses(startup_id)
    investors = StartupRepository.list_investor_matches(startup_id)
    outreach = StartupRepository.list_outreach(startup_id)
    simulations = StartupRepository.list_simulations(startup_id)
    return {
        "startup": startup,
        "documents": documents,
        "analyses": analyses,
        "investor_matches": investors,
        "investor_outreach": outreach,
        "simulations": simulations,
    }


@startup_bp.route("/workspaces", methods=["GET"])
def list_workspaces():
    try:
        init_db()
        workspaces = StartupRepository.list_startups()
        return jsonify({"success": True, "data": workspaces})
    except Exception as exc:
        logger.error(f"Failed to list workspaces: {exc}")
        return jsonify({"success": False, "error": str(exc)}), 500


@startup_bp.route("/workspaces", methods=["POST"])
def create_workspace():
    try:
        init_db()
        is_multipart = request.content_type and "multipart/form-data" in request.content_type
        if is_multipart:
            form = request.form
            name = (form.get("name") or "").strip()
            tagline = (form.get("tagline") or "").strip()
            stage = (form.get("stage") or "").strip()
            industry = (form.get("industry") or "").strip()
            location = (form.get("location") or "").strip()
            website_url = (form.get("website_url") or "").strip()
            prototype_url = (form.get("prototype_url") or "").strip()
            custom_prompt = (form.get("custom_prompt") or "").strip()
            uploaded_files = request.files.getlist("files")
        else:
            body = request.get_json(silent=True) or {}
            name = (body.get("name") or "").strip()
            tagline = (body.get("tagline") or "").strip()
            stage = (body.get("stage") or "").strip()
            industry = (body.get("industry") or "").strip()
            location = (body.get("location") or "").strip()
            website_url = (body.get("website_url") or "").strip()
            prototype_url = (body.get("prototype_url") or "").strip()
            custom_prompt = (body.get("custom_prompt") or "").strip()
            uploaded_files = []

        valid_files = [f for f in uploaded_files if f and f.filename]
        if not any([website_url, prototype_url, valid_files, custom_prompt]):
            return jsonify({
                "success": False,
                "error": "Provide at least one input: Startup Website Link, Prototype Link, Report/Deck Upload, or Custom Prompt."
            }), 400

        website_analysis = fetch_url_content(website_url, kind="website") if website_url else {}
        prototype_analysis = fetch_url_content(prototype_url, kind="prototype") if prototype_url else {}

        inferred_name = (
            name
            or website_analysis.get("title")
            or prototype_analysis.get("title")
            or (valid_files[0].filename.rsplit(".", 1)[0] if valid_files else "")
            or "Untitled Startup"
        )[:120]

        startup = StartupRepository.create_startup(
            name=inferred_name,
            tagline=tagline or website_analysis.get("description", "")[:200],
            stage=stage,
            industry=industry,
            location=location,
            website_url=website_url,
            prototype_url=prototype_url,
            custom_prompt=custom_prompt,
            website_analysis=website_analysis,
            prototype_analysis=prototype_analysis,
        )

        docs = []
        if valid_files:
            try:
                docs = _save_uploaded_files(startup["id"], valid_files)
            except ValueError as ve:
                StartupRepository.delete_startup(startup["id"])
                return jsonify({"success": False, "error": str(ve)}), 400

        combined = build_startup_context(startup, docs)
        StartupRepository.update_startup(startup["id"], combined_context=combined)

        return jsonify({"success": True, "data": _workspace_payload(startup["id"])}), 201
    except Exception as exc:
        logger.error(f"Failed to create workspace: {exc}\n{traceback.format_exc()}")
        return jsonify({"success": False, "error": str(exc)}), 500


@startup_bp.route("/workspaces/<startup_id>", methods=["GET"])
def get_workspace(startup_id: str):
    payload = _workspace_payload(startup_id)
    if not payload:
        return jsonify({"success": False, "error": "Startup workspace not found"}), 404
    return jsonify({"success": True, "data": payload})


@startup_bp.route("/workspaces/<startup_id>", methods=["PATCH"])
def update_workspace(startup_id: str):
    startup = StartupRepository.get_startup(startup_id)
    if not startup:
        return jsonify({"success": False, "error": "Startup workspace not found"}), 404

    body = request.get_json(silent=True) or {}
    updates: Dict[str, Any] = {}
    for field in ("name", "tagline", "stage", "industry", "location", "custom_prompt"):
        if field in body:
            updates[field] = (body.get(field) or "").strip()

    if "website_url" in body:
        url = (body.get("website_url") or "").strip()
        updates["website_url"] = url
        updates["website_analysis"] = fetch_url_content(url, kind="website") if url else {}

    if "prototype_url" in body:
        url = (body.get("prototype_url") or "").strip()
        updates["prototype_url"] = url
        updates["prototype_analysis"] = fetch_url_content(url, kind="prototype") if url else {}

    updated = StartupRepository.update_startup(startup_id, **updates)
    docs = StartupRepository.list_documents(startup_id)
    if updated:
        combined = build_startup_context(updated, docs)
        StartupRepository.update_startup(startup_id, combined_context=combined)

    return jsonify({"success": True, "data": _workspace_payload(startup_id)})


@startup_bp.route("/workspaces/<startup_id>/documents", methods=["POST"])
def upload_workspace_documents(startup_id: str):
    startup = StartupRepository.get_startup(startup_id)
    if not startup:
        return jsonify({"success": False, "error": "Startup workspace not found"}), 404

    files = request.files.getlist("files")
    if not [f for f in files if f and f.filename]:
        return jsonify({"success": False, "error": "No files provided"}), 400

    try:
        _save_uploaded_files(startup_id, files)
    except ValueError as ve:
        return jsonify({"success": False, "error": str(ve)}), 400

    docs = StartupRepository.list_documents(startup_id)
    combined = build_startup_context(startup, docs)
    StartupRepository.update_startup(startup_id, combined_context=combined)
    return jsonify({"success": True, "data": _workspace_payload(startup_id)})


@startup_bp.route("/workspaces/<startup_id>", methods=["DELETE"])
def delete_workspace(startup_id: str):
    deleted = StartupRepository.delete_startup(startup_id)
    if not deleted:
        return jsonify({"success": False, "error": "Startup workspace not found"}), 404
    return jsonify({"success": True})


@startup_bp.route("/workspaces/<startup_id>/analyze", methods=["POST"])
def run_startup_analyzer(startup_id: str):
    startup = StartupRepository.get_startup(startup_id)
    if not startup:
        return jsonify({"success": False, "error": "Startup workspace not found"}), 404
    try:
        docs = StartupRepository.list_documents(startup_id)
        service = StartupIntelligenceService()
        result = service.analyze_startup(startup, docs)

        profile = result.get("extracted_profile") or {}
        profile_updates = {}
        for field in ("tagline", "industry", "stage", "location"):
            if not startup.get(field) and profile.get(field):
                profile_updates[field] = str(profile[field])[:160]
        if startup.get("name", "").startswith("Untitled") and profile.get("name"):
            profile_updates["name"] = str(profile["name"])[:120]
        if profile_updates:
            StartupRepository.update_startup(startup_id, **profile_updates)

        saved = StartupRepository.save_analysis(startup_id, "analyzer", result)
        return jsonify({"success": True, "data": saved})
    except Exception as exc:
        logger.error(f"Startup analyzer failed: {exc}\n{traceback.format_exc()}")
        return jsonify({"success": False, "error": str(exc)}), 500


@startup_bp.route("/workspaces/<startup_id>/pitch-coach", methods=["POST"])
def run_pitch_coach(startup_id: str):
    startup = StartupRepository.get_startup(startup_id)
    if not startup:
        return jsonify({"success": False, "error": "Startup workspace not found"}), 404
    try:
        body = request.get_json(silent=True) or {}
        focus_notes = (body.get("focus_notes") or "").strip()
        docs = StartupRepository.list_documents(startup_id)
        service = StartupIntelligenceService()
        result = service.coach_pitch(startup, docs, focus_notes=focus_notes)
        saved = StartupRepository.save_analysis(startup_id, "pitch_coach", result)
        return jsonify({"success": True, "data": saved})
    except Exception as exc:
        logger.error(f"Pitch coach failed: {exc}\n{traceback.format_exc()}")
        return jsonify({"success": False, "error": str(exc)}), 500


@startup_bp.route("/workspaces/<startup_id>/investors/match", methods=["POST"])
def run_investor_match(startup_id: str):
    startup = StartupRepository.get_startup(startup_id)
    if not startup:
        return jsonify({"success": False, "error": "Startup workspace not found"}), 404
    try:
        body = request.get_json(silent=True) or {}
        docs = StartupRepository.list_documents(startup_id)
        service = StartupIntelligenceService()
        result = service.match_investors(startup, docs, preferences=body)
        matches = result.get("matches") or []
        saved_matches = StartupRepository.replace_investor_matches(startup_id, matches)
        return jsonify({
            "success": True,
            "data": {
                "fundraising_strategy_summary": result.get("fundraising_strategy_summary", ""),
                "matches": saved_matches,
            },
        })
    except Exception as exc:
        logger.error(f"Investor match failed: {exc}\n{traceback.format_exc()}")
        return jsonify({"success": False, "error": str(exc)}), 500


@startup_bp.route("/workspaces/<startup_id>/investors/outreach", methods=["POST"])
def run_investor_outreach(startup_id: str):
    startup = StartupRepository.get_startup(startup_id)
    if not startup:
        return jsonify({"success": False, "error": "Startup workspace not found"}), 404
    try:
        body = request.get_json(silent=True) or {}
        investor = body.get("investor") or {}
        tone = (body.get("tone") or "concise_founder").strip()
        if not investor.get("investor_name") and not investor.get("firm_name"):
            return jsonify({"success": False, "error": "Investor details are required"}), 400

        docs = StartupRepository.list_documents(startup_id)
        service = StartupIntelligenceService()
        result = service.generate_outreach(startup, docs, investor=investor, tone=tone)
        saved = StartupRepository.save_outreach(
            startup_id=startup_id,
            investor_match_id=investor.get("id", ""),
            investor_name=investor.get("investor_name", "Investor"),
            firm_name=investor.get("firm_name", ""),
            outreach=result,
        )
        return jsonify({"success": True, "data": saved})
    except Exception as exc:
        logger.error(f"Investor outreach failed: {exc}\n{traceback.format_exc()}")
        return jsonify({"success": False, "error": str(exc)}), 500


@startup_bp.route("/workspaces/<startup_id>/investor-intelligence", methods=["POST"])
def run_investor_intelligence(startup_id: str):
    startup = StartupRepository.get_startup(startup_id)
    if not startup:
        return jsonify({"success": False, "error": "Startup workspace not found"}), 404
    try:
        docs = StartupRepository.list_documents(startup_id)
        service = StartupIntelligenceService()
        result = service.run_investor_intelligence(startup, docs)
        saved = StartupRepository.save_analysis(startup_id, "investor_intelligence", result)
        return jsonify({"success": True, "data": saved})
    except Exception as exc:
        logger.error(f"Investor intelligence failed: {exc}\n{traceback.format_exc()}")
        return jsonify({"success": False, "error": str(exc)}), 500


@startup_bp.route("/workspaces/<startup_id>/simulate/agents", methods=["POST"])
def run_agent_simulation(startup_id: str):
    startup = StartupRepository.get_startup(startup_id)
    if not startup:
        return jsonify({"success": False, "error": "Startup workspace not found"}), 404
    try:
        body = request.get_json(silent=True) or {}
        question = (body.get("question") or "").strip()
        rounds = int(body.get("rounds") or 2)
        docs = StartupRepository.list_documents(startup_id)
        service = StartupIntelligenceService()
        result = service.run_multi_agent_simulation(startup, docs, question=question, rounds=rounds)
        saved = StartupRepository.save_simulation(
            startup_id=startup_id,
            sim_type="multi_agent",
            title=question[:80] if question else "6-Agent Startup War Room",
            config={"question": question, "rounds": rounds},
            result=result,
        )
        return jsonify({"success": True, "data": saved})
    except Exception as exc:
        logger.error(f"Multi-agent simulation failed: {exc}\n{traceback.format_exc()}")
        return jsonify({"success": False, "error": str(exc)}), 500


@startup_bp.route("/workspaces/<startup_id>/simulate/scenario", methods=["POST"])
def run_scenario_simulation(startup_id: str):
    startup = StartupRepository.get_startup(startup_id)
    if not startup:
        return jsonify({"success": False, "error": "Startup workspace not found"}), 404
    try:
        body = request.get_json(silent=True) or {}
        scenario_type = (body.get("scenario_type") or "competitor_entry").strip()
        scenario_params = body.get("params") or {}
        docs = StartupRepository.list_documents(startup_id)
        service = StartupIntelligenceService()
        result = service.run_future_scenario(
            startup, docs, scenario_type=scenario_type, scenario_params=scenario_params
        )
        saved = StartupRepository.save_simulation(
            startup_id=startup_id,
            sim_type="scenario",
            title=result.get("scenario_title") or scenario_type.replace("_", " ").title(),
            config={"scenario_type": scenario_type, "params": scenario_params},
            result=result,
        )
        return jsonify({"success": True, "data": saved})
    except Exception as exc:
        logger.error(f"Scenario simulation failed: {exc}\n{traceback.format_exc()}")
        return jsonify({"success": False, "error": str(exc)}), 500


def _mask_secret(secret: str) -> str:
    if not secret:
        return ""
    if len(secret) <= 8:
        return "*" * len(secret)
    return f"{secret[:4]}...{secret[-4:]}"


def _detect_provider(base_url: str) -> str:
    u = (base_url or "").lower()
    if "generativelanguage.googleapis.com" in u:
        return "gemini"
    if "api.openai.com" in u:
        return "openai"
    return "custom"


def _persist_env_vars(updates: Dict[str, str]) -> None:
    env_path = Path(Config.ENV_FILE_PATH) if hasattr(Config, "ENV_FILE_PATH") else Path(__file__).resolve().parents[3] / ".env"
    lines: List[str] = []
    if env_path.exists():
        lines = env_path.read_text(encoding="utf-8").splitlines()

    remaining = dict(updates)
    new_lines: List[str] = []
    for line in lines:
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in line:
            new_lines.append(line)
            continue
        key = line.split("=", 1)[0].strip()
        if key in remaining:
            new_lines.append(f"{key}={remaining.pop(key)}")
        else:
            new_lines.append(line)

    for key, val in remaining.items():
        new_lines.append(f"{key}={val}")

    env_path.parent.mkdir(parents=True, exist_ok=True)
    env_path.write_text("\n".join(new_lines) + "\n", encoding="utf-8")


@startup_bp.route("/settings/llm", methods=["GET"])
def get_llm_settings():
    api_key = Config.LLM_API_KEY or ""
    base_url = Config.LLM_BASE_URL or ""
    model_name = Config.LLM_MODEL_NAME or ""
    return jsonify({
        "success": True,
        "data": {
            "has_api_key": bool(api_key),
            "masked_api_key": _mask_secret(api_key),
            "base_url": base_url,
            "model_name": model_name,
            "provider": _detect_provider(base_url),
            "zep_configured": bool(Config.ZEP_API_KEY),
        },
    })


@startup_bp.route("/settings/llm", methods=["POST"])
def update_llm_settings():
    body = request.get_json(silent=True) or {}
    provider = (body.get("provider") or "gemini").strip().lower()
    api_key = (body.get("api_key") or "").strip()
    base_url = (body.get("base_url") or "").strip()
    model_name = (body.get("model_name") or "").strip()

    if provider == "gemini":
        base_url = base_url or "https://generativelanguage.googleapis.com/v1beta/openai/"
        model_name = model_name or "gemini-2.5-flash"
    elif provider == "openai":
        base_url = base_url or "https://api.openai.com/v1"
        model_name = model_name or "gpt-4o-mini"

    final_key = api_key or Config.LLM_API_KEY or ""
    if not final_key:
        return jsonify({"success": False, "error": "API key is required."}), 400
    if not base_url:
        return jsonify({"success": False, "error": "Base URL is required."}), 400
    if not model_name:
        return jsonify({"success": False, "error": "Model name is required."}), 400

    Config.LLM_API_KEY = final_key
    Config.LLM_BASE_URL = base_url
    Config.LLM_MODEL_NAME = model_name
    os.environ["LLM_API_KEY"] = final_key
    os.environ["LLM_BASE_URL"] = base_url
    os.environ["LLM_MODEL_NAME"] = model_name

    _persist_env_vars({
        "LLM_API_KEY": final_key,
        "LLM_BASE_URL": base_url,
        "LLM_MODEL_NAME": model_name,
    })

    return jsonify({
        "success": True,
        "data": {
            "has_api_key": True,
            "masked_api_key": _mask_secret(final_key),
            "base_url": base_url,
            "model_name": model_name,
            "provider": _detect_provider(base_url),
        },
    })


@startup_bp.route("/settings/llm/test", methods=["POST"])
def test_llm_connection():
    try:
        client = LLMClient()
        reply = client.chat(
            messages=[{"role": "user", "content": "Reply with exactly: OK"}],
            temperature=0.0,
            max_tokens=16,
        )
        return jsonify({
            "success": True,
            "data": {
                "model": client.model,
                "base_url": client.base_url,
                "reply": reply[:100],
            },
        })
    except Exception as exc:
        logger.warning(f"LLM connection test failed: {exc}")
        return jsonify({"success": False, "error": str(exc)}), 400
