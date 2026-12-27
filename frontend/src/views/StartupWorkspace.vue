<template>
  <div ref="wsRoot" class="ws-shell">
    <!-- Top Obsidian Header -->
    <nav class="navbar no-print">
      <div class="nav-left">
        <div class="nav-brand" @click="router.push('/')">
          <svg class="brand-icon" viewBox="0 0 64 64" fill="none">
            <rect width="64" height="64" rx="14" fill="#151821" stroke="rgba(255,255,255,0.12)" />
            <polygon points="32,12 52,48 12,48" stroke="#FFFFFF" stroke-width="2.8" fill="none" />
            <line x1="6" y1="34" x2="25" y2="34" stroke="#FF5A36" stroke-width="3" />
            <line x1="39" y1="30" x2="58" y2="23" stroke="#FF5A36" stroke-width="2.4" />
            <line x1="41" y1="35" x2="58" y2="35" stroke="#F59E0B" stroke-width="2.4" />
            <line x1="43" y1="40" x2="58" y2="47" stroke="#10B981" stroke-width="2.4" />
            <circle cx="32" cy="34" r="4" fill="#FF5A36" />
          </svg>
          <span>SEED SPECTROMETER</span>
        </div>
        <span class="sep">/</span>
        <span class="ws-title-crumb">{{ startup?.name || 'Loading...' }}</span>
      </div>
      <div class="nav-actions">
        <button class="ghost-btn" @click="apiModalOpen = true">API Key / Model</button>
        <button class="ghost-btn" @click="printReport">Print / Export PDF</button>
        <button class="ghost-btn" @click="router.push('/')">← All Workspaces</button>
      </div>
    </nav>
    <ApiConfigModal :open="apiModalOpen" @close="apiModalOpen = false" />

    <div v-if="loading" class="center-state">Loading Unified Startup Workspace...</div>
    <div v-else-if="loadError" class="center-state error">{{ loadError }}</div>

    <div v-else class="ws-layout">
      <!-- Sidebar -->
      <aside class="sidebar no-print">
        <div class="startup-summary">
          <div class="s-name">{{ startup.name }}</div>
          <div class="s-meta">
            <span class="stage-pill">{{ startup.stage || 'Early Stage' }}</span>
            <span>{{ startup.industry || 'General' }}</span>
          </div>
          <div v-if="startup.location" class="s-loc">{{ startup.location }}</div>
        </div>

        <div class="tab-list">
          <button
            v-for="tab in tabs"
            :key="tab.id"
            class="tab-btn"
            :class="{ active: activeTab === tab.id }"
            @click="activeTab = tab.id"
          >
            <span class="tab-label">{{ tab.label }}</span>
            <span v-if="tab.badge !== null" class="tab-badge mono">{{ tab.badge }}</span>
          </button>
        </div>
      </aside>

      <!-- Main Screening Workspace -->
      <main class="ws-main">
        <!-- Executive Screening Scorecard Strip -->
        <div class="scorecard-strip">
          <div class="sc-item" @click="activeTab = 'analyzer'">
            <span class="sc-lbl">VC Readiness</span>
            <span class="sc-val mono" :class="scoreClass(analyzer?.readiness_score)">
              {{ analyzer?.readiness_score ?? '—' }}
            </span>
          </div>
          <div class="sc-item" @click="activeTab = 'pitch'">
            <span class="sc-lbl">Pitch Readiness</span>
            <span class="sc-val mono" :class="scoreClass(pitchCoach?.investor_readiness_score)">
              {{ pitchCoach?.investor_readiness_score ?? '—' }}
            </span>
          </div>
          <div class="sc-item" @click="activeTab = 'intelligence'">
            <span class="sc-lbl">IC Conviction</span>
            <span class="sc-val mono" :class="scoreClass(investorIntel?.conviction_score)">
              {{ investorIntel?.conviction_score ?? '—' }}
            </span>
          </div>
          <div class="sc-item" @click="activeTab = 'agents'">
            <span class="sc-lbl">Agent Viability</span>
            <span class="sc-val mono" :class="scoreClass(latestAgentScore)">
              {{ latestAgentScore ?? '—' }}
            </span>
          </div>
          <div class="sc-item" @click="activeTab = 'investors'">
            <span class="sc-lbl">Matched Investors</span>
            <span class="sc-val mono">{{ investorMatches.length }}</span>
          </div>
        </div>

        <div v-if="actionError" class="error-banner">
          <span>{{ actionError }}</span>
          <button class="close-err" @click="actionError = ''">×</button>
        </div>

        <!-- TAB 0: OVERVIEW & INPUTS -->
        <section v-if="activeTab === 'overview'" class="panel">
          <div class="panel-top">
            <div>
              <h2>Workspace Inputs & Ingestion</h2>
              <p class="panel-sub">All submitted sources unified for evaluation and multi-agent simulation.</p>
            </div>
            <button class="primary-btn" :disabled="runningTask === 'analyzer'" @click="runAndSwitch('analyzer')">
              {{ runningTask === 'analyzer' ? 'Analyzing...' : 'Run Startup Analyzer →' }}
            </button>
          </div>

          <div class="grid-2">
            <div class="card">
              <h3>Startup Website Analysis</h3>
              <div v-if="startup.website_url" class="url-pill mono">{{ startup.website_url }}</div>
              <p v-else class="muted">No website URL provided.</p>
              <div v-if="startup.website_analysis?.status === 'fetched'" class="meta-block">
                <div><strong>Title:</strong> {{ startup.website_analysis.title || 'N/A' }}</div>
                <div><strong>Description:</strong> {{ startup.website_analysis.description || 'N/A' }}</div>
                <div v-if="startup.website_analysis.headings?.length">
                  <strong>Headings:</strong> {{ startup.website_analysis.headings.slice(0, 6).join(' · ') }}
                </div>
              </div>
              <div v-else-if="startup.website_analysis?.error" class="warn-text">
                {{ startup.website_analysis.error }}
              </div>
            </div>

            <div class="card">
              <h3>Prototype Evaluation Input</h3>
              <div v-if="startup.prototype_url" class="url-pill mono">{{ startup.prototype_url }}</div>
              <p v-else class="muted">No prototype URL provided.</p>
              <div v-if="startup.prototype_analysis?.platform" class="meta-block">
                <div><strong>Platform:</strong> {{ startup.prototype_analysis.platform }}</div>
                <div><strong>Status:</strong> {{ startup.prototype_analysis.status }}</div>
                <div v-if="startup.prototype_analysis.title">
                  <strong>Title:</strong> {{ startup.prototype_analysis.title }}
                </div>
              </div>
            </div>
          </div>

          <div class="card mt-20">
            <div class="card-header-row">
              <h3>Uploaded Reports & Pitch Decks ({{ documents.length }})</h3>
              <label class="upload-inline-btn no-print">
                + Add Documents
                <input
                  type="file"
                  multiple
                  accept=".pdf,.docx,.pptx,.md,.markdown,.txt,.csv"
                  style="display: none"
                  @change="handleAddDocs"
                />
              </label>
            </div>
            <div v-if="documents.length === 0" class="muted">No documents uploaded yet.</div>
            <div v-else class="doc-list">
              <div v-for="doc in documents" :key="doc.id" class="doc-item">
                <div class="doc-title-row">
                  <strong>{{ doc.filename }}</strong>
                  <span class="pill mono">{{ doc.file_type.toUpperCase() }}</span>
                  <span v-if="doc.slides?.length" class="pill mono">{{ doc.slides.length }} slides/sections</span>
                </div>
                <div class="doc-preview">{{ (doc.extracted_text || '').slice(0, 220) }}...</div>
              </div>
            </div>
          </div>

          <div class="card mt-20">
            <h3>Custom Prompt & Startup Description</h3>
            <textarea v-model="editablePrompt" rows="4" class="field-control"></textarea>
            <div class="mt-10">
              <button class="secondary-btn" @click="savePrompt">Save Updated Prompt</button>
            </div>
          </div>
        </section>

        <!-- TAB 1: STARTUP ANALYZER -->
        <section v-if="activeTab === 'analyzer'" class="panel">
          <div class="panel-top">
            <div>
              <h2>VC-Style Startup Evaluation</h2>
              <p class="panel-sub">Comprehensive screening across problem, market, moat, economics, and PMF.</p>
            </div>
            <button class="primary-btn no-print" :disabled="runningTask === 'analyzer'" @click="runAnalyzer">
              {{ runningTask === 'analyzer' ? 'Running VC Analysis...' : (analyzer ? 'Re-run Analyzer' : 'Run Startup Analyzer') }}
            </button>
          </div>

          <div v-if="!analyzer" class="empty-panel">
            Click <strong>Run Startup Analyzer</strong> to generate a VC-grade evaluation report and 8-axis radar profile.
          </div>

          <div v-else>
            <div class="hero-report-grid">
              <div class="obsidian-verdict-card">
                <div class="verdict-top">
                  <div class="big-score mono">{{ analyzer.readiness_score }}<span>/100</span></div>
                  <span class="verdict-pill">{{ analyzer.verdict }}</span>
                </div>
                <p class="exec-summary">{{ analyzer.executive_summary }}</p>
              </div>
              <div class="card radar-card">
                <SpectrumRadar :items="analyzerRadarItems" :size="320" accent-color="#ff5a36" />
              </div>
            </div>

            <div class="grid-2 mt-20">
              <div class="card" v-for="dim in analyzerDimensions" :key="dim.key">
                <div class="dim-head">
                  <h3>{{ dim.label }}</h3>
                  <span class="score-pill mono" :class="scoreClass(dim.score)">{{ dim.score ?? '-' }}/100</span>
                </div>
                <div class="mini-bar">
                  <div class="mini-bar-fill" :style="{ width: `${dim.score || 0}%` }"></div>
                </div>
                <p class="dim-text">{{ dim.text }}</p>
              </div>
            </div>

            <div class="grid-2 mt-20">
              <div class="card">
                <h3>Key Strengths</h3>
                <ul class="bullet-list">
                  <li v-for="(s, i) in analyzer.strengths || []" :key="i">{{ s }}</li>
                </ul>
              </div>
              <div class="card">
                <h3>Key Risks</h3>
                <div v-for="(r, i) in analyzer.risks || []" :key="i" class="risk-row">
                  <span class="sev-badge" :class="(r.severity || '').toLowerCase()">{{ r.severity }}</span>
                  <div><strong>{{ r.title }}:</strong> {{ r.detail }}</div>
                </div>
              </div>
            </div>

            <div class="card mt-20">
              <h3>Actionable Recommendations</h3>
              <div v-for="(rec, i) in analyzer.recommendations || []" :key="i" class="rec-row">
                <span class="pill mono">{{ rec.priority }}</span>
                <div>
                  <strong>{{ rec.action }}</strong>
                  <div class="muted">{{ rec.expected_impact }}</div>
                </div>
              </div>
            </div>
          </div>
        </section>

        <!-- TAB 2: AI PITCH COACH -->
        <section v-if="activeTab === 'pitch'" class="panel">
          <div class="panel-top">
            <div>
              <h2>AI Pitch Coach</h2>
              <p class="panel-sub">Slide-by-slide narrative critique, financial stress-test, and investor Q&A.</p>
            </div>
            <button class="primary-btn no-print" :disabled="runningTask === 'pitch'" @click="runPitchCoach">
              {{ runningTask === 'pitch' ? 'Coaching Pitch...' : (pitchCoach ? 'Re-analyze Pitch' : 'Run AI Pitch Coach') }}
            </button>
          </div>

          <div class="card mb-20 no-print">
            <label class="field-lbl">Coaching Focus (Optional)</label>
            <input
              v-model="pitchFocusNotes"
              class="field-control"
              placeholder="e.g., Focus on Seed fundraising narrative, unit economics slide, and enterprise GTM"
            />
          </div>

          <div v-if="!pitchCoach" class="empty-panel">
            Upload a pitch deck (PPTX/PDF) or business plan and click <strong>Run AI Pitch Coach</strong>.
          </div>

          <div v-else>
            <div class="obsidian-verdict-card mb-20">
              <div class="verdict-top">
                <div class="big-score mono">{{ pitchCoach.investor_readiness_score }}<span>/100</span></div>
                <span class="verdict-pill">Investor Readiness</span>
              </div>
              <p class="exec-summary">{{ pitchCoach.headline_feedback }}</p>
            </div>

            <!-- Interactive Master-Detail Slide Navigator -->
            <div v-if="(pitchCoach.slide_by_slide || []).length" class="card mb-20">
              <h3>Slide-by-Slide Inspector</h3>
              <div class="slide-master-detail">
                <div class="slide-rail">
                  <button
                    v-for="(slide, idx) in pitchCoach.slide_by_slide"
                    :key="slide.slide_number"
                    class="slide-nav-btn"
                    :class="{ active: selectedSlideIdx === idx }"
                    @click="selectedSlideIdx = idx"
                  >
                    <span class="mono">S{{ slide.slide_number }}</span>
                    <span class="slide-nav-title">{{ slide.slide_title }}</span>
                    <span class="score-pill mono" :class="scoreClass(slide.clarity_score)">{{ slide.clarity_score }}</span>
                  </button>
                </div>

                <div v-if="activeSlide" class="slide-detail-pane">
                  <div class="dim-head">
                    <h3>Slide {{ activeSlide.slide_number }}: {{ activeSlide.slide_title }}</h3>
                    <span class="score-pill mono" :class="scoreClass(activeSlide.clarity_score)">
                      Clarity {{ activeSlide.clarity_score }}/100
                    </span>
                  </div>
                  <div class="grid-2 mt-10">
                    <div>
                      <div class="mini-label">Strengths</div>
                      <ul class="bullet-list"><li v-for="(s, idx) in activeSlide.strengths" :key="idx">{{ s }}</li></ul>
                    </div>
                    <div>
                      <div class="mini-label">Weaknesses</div>
                      <ul class="bullet-list"><li v-for="(w, idx) in activeSlide.weaknesses" :key="idx">{{ w }}</li></ul>
                    </div>
                  </div>
                  <div class="rewrite-box mt-10">
                    <strong>Recommended Rewrite:</strong> {{ activeSlide.rewrite_suggestion }}
                  </div>
                </div>
              </div>
            </div>

            <div class="grid-2">
              <div class="card">
                <h3>Storytelling Arc ({{ pitchCoach.storytelling_analysis?.narrative_flow_score }}/100)</h3>
                <div class="mini-label">Recommended Narrative Order</div>
                <ul class="bullet-list">
                  <li v-for="(step, i) in pitchCoach.storytelling_analysis?.recommended_narrative_order || []" :key="i">{{ step }}</li>
                </ul>
              </div>
              <div class="card">
                <h3>Financial Projections Review ({{ pitchCoach.financial_projections_review?.credibility_score }}/100)</h3>
                <p class="dim-text">{{ pitchCoach.financial_projections_review?.assessment }}</p>
                <ul class="bullet-list mt-10">
                  <li v-for="(imp, i) in pitchCoach.financial_projections_review?.improvements || []" :key="i">{{ imp }}</li>
                </ul>
              </div>
            </div>

            <div class="card mt-20">
              <h3>Simulated Investor Q&A</h3>
              <div v-for="(qa, i) in pitchCoach.simulated_investor_qa || []" :key="i" class="qa-item">
                <div class="qa-q">Q{{ i + 1 }}: {{ qa.question }}</div>
                <div class="muted">Why investors ask: {{ qa.why_investors_ask }}</div>
                <div class="qa-a"><strong>Strong Answer Framework:</strong> {{ qa.strong_answer_framework }}</div>
              </div>
            </div>
          </div>
        </section>

        <!-- TAB 3: INVESTOR MATCHING -->
        <section v-if="activeTab === 'investors'" class="panel">
          <div class="panel-top">
            <div>
              <h2>Investor Matching</h2>
              <p class="panel-sub">Thesis-aligned angels, VCs, and funds matched to your stage and sector.</p>
            </div>
            <button class="primary-btn no-print" :disabled="runningTask === 'investors'" @click="runInvestorMatch">
              {{ runningTask === 'investors' ? 'Matching Investors...' : 'Find Matching Investors' }}
            </button>
          </div>

          <div class="card mb-20 no-print">
            <div class="grid-3">
              <div>
                <label class="field-lbl">Target Round / Stage</label>
                <input v-model="investorPrefs.stage" class="field-control" placeholder="e.g., Pre-Seed, Seed" />
              </div>
              <div>
                <label class="field-lbl">Target Geography</label>
                <input v-model="investorPrefs.location" class="field-control" placeholder="e.g., US, Europe, India, Global" />
              </div>
              <div>
                <label class="field-lbl">Target Check Size / Raise</label>
                <input v-model="investorPrefs.raise_amount" class="field-control" placeholder="e.g., $500k - $1.5M" />
              </div>
            </div>
          </div>

          <div v-if="investorMatches.length === 0" class="empty-panel">
            Click <strong>Find Matching Investors</strong> to discover relevant angels, VCs, and funds.
          </div>

          <div v-else class="investor-grid">
            <div v-for="inv in investorMatches" :key="inv.id" class="investor-card">
              <div class="dim-head">
                <div>
                  <div class="inv-name">{{ inv.investor_name }}</div>
                  <div class="inv-firm">{{ inv.firm_name }} · {{ inv.investor_type }}</div>
                </div>
                <span class="score-pill mono" :class="scoreClass(inv.match_score)">{{ inv.match_score }}% Fit</span>
              </div>
              <div class="mini-bar">
                <div class="mini-bar-fill" :style="{ width: `${inv.match_score || 0}%` }"></div>
              </div>
              <div class="inv-tags">
                <span class="pill">{{ inv.stage_focus }}</span>
                <span class="pill">{{ inv.location }}</span>
                <span class="pill mono">{{ inv.check_size }}</span>
              </div>
              <p class="dim-text mt-10">{{ inv.rationale }}</p>
              <div v-if="inv.portfolio_examples?.length" class="muted mt-10">
                <strong>Portfolio:</strong> {{ inv.portfolio_examples.join(', ') }}
              </div>
              <div class="inv-actions no-print">
                <button class="primary-btn sm" @click="prepareOutreach(inv)">Draft Outreach →</button>
              </div>
            </div>
          </div>
        </section>

        <!-- TAB 4: INVESTOR OUTREACH -->
        <section v-if="activeTab === 'outreach'" class="panel">
          <div class="panel-top">
            <div>
              <h2>Investor Outreach</h2>
              <p class="panel-sub">Personalized cold emails, LinkedIn notes, warm intros, and follow-up sequences.</p>
            </div>
          </div>

          <div class="card mb-20 no-print">
            <div class="grid-3">
              <div>
                <label class="field-lbl">Investor Name</label>
                <input v-model="outreachForm.investor_name" class="field-control" placeholder="e.g., Sarah Chen" />
              </div>
              <div>
                <label class="field-lbl">Firm / Fund</label>
                <input v-model="outreachForm.firm_name" class="field-control" placeholder="e.g., Horizon Ventures" />
              </div>
              <div>
                <label class="field-lbl">Tone</label>
                <select v-model="outreachForm.tone" class="field-control">
                  <option value="concise_founder">Concise Founder</option>
                  <option value="data_driven">Data-Driven</option>
                  <option value="visionary">Visionary Narrative</option>
                </select>
              </div>
            </div>
            <div class="mt-10">
              <button class="primary-btn" :disabled="runningTask === 'outreach'" @click="generateOutreach">
                {{ runningTask === 'outreach' ? 'Drafting Outreach...' : 'Generate Personalized Outreach' }}
              </button>
            </div>
          </div>

          <div v-for="item in outreachHistory" :key="item.id" class="card mb-20">
            <div class="dim-head">
              <h3>{{ item.investor_name }} ({{ item.firm_name || 'Angel' }})</h3>
              <span class="pill mono">{{ new Date(item.created_at).toLocaleDateString() }}</span>
            </div>

            <div class="outreach-block">
              <div class="ob-head">
                <span class="mini-label">Cold Email — {{ item.outreach.cold_email?.subject }}</span>
                <button
                  class="copy-btn no-print"
                  @click="copyText(`email_${item.id}`, `Subject: ${item.outreach.cold_email?.subject}\n\n${item.outreach.cold_email?.body}`)"
                >
                  {{ copiedKey === `email_${item.id}` ? 'Copied!' : 'Copy Email' }}
                </button>
              </div>
              <div class="outreach-body">{{ item.outreach.cold_email?.body }}</div>
            </div>

            <div class="grid-2 mt-10">
              <div class="outreach-block">
                <div class="ob-head">
                  <span class="mini-label">LinkedIn Connection Note</span>
                  <button
                    class="copy-btn no-print"
                    @click="copyText(`li_${item.id}`, item.outreach.linkedin_connection_note)"
                  >
                    {{ copiedKey === `li_${item.id}` ? 'Copied!' : 'Copy' }}
                  </button>
                </div>
                <div class="outreach-body">{{ item.outreach.linkedin_connection_note }}</div>
              </div>
              <div class="outreach-block">
                <div class="ob-head">
                  <span class="mini-label">Warm Intro Blurb</span>
                  <button
                    class="copy-btn no-print"
                    @click="copyText(`warm_${item.id}`, item.outreach.warm_intro_blurb)"
                  >
                    {{ copiedKey === `warm_${item.id}` ? 'Copied!' : 'Copy' }}
                  </button>
                </div>
                <div class="outreach-body">{{ item.outreach.warm_intro_blurb }}</div>
              </div>
            </div>

            <div class="grid-2 mt-10">
              <div class="outreach-block">
                <div class="ob-head">
                  <span class="mini-label">Follow-up #1</span>
                  <button
                    class="copy-btn no-print"
                    @click="copyText(`f1_${item.id}`, item.outreach.follow_up_1)"
                  >
                    {{ copiedKey === `f1_${item.id}` ? 'Copied!' : 'Copy' }}
                  </button>
                </div>
                <div class="outreach-body">{{ item.outreach.follow_up_1 }}</div>
              </div>
              <div class="outreach-block">
                <div class="ob-head">
                  <span class="mini-label">Follow-up #2</span>
                  <button
                    class="copy-btn no-print"
                    @click="copyText(`f2_${item.id}`, item.outreach.follow_up_2)"
                  >
                    {{ copiedKey === `f2_${item.id}` ? 'Copied!' : 'Copy' }}
                  </button>
                </div>
                <div class="outreach-body">{{ item.outreach.follow_up_2 }}</div>
              </div>
            </div>
          </div>
        </section>

        <!-- TAB 5: INVESTOR INTELLIGENCE -->
        <section v-if="activeTab === 'intelligence'" class="panel">
          <div class="panel-top">
            <div>
              <h2>Investor Intelligence (Due Diligence)</h2>
              <p class="panel-sub">Institutional IC memo, 7-dimension scoring, risk matrix, and diligence questions.</p>
            </div>
            <button class="primary-btn no-print" :disabled="runningTask === 'intelligence'" @click="runInvestorIntelligence">
              {{ runningTask === 'intelligence' ? 'Running Due Diligence...' : (investorIntel ? 'Re-run Due Diligence' : 'Run Due Diligence') }}
            </button>
          </div>

          <div v-if="!investorIntel" class="empty-panel">
            Click <strong>Run Due Diligence</strong> to generate an institutional IC memo and 7-axis diligence radar.
          </div>

          <div v-else>
            <div class="hero-report-grid">
              <div class="obsidian-verdict-card">
                <div class="verdict-top">
                  <div class="big-score mono">{{ investorIntel.conviction_score }}<span>/100</span></div>
                  <span class="verdict-pill">{{ investorIntel.investment_recommendation }}</span>
                </div>
                <p class="exec-summary">{{ investorIntel.executive_memo }}</p>
              </div>
              <div class="card radar-card">
                <SpectrumRadar :items="intelRadarItems" :size="320" accent-color="#8b5cf6" />
              </div>
            </div>

            <div class="grid-2 mt-20">
              <div v-for="(val, key) in investorIntel.dimensions || {}" :key="key" class="card">
                <div class="dim-head">
                  <h3>{{ formatKey(key) }}</h3>
                  <span class="score-pill mono" :class="scoreClass(val.score)">{{ val.score }}/100</span>
                </div>
                <div class="mini-bar">
                  <div class="mini-bar-fill violet" :style="{ width: `${val.score || 0}%` }"></div>
                </div>
                <p class="dim-text">{{ val.assessment }}</p>
              </div>
            </div>

            <div class="card mt-20">
              <h3>Risk Matrix</h3>
              <div v-for="(rm, i) in investorIntel.risk_matrix || []" :key="i" class="risk-row">
                <span class="pill">{{ rm.category }}</span>
                <span class="sev-badge" :class="(rm.severity || '').toLowerCase()">{{ rm.severity }}</span>
                <div><strong>{{ rm.risk }}</strong> — <em>Mitigation:</em> {{ rm.mitigation }}</div>
              </div>
            </div>

            <div class="card mt-20">
              <h3>Data-Room Diligence Questions</h3>
              <ul class="bullet-list">
                <li v-for="(q, i) in investorIntel.diligence_questions || []" :key="i">{{ q }}</li>
              </ul>
            </div>
          </div>
        </section>

        <!-- TAB 6: MULTI-AGENT SIMULATION -->
        <section v-if="activeTab === 'agents'" class="panel">
          <div class="panel-top">
            <div>
              <h2>6-Agent Startup War Room</h2>
              <p class="panel-sub">Specialized AI agents challenge assumptions and debate strategy across rounds.</p>
            </div>
          </div>

          <div class="card mb-20 no-print">
            <label class="field-lbl">Strategic Question or Assumption to Stress-Test</label>
            <textarea
              v-model="agentQuestion"
              rows="2"
              class="field-control"
              placeholder="e.g., Will enterprise buyers pay $500/mo for this, or will incumbents copy it within 6 months?"
            ></textarea>
            <div class="mt-10">
              <button class="primary-btn" :disabled="runningTask === 'agents'" @click="runAgentSim">
                {{ runningTask === 'agents' ? 'Agents Debating (Round 1 & 2)...' : 'Launch 6-Agent Debate' }}
              </button>
            </div>
          </div>

          <div v-for="sim in agentSimulations" :key="sim.id" class="card mb-20">
            <div class="dim-head">
              <h3>{{ sim.title }}</h3>
              <span class="score-pill mono" :class="scoreClass(sim.result.synthesis?.overall_viability_score)">
                Viability: {{ sim.result.synthesis?.overall_viability_score ?? '-' }}/100
              </span>
            </div>

            <div class="mini-label mt-10">Round 1 · Independent Agent Stances</div>
            <div class="grid-2 mt-10">
              <div v-for="a in sim.result.round_1 || []" :key="a.agent_id" class="agent-card">
                <div class="dim-head">
                  <div class="agent-id-row">
                    <span class="agent-dot" :class="a.agent_id"></span>
                    <strong>{{ a.agent_name }}</strong>
                  </div>
                  <span class="stance-pill" :class="(a.stance || '').toLowerCase()">
                    {{ a.stance }} · {{ a.confidence_score }}
                  </span>
                </div>
                <p class="dim-text mt-10">{{ a.opening_statement }}</p>
                <div class="challenge-note mt-10"><strong>Challenges:</strong> {{ a.key_challenge }}</div>
              </div>
            </div>

            <div class="mini-label mt-20">Round 2 · Cross-Examination Thread</div>
            <div class="debate-thread">
              <div v-for="(d, idx) in sim.result.round_2_debate || []" :key="idx" class="debate-line">
                <strong>{{ d.speaker_name }}</strong> <span class="muted">→ {{ d.responding_to }}</span>
                <p class="dim-text">{{ d.argument }}</p>
              </div>
            </div>

            <div class="rewrite-box mt-20">
              <strong>Consensus Strategy:</strong> {{ sim.result.synthesis?.recommended_strategy }}
            </div>
          </div>
        </section>

        <!-- TAB 7: FUTURE SCENARIO SIMULATION -->
        <section v-if="activeTab === 'scenarios'" class="panel">
          <div class="panel-top">
            <div>
              <h2>Future Scenario Simulation</h2>
              <p class="panel-sub">Inject market shocks and strategic decisions to model Best, Base, and Bear outcomes.</p>
            </div>
          </div>

          <div class="card mb-20 no-print">
            <div class="grid-3">
              <div>
                <label class="field-lbl">Scenario Preset</label>
                <select v-model="scenarioForm.type" class="field-control">
                  <option value="competitor_entry">Major Competitor Entry</option>
                  <option value="pricing_change">Pricing Model / Price Change</option>
                  <option value="funding_delay">Fundraising Delay (6+ Months)</option>
                  <option value="market_expansion">New Market / Geographic Expansion</option>
                  <option value="demand_shift">Customer Demand Shift</option>
                  <option value="custom">Custom Scenario</option>
                </select>
              </div>
              <div>
                <label class="field-lbl">Shock Severity</label>
                <select v-model="scenarioForm.severity" class="field-control">
                  <option value="Moderate">Moderate</option>
                  <option value="High">High</option>
                  <option value="Extreme">Extreme</option>
                </select>
              </div>
              <div>
                <label class="field-lbl">Time Horizon</label>
                <select v-model="scenarioForm.horizon" class="field-control">
                  <option value="3 months">3 Months</option>
                  <option value="6 months">6 Months</option>
                  <option value="12 months">12 Months</option>
                </select>
              </div>
            </div>
            <div class="mt-10">
              <label class="field-lbl">Scenario Details / Variables</label>
              <textarea
                v-model="scenarioForm.notes"
                rows="2"
                class="field-control"
                placeholder="e.g., Incumbent launches a free tier, or we raise prices by 40% while Seed round slips 6 months"
              ></textarea>
            </div>
            <div class="mt-10">
              <button class="primary-btn" :disabled="runningTask === 'scenario'" @click="runScenarioSim">
                {{ runningTask === 'scenario' ? 'Simulating Scenario...' : 'Simulate Future Scenario' }}
              </button>
            </div>
          </div>

          <div v-for="sim in scenarioSimulations" :key="sim.id" class="card mb-20">
            <h3>{{ sim.result.scenario_title || sim.title }}</h3>
            <p class="dim-text mt-10">{{ sim.result.executive_forecast }}</p>

            <div class="kpi-chips mt-10">
              <div class="kpi-chip"><strong>Runway:</strong> {{ sim.result.kpi_impacts?.runway_impact }}</div>
              <div class="kpi-chip"><strong>CAC/LTV:</strong> {{ sim.result.kpi_impacts?.cac_ltv_impact }}</div>
              <div class="kpi-chip"><strong>Growth:</strong> {{ sim.result.kpi_impacts?.growth_velocity_impact }}</div>
              <div class="kpi-chip"><strong>Burn:</strong> {{ sim.result.kpi_impacts?.burn_and_margin_impact }}</div>
            </div>

            <div class="grid-3 mt-20">
              <div class="outcome-card best">
                <div class="oc-head">
                  <strong>Best Case</strong>
                  <span class="mono">{{ sim.result.outcomes?.best_case?.probability }}</span>
                </div>
                <p class="dim-text">{{ sim.result.outcomes?.best_case?.narrative }}</p>
              </div>
              <div class="outcome-card base">
                <div class="oc-head">
                  <strong>Base Case</strong>
                  <span class="mono">{{ sim.result.outcomes?.base_case?.probability }}</span>
                </div>
                <p class="dim-text">{{ sim.result.outcomes?.base_case?.narrative }}</p>
              </div>
              <div class="outcome-card bear">
                <div class="oc-head">
                  <strong>Bear Case</strong>
                  <span class="mono">{{ sim.result.outcomes?.bear_case?.probability }}</span>
                </div>
                <p class="dim-text">{{ sim.result.outcomes?.bear_case?.narrative }}</p>
              </div>
            </div>

            <div class="mt-20">
              <div class="mini-label">Recommended Horizon Playbook</div>
              <div v-for="(st, idx) in sim.result.recommended_strategies || []" :key="idx" class="rec-row">
                <span class="pill mono">{{ st.horizon }}</span>
                <div><strong>{{ st.action }}</strong> — {{ st.rationale }}</div>
              </div>
            </div>
          </div>
        </section>
      </main>
    </div>
  </div>
