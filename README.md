# SEED SPECTROMETER

**AI-Powered Startup Evaluation, Multi-Agent Simulation & Investor Intelligence Ecosystem**

From a pitch deck, website, prototype, or prompt, **Seed Spectrometer** extracts startup reality seeds to auto-generate a parallel market world with specialized AI Agents. Inject strategic variables from a god's-eye view to find the winning trajectory before going to market.

> *Let Agents rehearse the future, let decisions prevail_*

## Core Capabilities

1. **Flexible Multi-Input Ingestion** — Submit any combination (or any single input independently):
   - **Startup Website Link** (safe SSRF-protected web scraping & positioning extraction)
   - **Prototype Link** (Figma, Vercel, Framer, Webflow, Streamlit, GitHub & live web apps)
   - **Upload Reports & Pitch Decks** (PDF, DOCX, PPTX, MD, TXT, CSV with slide-by-slide parsing)
   - **Custom Prompt** (founder description, hypotheses & specific questions)
2. **Startup Analyzer** — Comprehensive VC-style evaluation across problem, solution, market, competitors, customers, business model, revenue potential, scalability, risks, and product-market fit.
3. **AI Pitch Coach** — Slide-by-slide deck critique, storytelling arc review, financial projection stress-testing, and simulated investor Q&A.
4. **Investor Matching** — Thesis-aligned angel investors, VCs, and startup funds matched by stage, industry, location, and business model.
5. **Investor Outreach** — Personalized cold emails, LinkedIn notes/DMs, warm intro blurbs, and follow-up sequences.
6. **Investor Intelligence** — Institutional due-diligence IC memo, 7-dimension scoring, risk matrix, and data-room diligence questions.
7. **Multi-Agent Startup Simulation** — 6 specialized AI agents (Customer, Competitor, Venture Partner, Financial Analyst, Growth & GTM Expert, Industry Specialist) debating in a multi-round war room.
8. **Future Scenario Simulation** — What-if strategic modeling for competitor entry, pricing changes, funding delays, market expansion, and demand shifts.
9. **Unified Startup Workspace** — SQLite-backed persistent workspace unifying all documents, analyses, matches, outreach, and simulations.

## Quick Start

### 1. Configure Environment
Copy `.env.example` to `.env` and set `LLM_API_KEY`, `LLM_BASE_URL`, `LLM_MODEL_NAME`, and `ZEP_API_KEY`.

### 2. Install Dependencies
```bash
npm run setup:all
```

### 3. Run Development Servers
```bash
npm run dev
```
- **Frontend**: http://localhost:3002
- **Backend API**: http://localhost:5001
- **Health Check**: http://localhost:5001/health

### 4. Run Tests
```bash
cd backend
uv run pytest
```
