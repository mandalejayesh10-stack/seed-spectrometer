"""
SQLite Database Layer for SEED SPECTROMETER.
Stores Unified Startup Workspaces, uploaded documents, analyses, investor matches,
outreach drafts, and multi-agent / scenario simulations.
"""

import json
import os
import sqlite3
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from .config import Config


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _new_id(prefix: str) -> str:
    return f"{prefix}_{uuid.uuid4().hex[:12]}"


def get_db_path() -> str:
    path = os.path.abspath(Config.DATABASE_PATH)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    return path


@contextmanager
def get_connection():
    conn = sqlite3.connect(get_db_path(), timeout=30.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db() -> None:
    """Initialize all Seed Spectrometer database tables if they do not exist."""
    with get_connection() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS startups (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                tagline TEXT DEFAULT '',
                stage TEXT DEFAULT '',
                industry TEXT DEFAULT '',
                location TEXT DEFAULT '',
                website_url TEXT DEFAULT '',
                prototype_url TEXT DEFAULT '',
                custom_prompt TEXT DEFAULT '',
                website_analysis_json TEXT DEFAULT '{}',
                prototype_analysis_json TEXT DEFAULT '{}',
                combined_context TEXT DEFAULT '',
                graph_project_id TEXT DEFAULT '',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS startup_documents (
                id TEXT PRIMARY KEY,
                startup_id TEXT NOT NULL REFERENCES startups(id) ON DELETE CASCADE,
                filename TEXT NOT NULL,
                file_type TEXT NOT NULL,
                file_size INTEGER NOT NULL DEFAULT 0,
                file_path TEXT NOT NULL,
                extracted_text TEXT NOT NULL DEFAULT '',
                slides_json TEXT NOT NULL DEFAULT '[]',
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS startup_analyses (
                id TEXT PRIMARY KEY,
                startup_id TEXT NOT NULL REFERENCES startups(id) ON DELETE CASCADE,
                analysis_type TEXT NOT NULL,
                result_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS investor_matches (
                id TEXT PRIMARY KEY,
                startup_id TEXT NOT NULL REFERENCES startups(id) ON DELETE CASCADE,
                investor_name TEXT NOT NULL,
                firm_name TEXT DEFAULT '',
                investor_type TEXT DEFAULT 'VC',
                stage_focus TEXT DEFAULT '',
                industry_focus TEXT DEFAULT '',
                location TEXT DEFAULT '',
                check_size TEXT DEFAULT '',
                match_score INTEGER DEFAULT 0,
                rationale TEXT DEFAULT '',
                thesis_highlights_json TEXT DEFAULT '[]',
                portfolio_examples_json TEXT DEFAULT '[]',
                website_or_profile TEXT DEFAULT '',
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS investor_outreach (
                id TEXT PRIMARY KEY,
                startup_id TEXT NOT NULL REFERENCES startups(id) ON DELETE CASCADE,
                investor_match_id TEXT DEFAULT '',
                investor_name TEXT NOT NULL,
                firm_name TEXT DEFAULT '',
                outreach_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS startup_simulations (
                id TEXT PRIMARY KEY,
                startup_id TEXT NOT NULL REFERENCES startups(id) ON DELETE CASCADE,
                sim_type TEXT NOT NULL,
                title TEXT NOT NULL,
                config_json TEXT NOT NULL DEFAULT '{}',
                result_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            """
        )


def _row_to_startup(row: sqlite3.Row) -> Dict[str, Any]:
    d = dict(row)
    for key in ("website_analysis_json", "prototype_analysis_json"):
        raw = d.pop(key, "{}") or "{}"
        target_key = key.replace("_json", "")
        try:
            d[target_key] = json.loads(raw)
        except json.JSONDecodeError:
            d[target_key] = {}
    return d


class StartupRepository:
    """Data access layer for Unified Startup Workspaces and all feature outputs."""

    @staticmethod
    def create_startup(
        *,
        name: str,
        tagline: str = "",
        stage: str = "",
        industry: str = "",
        location: str = "",
        website_url: str = "",
        prototype_url: str = "",
        custom_prompt: str = "",
        website_analysis: Optional[Dict[str, Any]] = None,
        prototype_analysis: Optional[Dict[str, Any]] = None,
        combined_context: str = "",
        graph_project_id: str = "",
    ) -> Dict[str, Any]:
        init_db()
        startup_id = _new_id("ss")
        now = _utc_now()
        with get_connection() as conn:
            conn.execute(
                """
                INSERT INTO startups (
                    id, name, tagline, stage, industry, location,
                    website_url, prototype_url, custom_prompt,
                    website_analysis_json, prototype_analysis_json,
                    combined_context, graph_project_id, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    startup_id,
                    name,
                    tagline,
                    stage,
                    industry,
                    location,
                    website_url,
                    prototype_url,
                    custom_prompt,
                    json.dumps(website_analysis or {}, ensure_ascii=False),
                    json.dumps(prototype_analysis or {}, ensure_ascii=False),
                    combined_context,
                    graph_project_id,
                    now,
                    now,
                ),
            )
        return StartupRepository.get_startup(startup_id)  # type: ignore

    @staticmethod
    def get_startup(startup_id: str) -> Optional[Dict[str, Any]]:
        init_db()
        with get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM startups WHERE id = ?", (startup_id,)
            ).fetchone()
            return _row_to_startup(row) if row else None

    @staticmethod
    def list_startups(limit: int = 50) -> List[Dict[str, Any]]:
        init_db()
        with get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM startups ORDER BY updated_at DESC LIMIT ?",
                (limit,),
            ).fetchall()
            results = []
            for row in rows:
                item = _row_to_startup(row)
                doc_count = conn.execute(
                    "SELECT COUNT(*) FROM startup_documents WHERE startup_id = ?",
                    (item["id"],),
                ).fetchone()[0]
                analysis_count = conn.execute(
                    "SELECT COUNT(*) FROM startup_analyses WHERE startup_id = ?",
                    (item["id"],),
                ).fetchone()[0]
                sim_count = conn.execute(
                    "SELECT COUNT(*) FROM startup_simulations WHERE startup_id = ?",
                    (item["id"],),
                ).fetchone()[0]
                item["counts"] = {
                    "documents": doc_count,
                    "analyses": analysis_count,
                    "simulations": sim_count,
                }
                results.append(item)
            return results

    @staticmethod
    def update_startup(startup_id: str, **fields: Any) -> Optional[Dict[str, Any]]:
        init_db()
        allowed = {
            "name",
            "tagline",
            "stage",
            "industry",
            "location",
            "website_url",
            "prototype_url",
            "custom_prompt",
            "combined_context",
            "graph_project_id",
        }
        updates = []
        values: List[Any] = []
        for k, v in fields.items():
            if k == "website_analysis":
                updates.append("website_analysis_json = ?")
                values.append(json.dumps(v or {}, ensure_ascii=False))
            elif k == "prototype_analysis":
                updates.append("prototype_analysis_json = ?")
                values.append(json.dumps(v or {}, ensure_ascii=False))
            elif k in allowed:
                updates.append(f"{k} = ?")
                values.append(v)
        if not updates:
            return StartupRepository.get_startup(startup_id)
        updates.append("updated_at = ?")
        values.append(_utc_now())
        values.append(startup_id)
        with get_connection() as conn:
            conn.execute(
                f"UPDATE startups SET {', '.join(updates)} WHERE id = ?",
                values,
            )
        return StartupRepository.get_startup(startup_id)

    @staticmethod
    def delete_startup(startup_id: str) -> bool:
        init_db()
        with get_connection() as conn:
            cur = conn.execute("DELETE FROM startups WHERE id = ?", (startup_id,))
            return cur.rowcount > 0

    @staticmethod
    def add_document(
        *,
        startup_id: str,
        filename: str,
        file_type: str,
        file_size: int,
        file_path: str,
        extracted_text: str,
        slides: Optional[List[Dict[str, Any]]] = None,
    ) -> Dict[str, Any]:
        init_db()
        doc_id = _new_id("doc")
        now = _utc_now()
        with get_connection() as conn:
            conn.execute(
                """
                INSERT INTO startup_documents (
                    id, startup_id, filename, file_type, file_size,
                    file_path, extracted_text, slides_json, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    doc_id,
                    startup_id,
                    filename,
                    file_type,
                    file_size,
                    file_path,
                    extracted_text,
                    json.dumps(slides or [], ensure_ascii=False),
                    now,
                ),
            )
            conn.execute(
                "UPDATE startups SET updated_at = ? WHERE id = ?",
                (now, startup_id),
            )
        return {
            "id": doc_id,
            "startup_id": startup_id,
            "filename": filename,
            "file_type": file_type,
            "file_size": file_size,
            "file_path": file_path,
            "extracted_text": extracted_text,
            "slides": slides or [],
            "created_at": now,
        }

    @staticmethod
    def list_documents(startup_id: str) -> List[Dict[str, Any]]:
        init_db()
        with get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM startup_documents WHERE startup_id = ? ORDER BY created_at DESC",
                (startup_id,),
            ).fetchall()
            docs = []
            for r in rows:
                d = dict(r)
                try:
                    d["slides"] = json.loads(d.pop("slides_json", "[]") or "[]")
                except json.JSONDecodeError:
                    d["slides"] = []
                docs.append(d)
            return docs

    @staticmethod
    def save_analysis(
        startup_id: str, analysis_type: str, result: Dict[str, Any]
    ) -> Dict[str, Any]:
        init_db()
        analysis_id = _new_id("ana")
        now = _utc_now()
        with get_connection() as conn:
            conn.execute(
                """
                INSERT INTO startup_analyses (id, startup_id, analysis_type, result_json, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    analysis_id,
                    startup_id,
                    analysis_type,
                    json.dumps(result, ensure_ascii=False),
                    now,
                ),
            )
            conn.execute(
                "UPDATE startups SET updated_at = ? WHERE id = ?",
                (now, startup_id),
            )
        return {
            "id": analysis_id,
            "startup_id": startup_id,
            "analysis_type": analysis_type,
            "result": result,
            "created_at": now,
        }

    @staticmethod
    def get_analyses(startup_id: str) -> Dict[str, Any]:
        init_db()
        with get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM startup_analyses WHERE startup_id = ? ORDER BY created_at DESC",
                (startup_id,),
            ).fetchall()
            latest_by_type: Dict[str, Any] = {}
            history: List[Dict[str, Any]] = []
            for r in rows:
                d = dict(r)
                try:
                    d["result"] = json.loads(d.pop("result_json", "{}") or "{}")
                except json.JSONDecodeError:
                    d["result"] = {}
                history.append(d)
                if d["analysis_type"] not in latest_by_type:
                    latest_by_type[d["analysis_type"]] = d
            return {"latest": latest_by_type, "history": history}

    @staticmethod
    def replace_investor_matches(
        startup_id: str, matches: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        init_db()
        now = _utc_now()
        saved = []
        with get_connection() as conn:
            conn.execute(
                "DELETE FROM investor_matches WHERE startup_id = ?", (startup_id,)
            )
            for m in matches:
                match_id = _new_id("inv")
                thesis = m.get("thesis_highlights") or []
                portfolio = m.get("portfolio_examples") or []
                conn.execute(
                    """
                    INSERT INTO investor_matches (
                        id, startup_id, investor_name, firm_name, investor_type,
                        stage_focus, industry_focus, location, check_size,
                        match_score, rationale, thesis_highlights_json,
                        portfolio_examples_json, website_or_profile, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        match_id,
                        startup_id,
                        m.get("investor_name", "Unknown Investor"),
                        m.get("firm_name", ""),
                        m.get("investor_type", "VC"),
                        m.get("stage_focus", ""),
                        m.get("industry_focus", ""),
                        m.get("location", ""),
                        m.get("check_size", ""),
                        int(m.get("match_score", 0)),
                        m.get("rationale", ""),
                        json.dumps(thesis, ensure_ascii=False),
                        json.dumps(portfolio, ensure_ascii=False),
                        m.get("website_or_profile", ""),
                        now,
                    ),
                )
                saved.append({**m, "id": match_id, "startup_id": startup_id, "created_at": now})
            conn.execute(
                "UPDATE startups SET updated_at = ? WHERE id = ?",
                (now, startup_id),
            )
        return saved

    @staticmethod
    def list_investor_matches(startup_id: str) -> List[Dict[str, Any]]:
        init_db()
        with get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM investor_matches WHERE startup_id = ? ORDER BY match_score DESC",
                (startup_id,),
            ).fetchall()
            out = []
            for r in rows:
                d = dict(r)
                for k in ("thesis_highlights_json", "portfolio_examples_json"):
                    raw = d.pop(k, "[]") or "[]"
                    try:
                        d[k.replace("_json", "")] = json.loads(raw)
                    except json.JSONDecodeError:
                        d[k.replace("_json", "")] = []
                out.append(d)
            return out

    @staticmethod
    def save_outreach(
        *,
        startup_id: str,
        investor_match_id: str,
        investor_name: str,
        firm_name: str,
        outreach: Dict[str, Any],
    ) -> Dict[str, Any]:
        init_db()
        outreach_id = _new_id("out")
        now = _utc_now()
        with get_connection() as conn:
            conn.execute(
                """
                INSERT INTO investor_outreach (
                    id, startup_id, investor_match_id, investor_name, firm_name,
                    outreach_json, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    outreach_id,
                    startup_id,
                    investor_match_id,
                    investor_name,
                    firm_name,
                    json.dumps(outreach, ensure_ascii=False),
                    now,
                ),
            )
        return {
            "id": outreach_id,
            "startup_id": startup_id,
            "investor_match_id": investor_match_id,
            "investor_name": investor_name,
            "firm_name": firm_name,
            "outreach": outreach,
            "created_at": now,
        }

    @staticmethod
    def list_outreach(startup_id: str) -> List[Dict[str, Any]]:
        init_db()
        with get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM investor_outreach WHERE startup_id = ? ORDER BY created_at DESC",
                (startup_id,),
            ).fetchall()
            out = []
            for r in rows:
                d = dict(r)
                try:
                    d["outreach"] = json.loads(d.pop("outreach_json", "{}") or "{}")
                except json.JSONDecodeError:
                    d["outreach"] = {}
                out.append(d)
            return out

    @staticmethod
    def save_simulation(
        *,
        startup_id: str,
        sim_type: str,
        title: str,
        config: Dict[str, Any],
        result: Dict[str, Any],
    ) -> Dict[str, Any]:
        init_db()
        sim_id = _new_id("sim")
        now = _utc_now()
        with get_connection() as conn:
            conn.execute(
                """
                INSERT INTO startup_simulations (
                    id, startup_id, sim_type, title, config_json, result_json, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    sim_id,
                    startup_id,
                    sim_type,
                    title,
                    json.dumps(config, ensure_ascii=False),
                    json.dumps(result, ensure_ascii=False),
                    now,
                ),
            )
            conn.execute(
                "UPDATE startups SET updated_at = ? WHERE id = ?",
                (now, startup_id),
            )
        return {
            "id": sim_id,
            "startup_id": startup_id,
            "sim_type": sim_type,
            "title": title,
            "config": config,
            "result": result,
            "created_at": now,
        }

    @staticmethod
    def list_simulations(startup_id: str) -> List[Dict[str, Any]]:
        init_db()
        with get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM startup_simulations WHERE startup_id = ? ORDER BY created_at DESC",
                (startup_id,),
            ).fetchall()
            out = []
            for r in rows:
                d = dict(r)
                for k in ("config_json", "result_json"):
                    raw = d.pop(k, "{}") or "{}"
                    try:
                        d[k.replace("_json", "")] = json.loads(raw)
                    except json.JSONDecodeError:
                        d[k.replace("_json", "")] = {}
                out.append(d)
            return out