</template>

<script setup>
import { computed, nextTick, onMounted, onUnmounted, reactive, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { gsap } from 'gsap'
import { startupApi } from '../api/startup'
import SpectrumRadar from '../components/SpectrumRadar.vue'
import ApiConfigModal from '../components/ApiConfigModal.vue'

const route = useRoute()
const router = useRouter()
const wsRoot = ref(null)
let gsapCtx = null
const apiModalOpen = ref(false)
const startupId = computed(() => route.params.startupId)

const loading = ref(true)
const loadError = ref('')
const actionError = ref('')
const runningTask = ref('')
const activeTab = ref('overview')
const selectedSlideIdx = ref(0)
const copiedKey = ref('')

const workspace = ref(null)
const editablePrompt = ref('')
const pitchFocusNotes = ref('')
const agentQuestion = ref('')

const investorPrefs = reactive({
  stage: '',
  location: '',
  raise_amount: ''
})

const outreachForm = reactive({
  id: '',
  investor_name: '',
  firm_name: '',
  rationale: '',
  tone: 'concise_founder'
})

const scenarioForm = reactive({
  type: 'competitor_entry',
  severity: 'High',
  horizon: '6 months',
  notes: ''
})

const startup = computed(() => workspace.value?.startup || {})
const documents = computed(() => workspace.value?.documents || [])
const analyzer = computed(() => workspace.value?.analyses?.latest?.analyzer?.result || null)
const pitchCoach = computed(() => workspace.value?.analyses?.latest?.pitch_coach?.result || null)
const investorIntel = computed(() => workspace.value?.analyses?.latest?.investor_intelligence?.result || null)
const investorMatches = computed(() => workspace.value?.investor_matches || [])
const outreachHistory = computed(() => workspace.value?.investor_outreach || [])
const agentSimulations = computed(() => (workspace.value?.simulations || []).filter(s => s.sim_type === 'multi_agent'))
const scenarioSimulations = computed(() => (workspace.value?.simulations || []).filter(s => s.sim_type === 'scenario'))

const latestAgentScore = computed(() => {
  return agentSimulations.value[0]?.result?.synthesis?.overall_viability_score ?? null
})

const tabs = computed(() => [
  { id: 'overview', label: 'Workspace Inputs', badge: documents.value.length || null },
  { id: 'analyzer', label: 'Startup Analyzer', badge: analyzer.value?.readiness_score ?? null },
  { id: 'pitch', label: 'AI Pitch Coach', badge: pitchCoach.value?.investor_readiness_score ?? null },
  { id: 'investors', label: 'Investor Matching', badge: investorMatches.value.length || null },
  { id: 'outreach', label: 'Investor Outreach', badge: outreachHistory.value.length || null },
  { id: 'intelligence', label: 'Investor Intelligence', badge: investorIntel.value?.conviction_score ?? null },
  { id: 'agents', label: 'Multi-Agent Sim', badge: agentSimulations.value.length || null },
  { id: 'scenarios', label: 'Future Scenarios', badge: scenarioSimulations.value.length || null }
])

const activeSlide = computed(() => {
  const slides = pitchCoach.value?.slide_by_slide || []
  return slides[selectedSlideIdx.value] || slides[0] || null
})

const analyzerDimensions = computed(() => {
  if (!analyzer.value) return []
  return [
    { key: 'problem', label: 'Problem', score: analyzer.value.problem?.score, text: analyzer.value.problem?.analysis },
    { key: 'solution', label: 'Solution', score: analyzer.value.solution?.score, text: analyzer.value.solution?.analysis },
    { key: 'market', label: 'Market', score: analyzer.value.market?.score, text: analyzer.value.market?.tam_sam_som_assessment },
    { key: 'competitors', label: 'Moat', score: analyzer.value.competitors?.score, text: analyzer.value.competitors?.landscape },
    { key: 'customers', label: 'Customers', score: analyzer.value.customers?.score, text: analyzer.value.customers?.icp },
    { key: 'business_model', label: 'Economics', score: analyzer.value.business_model?.score, text: analyzer.value.business_model?.revenue_streams },
    { key: 'scalability', label: 'Scalability', score: analyzer.value.scalability?.score, text: analyzer.value.scalability?.analysis },
    { key: 'product_market_fit', label: 'PMF', score: analyzer.value.product_market_fit?.score, text: analyzer.value.product_market_fit?.evidence_and_gaps }
  ]
})

const analyzerRadarItems = computed(() => {
  return analyzerDimensions.value.map(d => ({ label: d.label, score: d.score || 0 }))
})

const intelRadarItems = computed(() => {
  const dims = investorIntel.value?.dimensions || {}
  const shortMap = {
    founding_team: 'Team',
    market_opportunity: 'Market',
    business_model: 'Model',
    financial_sustainability: 'Finance',
    competition_and_moat: 'Moat',
    technology_and_prototype: 'Tech',
    scalability: 'Scale'
  }
  return Object.entries(dims).map(([k, v]) => ({
    label: shortMap[k] || formatKey(k),
    score: v?.score || 0
  }))
})

function scoreClass(score) {
  if (score === null || score === undefined) return ''
  const n = Number(score)
  if (n >= 75) return 'high'
  if (n >= 55) return 'mid'
  return 'low'
}

function formatKey(key) {
  return String(key).replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase())
}

function printReport() {
  window.print()
}

async function copyText(key, text) {
  if (!text) return
  try {
    await navigator.clipboard.writeText(text)
    copiedKey.value = key
    setTimeout(() => {
      if (copiedKey.value === key) copiedKey.value = ''
    }, 1800)
  } catch (err) {
    console.error('Copy failed', err)
  }
}

async function fetchWorkspace() {
  loading.value = true
  loadError.value = ''
  try {
    const res = await startupApi.getWorkspace(startupId.value)
    workspace.value = res.data
    editablePrompt.value = res.data?.startup?.custom_prompt || ''
  } catch (err) {
    loadError.value = err.message || 'Failed to load workspace'
  } finally {
    loading.value = false
  }
}

async function refreshQuiet() {
  const res = await startupApi.getWorkspace(startupId.value)
  workspace.value = res.data
}

async function handleAddDocs(e) {
  const files = Array.from(e.target.files || [])
  if (!files.length) return
  actionError.value = ''
  try {
    const fd = new FormData()
    for (const f of files) fd.append('files', f)
    const res = await startupApi.uploadDocuments(startupId.value, fd)
    workspace.value = res.data
  } catch (err) {
    actionError.value = err.message || 'Failed to upload documents'
  } finally {
    e.target.value = ''
  }
}

async function savePrompt() {
  actionError.value = ''
  try {
    const res = await startupApi.updateWorkspace(startupId.value, { custom_prompt: editablePrompt.value })
    workspace.value = res.data
  } catch (err) {
    actionError.value = err.message || 'Failed to save prompt'
  }
}

async function runAnalyzer() {
  runningTask.value = 'analyzer'
  actionError.value = ''
  try {
    await startupApi.runAnalyzer(startupId.value)
    await refreshQuiet()
  } catch (err) {
    actionError.value = err.message || 'Startup Analyzer failed'
  } finally {
    runningTask.value = ''
  }
}

async function runAndSwitch(tab) {
  activeTab.value = tab
  await runAnalyzer()
}

async function runPitchCoach() {
  runningTask.value = 'pitch'
  actionError.value = ''
  try {
    await startupApi.runPitchCoach(startupId.value, pitchFocusNotes.value)
    selectedSlideIdx.value = 0
    await refreshQuiet()
  } catch (err) {
    actionError.value = err.message || 'AI Pitch Coach failed'
  } finally {
    runningTask.value = ''
  }
}

async function runInvestorMatch() {
  runningTask.value = 'investors'
  actionError.value = ''
  try {
    await startupApi.matchInvestors(startupId.value, { ...investorPrefs })
    await refreshQuiet()
  } catch (err) {
    actionError.value = err.message || 'Investor Matching failed'
  } finally {
    runningTask.value = ''
  }
}

function prepareOutreach(inv) {
  outreachForm.id = inv.id
  outreachForm.investor_name = inv.investor_name
  outreachForm.firm_name = inv.firm_name
  outreachForm.rationale = inv.rationale
  activeTab.value = 'outreach'
}

async function generateOutreach() {
  runningTask.value = 'outreach'
  actionError.value = ''
  try {
    await startupApi.generateOutreach(
      startupId.value,
      {
        id: outreachForm.id,
        investor_name: outreachForm.investor_name,
        firm_name: outreachForm.firm_name,
        rationale: outreachForm.rationale
      },
      outreachForm.tone
    )
    await refreshQuiet()
  } catch (err) {
    actionError.value = err.message || 'Outreach generation failed'
  } finally {
    runningTask.value = ''
  }
}

async function runInvestorIntelligence() {
  runningTask.value = 'intelligence'
  actionError.value = ''
  try {
    await startupApi.runInvestorIntelligence(startupId.value)
    await refreshQuiet()
  } catch (err) {
    actionError.value = err.message || 'Investor Intelligence failed'
  } finally {
    runningTask.value = ''
  }
}

async function runAgentSim() {
  runningTask.value = 'agents'
  actionError.value = ''
  try {
    await startupApi.runMultiAgentSimulation(startupId.value, agentQuestion.value, 2)
    await refreshQuiet()
  } catch (err) {
    actionError.value = err.message || 'Multi-Agent Simulation failed'
  } finally {
    runningTask.value = ''
  }
}

async function runScenarioSim() {
  runningTask.value = 'scenario'
  actionError.value = ''
  try {
    await startupApi.runScenarioSimulation(startupId.value, scenarioForm.type, {
      severity: scenarioForm.severity,
      horizon: scenarioForm.horizon,
      notes: scenarioForm.notes
    })
    await refreshQuiet()
  } catch (err) {
    actionError.value = err.message || 'Scenario Simulation failed'
  } finally {
    runningTask.value = ''
  }
}

function animateActivePanel() {
  if (!wsRoot.value || !gsapCtx) return
  gsapCtx.add(() => {
    const mm = gsap.matchMedia()
    mm.add('(prefers-reduced-motion: no-preference)', () => {
      gsap.from('.ws-main .panel > *', {
        autoAlpha: 0,
        y: 14,
        stagger: 0.04,
        duration: 0.32,
        ease: 'power2.out',
        clearProps: 'all'
      })
    })
  })
}

watch(activeTab, async () => {
  await nextTick()
  animateActivePanel()
})

onMounted(async () => {
  await fetchWorkspace()
  await nextTick()
  if (!wsRoot.value) return
  gsapCtx = gsap.context(() => {
    const mm = gsap.matchMedia()
    mm.add('(prefers-reduced-motion: no-preference)', () => {
      gsap.from('.sidebar .tab-btn', {
        autoAlpha: 0,
        x: -10,
        stagger: 0.03,
        duration: 0.3,
        ease: 'power2.out',
        clearProps: 'all'
      })
      animateActivePanel()
    })
  }, wsRoot.value)
})

onUnmounted(() => {
  gsapCtx?.revert()
})
</script>

<style scoped>
.ws-shell {
  min-height: 100vh;
  background: var(--bg-surface);
}

.navbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 14px 28px;
  background: var(--bg-obsidian);
  color: #ffffff;
  position: sticky;
  top: 0;
  z-index: 25;
}

.nav-left {
  display: flex;
  align-items: center;
  gap: 12px;
}

.nav-brand {
  display: flex;
  align-items: center;
  gap: 10px;
  font-family: 'Space Grotesk', sans-serif;
  font-weight: 700;
  font-size: 15px;
  letter-spacing: 0.05em;
  cursor: pointer;
}

.brand-icon {
  width: 28px;
  height: 28px;
}

.sep {
  color: #475569;
}

.ws-title-crumb {
  font-weight: 600;
  font-size: 14px;
  color: #cbd5e1;
}

.nav-actions {
  display: flex;
  gap: 10px;
}

.ghost-btn {
  background: rgba(255, 255, 255, 0.08);
  color: #e2e8f0;
  border: 1px solid rgba(255, 255, 255, 0.14);
  border-radius: var(--radius-sm);
  padding: 7px 14px;
  font-size: 12px;
  font-weight: 600;
  cursor: pointer;
}

.ghost-btn:hover {
  background: rgba(255, 255, 255, 0.15);
}

.ws-layout {
  display: grid;
  grid-template-columns: 260px 1fr;
  min-height: calc(100vh - 57px);
}

.sidebar {
  background: #ffffff;
  border-right: 1px solid var(--border-subtle);
  padding: 24px 16px;
}

.startup-summary {
  padding-bottom: 16px;
  border-bottom: 1px solid var(--border-subtle);
  margin-bottom: 16px;
}

.s-name {
  font-family: 'Space Grotesk', sans-serif;
  font-size: 18px;
  font-weight: 700;
}

.s-meta {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  color: var(--text-muted);
  margin-top: 6px;
}

.stage-pill {
  background: #f1f5f9;
  color: #0f172a;
  font-weight: 600;
  padding: 2px 7px;
  border-radius: 4px;
  font-size: 11px;
}

.s-loc {
  font-size: 12px;
  color: var(--text-muted);
  margin-top: 4px;
}

.tab-list {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.tab-btn {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px 12px;
  border: none;
  border-radius: var(--radius-sm);
  background: transparent;
  text-align: left;
  font-size: 13px;
  font-weight: 500;
  color: var(--text-secondary);
  cursor: pointer;
}

.tab-btn:hover {
  background: #f1f5f9;
  color: var(--text-primary);
}

.tab-btn.active {
  background: var(--bg-obsidian);
  color: #ffffff;
  font-weight: 600;
}

.tab-badge {
  font-size: 11px;
  padding: 1px 7px;
  border-radius: 999px;
  background: rgba(15, 23, 42, 0.08);
}

.tab-btn.active .tab-badge {
  background: rgba(255, 90, 54, 0.25);
  color: #ff8a6d;
}

.ws-main {
  padding: 28px 36px 64px;
  max-width: 1160px;
}

.scorecard-strip {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 12px;
  margin-bottom: 24px;
}

.sc-item {
  background: #ffffff;
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-md);
  padding: 14px 16px;
  cursor: pointer;
  box-shadow: var(--shadow-sm);
  transition: border-color 0.15s ease;
}

.sc-item:hover {
  border-color: var(--accent-coral);
}

.sc-lbl {
  display: block;
  font-size: 11px;
  font-weight: 600;
  color: var(--text-muted);
  margin-bottom: 4px;
}

.sc-val {
  font-size: 22px;
  font-weight: 700;
  color: var(--text-primary);
}

.sc-val.high { color: #059669; }
.sc-val.mid { color: #d97706; }
.sc-val.low { color: #dc2626; }

.panel-top {
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
  margin-bottom: 20px;
  gap: 16px;
}

.panel-sub {
  font-size: 13px;
  color: var(--text-secondary);
  margin-top: 2px;
}

h2 {
  font-size: 24px;
  font-weight: 700;
}

h3 {
  font-size: 16px;
  font-weight: 700;
  margin-bottom: 8px;
}

.primary-btn {
  background: var(--bg-obsidian);
  color: #ffffff;
  border: none;
  border-radius: var(--radius-sm);
  padding: 10px 18px;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
}

.primary-btn.sm {
  padding: 7px 14px;
  font-size: 12px;
}

.primary-btn:hover:not(:disabled) {
  background: var(--accent-coral);
}

.primary-btn:disabled {
  opacity: 0.45;
  cursor: not-allowed;
}

.secondary-btn {
  background: #ffffff;
  border: 1px solid var(--border-strong);
  border-radius: var(--radius-sm);
  padding: 8px 14px;
  font-size: 12px;
  font-weight: 600;
  cursor: pointer;
}

.card {
  background: var(--bg-card);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-md);
  box-shadow: var(--shadow-sm);
  padding: 20px;
}

.hero-report-grid {
  display: grid;
  grid-template-columns: 1.25fr 0.95fr;
  gap: 16px;
}

.obsidian-verdict-card {
  background: var(--bg-obsidian);
  color: #ffffff;
  border-radius: var(--radius-md);
  padding: 24px;
  display: flex;
  flex-direction: column;
  justify-content: center;
}

.verdict-top {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-bottom: 14px;
}

.big-score {
  font-size: 44px;
  font-weight: 700;
  color: var(--accent-coral);
  line-height: 1;
}

.big-score span {
  font-size: 16px;
  color: #94a3b8;
}

.verdict-pill {
  background: rgba(255, 90, 54, 0.16);
  border: 1px solid rgba(255, 90, 54, 0.4);
  color: #ff8a6d;
  padding: 4px 10px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 600;
}

.exec-summary {
  font-size: 14px;
  line-height: 1.65;
  color: #cbd5e1;
}

.radar-card {
  display: flex;
  align-items: center;
  justify-content: center;
}

.grid-2 {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
}

.grid-3 {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 14px;
}

.mt-10 { margin-top: 10px; }
.mt-20 { margin-top: 20px; }
.mb-20 { margin-bottom: 20px; }

.dim-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 10px;
}

.score-pill {
  background: #f1f5f9;
  color: #0f172a;
  padding: 3px 9px;
  border-radius: 999px;
  font-size: 11px;
  font-weight: 700;
}

.score-pill.high { background: #ecfdf5; color: #047857; }
.score-pill.mid { background: #fffbeb; color: #b45309; }
.score-pill.low { background: #fef2f2; color: #b91c1c; }

.mini-bar {
  height: 5px;
  background: #f1f5f9;
  border-radius: 999px;
  overflow: hidden;
  margin: 8px 0 10px;
}

.mini-bar-fill {
  height: 100%;
  background: var(--accent-coral);
  border-radius: 999px;
}

.mini-bar-fill.violet {
  background: var(--accent-violet);
}

.dim-text {
  font-size: 13px;
  color: var(--text-secondary);
  line-height: 1.6;
}

.url-pill {
  background: #f1f5f9;
  padding: 7px 10px;
  border-radius: var(--radius-sm);
  font-size: 12px;
  word-break: break-all;
  margin-bottom: 10px;
}

.muted {
  color: var(--text-muted);
  font-size: 13px;
}

.warn-text {
  color: #b45309;
  font-size: 12px;
}

.meta-block {
  display: flex;
  flex-direction: column;
  gap: 6px;
  font-size: 13px;
}

.card-header-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.upload-inline-btn {
  background: var(--bg-obsidian);
  color: #ffffff;
  border-radius: var(--radius-sm);
  padding: 6px 12px;
  font-size: 12px;
  font-weight: 600;
  cursor: pointer;
}

.doc-item {
  border-top: 1px solid var(--border-subtle);
  padding: 12px 0;
}

.doc-title-row {
  display: flex;
  align-items: center;
  gap: 8px;
}

.doc-preview {
  font-size: 12px;
  color: var(--text-muted);
  margin-top: 6px;
}

.pill {
  background: #f1f5f9;
  color: #334155;
  padding: 2px 8px;
  border-radius: 999px;
  font-size: 11px;
  font-weight: 600;
}

.field-control {
  width: 100%;
  padding: 9px 12px;
  border: 1px solid var(--border-strong);
  border-radius: var(--radius-sm);
  font-size: 13px;
  background: #ffffff;
}

.field-lbl {
  display: block;
  font-size: 12px;
  font-weight: 600;
  color: var(--text-secondary);
  margin-bottom: 5px;
}

.empty-panel {
  background: #ffffff;
  border: 1px dashed var(--border-strong);
  border-radius: var(--radius-md);
  padding: 40px;
  text-align: center;
  color: var(--text-muted);
  font-size: 14px;
}

.bullet-list {
  padding-left: 18px;
  font-size: 13px;
  color: var(--text-secondary);
  line-height: 1.65;
}

.risk-row,
.rec-row {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  padding: 9px 0;
  border-top: 1px solid var(--border-subtle);
  font-size: 13px;
}

.sev-badge {
  padding: 2px 8px;
  border-radius: 999px;
  font-size: 11px;
  font-weight: 700;
  background: #fef3c7;
  color: #92400e;
}

.sev-badge.high {
  background: #fee2e2;
  color: #991b1b;
}

.slide-master-detail {
  display: grid;
  grid-template-columns: 260px 1fr;
  gap: 16px;
  margin-top: 12px;
}

.slide-rail {
  display: flex;
  flex-direction: column;
  gap: 6px;
  max-height: 400px;
  overflow-y: auto;
}

.slide-nav-btn {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 9px 10px;
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-sm);
  background: #f8fafc;
  text-align: left;
  font-size: 12px;
  cursor: pointer;
}

.slide-nav-btn.active {
  background: var(--bg-obsidian);
  color: #ffffff;
  border-color: var(--bg-obsidian);
}

.slide-nav-title {
  flex: 1;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  font-weight: 500;
}

.slide-detail-pane {
  background: #f8fafc;
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-md);
  padding: 18px;
}

.mini-label {
  font-size: 11px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  color: var(--text-muted);
  margin-bottom: 4px;
}

.rewrite-box {
  background: #fff7ed;
  border-left: 3px solid var(--accent-coral);
  padding: 12px 14px;
  border-radius: 0 var(--radius-sm) var(--radius-sm) 0;
  font-size: 13px;
}

.qa-item {
  border-top: 1px solid var(--border-subtle);
  padding: 14px 0;
}

.qa-q {
  font-weight: 700;
  font-size: 14px;
  margin-bottom: 4px;
}

.qa-a {
  margin-top: 6px;
  font-size: 13px;
  color: var(--text-secondary);
}

.investor-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
}

.investor-card {
  background: #ffffff;
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-md);
  padding: 18px;
  box-shadow: var(--shadow-sm);
}

.inv-name {
  font-family: 'Space Grotesk', sans-serif;
  font-size: 17px;
  font-weight: 700;
}

.inv-firm {
  font-size: 12px;
  color: var(--accent-coral);
  font-weight: 600;
}

.inv-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-top: 6px;
}

.inv-actions {
  margin-top: 14px;
  display: flex;
  justify-content: flex-end;
}

.outreach-block {
  margin-top: 12px;
  background: #f8fafc;
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-sm);
  padding: 12px;
}

.ob-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 6px;
}

.copy-btn {
  background: #ffffff;
  border: 1px solid var(--border-strong);
  border-radius: 4px;
  padding: 3px 9px;
  font-size: 11px;
  font-weight: 600;
  cursor: pointer;
}

.copy-btn:hover {
  border-color: var(--accent-coral);
  color: var(--accent-coral);
}

.outreach-body {
  white-space: pre-wrap;
  font-size: 13px;
  line-height: 1.55;
  color: var(--text-primary);
}

.agent-card {
  background: #f8fafc;
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-md);
  padding: 14px;
}

.agent-id-row {
  display: flex;
  align-items: center;
  gap: 8px;
}

.agent-dot {
  width: 9px;
  height: 9px;
  border-radius: 50%;
  background: #64748b;
}

.agent-dot.customer { background: #10b981; }
.agent-dot.competitor { background: #ef4444; }
.agent-dot.investor { background: #8b5cf6; }
.agent-dot.financial { background: #f59e0b; }
.agent-dot.marketing { background: #ec4899; }
.agent-dot.industry { background: #3b82f6; }

.stance-pill {
  font-size: 11px;
  font-weight: 600;
  padding: 2px 8px;
  border-radius: 999px;
  background: #e2e8f0;
}

.stance-pill.bullish { background: #ecfdf5; color: #047857; }
.stance-pill.cautious { background: #fffbeb; color: #b45309; }
.stance-pill.skeptical,
.stance-pill.critical { background: #fef2f2; color: #b91c1c; }

.challenge-note {
  font-size: 12px;
  color: var(--text-muted);
}

.debate-thread {
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin-top: 8px;
}

.debate-line {
  padding: 10px 14px;
  border-left: 3px solid var(--accent-violet);
  background: #f8fafc;
  border-radius: 0 var(--radius-sm) var(--radius-sm) 0;
}

.kpi-chips {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px;
}

.kpi-chip {
  background: #f8fafc;
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-sm);
  padding: 10px 12px;
  font-size: 12px;
}

.outcome-card {
  border-radius: var(--radius-md);
  padding: 14px;
  border: 1px solid var(--border-subtle);
}

.outcome-card.best { background: #ecfdf5; border-color: #a7f3d0; }
.outcome-card.base { background: #f8fafc; border-color: #cbd5e1; }
.outcome-card.bear { background: #fef2f2; border-color: #fecaca; }

.oc-head {
  display: flex;
  justify-content: space-between;
  margin-bottom: 6px;
  font-size: 13px;
}

.error-banner {
  background: #fef2f2;
  border: 1px solid #fecaca;
  border-radius: var(--radius-sm);
  color: #b91c1c;
  padding: 12px 16px;
  margin-bottom: 20px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 13px;
}

.close-err {
  background: none;
  border: none;
  font-size: 18px;
  cursor: pointer;
}

.center-state {
  padding: 80px;
  text-align: center;
  font-size: 15px;
}

.center-state.error {
  color: #b91c1c;
}

@media (max-width: 960px) {
  .ws-layout,
  .hero-report-grid,
  .slide-master-detail,
  .scorecard-strip,
  .grid-2,
  .grid-3,
  .investor-grid,
  .kpi-chips {
    grid-template-columns: 1fr;
  }
}
</style>
