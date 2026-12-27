<template>
  <div ref="wsRoot" class="ws-shell">
    <nav class="navbar">
      <div class="nav-left">
        <div class="nav-brand" @click="router.push('/')">
          <svg class="brand-icon" viewBox="0 0 64 64" fill="none">
            <rect width="64" height="64" rx="12" fill="#0D0D0F" />
            <polygon points="32,12 52,48 12,48" stroke="#FFFFFF" stroke-width="3" fill="none" />
            <line x1="6" y1="34" x2="25" y2="34" stroke="#FF6B2C" stroke-width="3" />
            <line x1="39" y1="30" x2="58" y2="24" stroke="#FF6B2C" stroke-width="2.5" />
            <line x1="41" y1="35" x2="58" y2="35" stroke="#FFB800" stroke-width="2.5" />
            <line x1="43" y1="40" x2="58" y2="46" stroke="#10B981" stroke-width="2.5" />
            <circle cx="32" cy="34" r="4" fill="#FF6B2C" />
          </svg>
          <span>SEED SPECTROMETER</span>
        </div>
        <span class="sep">/</span>
        <span class="ws-title-crumb">{{ startup?.name || 'Loading...' }}</span>
      </div>
      <div class="nav-actions">
        <button class="secondary-btn" @click="router.push('/')">← All Workspaces</button>
      </div>
    </nav>

    <div v-if="loading" class="center-state">Loading Unified Startup Workspace...</div>
    <div v-else-if="loadError" class="center-state error">{{ loadError }}</div>

    <div v-else class="ws-layout">
      <!-- Sidebar Navigation -->
      <aside class="sidebar">
        <div class="startup-summary">
          <div class="s-name">{{ startup.name }}</div>
          <div class="s-meta">
            {{ startup.industry || 'General' }} · {{ startup.stage || 'Early Stage' }}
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
            <span class="tab-num">{{ tab.num }}</span>
            <span>{{ tab.label }}</span>
          </button>
        </div>
      </aside>

      <!-- Main Workspace Panel -->
      <main class="ws-main">
        <div v-if="actionError" class="error-banner">
          {{ actionError }}
          <button class="close-err" @click="actionError = ''">×</button>
        </div>

        <!-- TAB 0: OVERVIEW & INPUTS -->
        <section v-if="activeTab === 'overview'" class="panel">
          <div class="panel-top">
            <div>
              <div class="kicker">08 / UNIFIED STARTUP WORKSPACE</div>
              <h2>Inputs, Documents & Context</h2>
            </div>
            <button class="primary-btn" :disabled="runningTask === 'analyzer'" @click="runAndSwitch('analyzer')">
              {{ runningTask === 'analyzer' ? 'Analyzing...' : 'Run Full Startup Analyzer →' }}
            </button>
          </div>

          <div class="grid-2">
            <div class="card">
              <h3>Startup Website Analysis</h3>
              <div v-if="startup.website_url" class="url-pill">{{ startup.website_url }}</div>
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
              <div v-if="startup.prototype_url" class="url-pill">{{ startup.prototype_url }}</div>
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
              <label class="upload-inline-btn">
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
                <div>
                  <strong>{{ doc.filename }}</strong>
                  <span class="badge">{{ doc.file_type.toUpperCase() }}</span>
                  <span v-if="doc.slides?.length" class="badge">{{ doc.slides.length }} slides/sections</span>
                </div>
                <div class="doc-preview">{{ (doc.extracted_text || '').slice(0, 220) }}...</div>
              </div>
            </div>
          </div>

          <div class="card mt-20">
            <h3>Custom Prompt & Startup Description</h3>
            <textarea v-model="editablePrompt" rows="4" class="mono-textarea"></textarea>
            <div class="mt-10">
              <button class="secondary-btn" @click="savePrompt">Save Updated Prompt</button>
            </div>
          </div>
        </section>

        <!-- TAB 1: STARTUP ANALYZER -->
        <section v-if="activeTab === 'analyzer'" class="panel">
          <div class="panel-top">
            <div>
              <div class="kicker">01 / STARTUP ANALYZER</div>
              <h2>VC-Style Startup Evaluation</h2>
            </div>
            <button class="primary-btn" :disabled="runningTask === 'analyzer'" @click="runAnalyzer">
              {{ runningTask === 'analyzer' ? 'Running VC Analysis...' : (analyzer ? 'Re-run Analyzer' : 'Run Startup Analyzer') }}
            </button>
          </div>

          <div v-if="!analyzer" class="empty-panel">
            Click <strong>Run Startup Analyzer</strong> to evaluate problem, solution, market, competitors,
            customers, business model, scalability, risks, and product-market fit.
          </div>

          <div v-else class="report-body">
            <div class="score-hero">
              <div class="big-score">{{ analyzer.readiness_score }}<span>/100</span></div>
              <div>
                <div class="verdict-badge">{{ analyzer.verdict }}</div>
                <p class="exec-summary">{{ analyzer.executive_summary }}</p>
              </div>
            </div>

            <div class="grid-2 mt-20">
              <div class="card" v-for="dim in analyzerDimensions" :key="dim.key">
                <div class="dim-head">
                  <h3>{{ dim.label }}</h3>
                  <span class="score-pill">{{ analyzer[dim.key]?.score ?? '-' }}/100</span>
                </div>
                <p>{{ dim.text }}</p>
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
                  <strong>{{ r.title }}:</strong> {{ r.detail }}
                </div>
              </div>
            </div>

            <div class="card mt-20">
              <h3>Actionable Recommendations</h3>
              <div v-for="(rec, i) in analyzer.recommendations || []" :key="i" class="rec-row">
                <span class="badge">{{ rec.priority }}</span>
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
              <div class="kicker">02 / AI PITCH COACH</div>
              <h2>Slide-by-Slide Deck & Storytelling Coach</h2>
            </div>
            <button class="primary-btn" :disabled="runningTask === 'pitch'" @click="runPitchCoach">
              {{ runningTask === 'pitch' ? 'Coaching Pitch...' : (pitchCoach ? 'Re-analyze Pitch' : 'Run AI Pitch Coach') }}
            </button>
          </div>

          <div class="card mb-20">
            <label class="field-lbl">Coaching Focus (Optional)</label>
            <input
              v-model="pitchFocusNotes"
              class="mono-input"
              placeholder="e.g., Focus on Seed fundraising narrative, unit economics slide, and enterprise GTM"
            />
          </div>

          <div v-if="!pitchCoach" class="empty-panel">
            Upload a pitch deck (PPTX/PDF) or business plan and click <strong>Run AI Pitch Coach</strong>.
          </div>

          <div v-else>
            <div class="score-hero">
              <div class="big-score">{{ pitchCoach.investor_readiness_score }}<span>/100</span></div>
              <div>
                <div class="verdict-badge">Investor Readiness</div>
                <p class="exec-summary">{{ pitchCoach.headline_feedback }}</p>
              </div>
            </div>

            <div class="card mt-20">
              <h3>Slide-by-Slide Breakdown</h3>
              <div v-for="slide in pitchCoach.slide_by_slide || []" :key="slide.slide_number" class="slide-card">
                <div class="dim-head">
                  <strong>Slide {{ slide.slide_number }}: {{ slide.slide_title }}</strong>
                  <span class="score-pill">Clarity: {{ slide.clarity_score }}/100</span>
                </div>
                <div class="grid-2 mt-10">
                  <div>
                    <div class="mini-label">Strengths</div>
                    <ul class="bullet-list"><li v-for="(s, idx) in slide.strengths" :key="idx">{{ s }}</li></ul>
                  </div>
                  <div>
                    <div class="mini-label">Weaknesses</div>
                    <ul class="bullet-list"><li v-for="(w, idx) in slide.weaknesses" :key="idx">{{ w }}</li></ul>
                  </div>
                </div>
                <div class="rewrite-box">
                  <strong>Rewrite Suggestion:</strong> {{ slide.rewrite_suggestion }}
                </div>
              </div>
            </div>

            <div class="grid-2 mt-20">
              <div class="card">
                <h3>Storytelling Arc ({{ pitchCoach.storytelling_analysis?.narrative_flow_score }}/100)</h3>
                <div class="mini-label">Recommended Order</div>
                <ul class="bullet-list">
                  <li v-for="(step, i) in pitchCoach.storytelling_analysis?.recommended_narrative_order || []" :key="i">{{ step }}</li>
                </ul>
              </div>
              <div class="card">
                <h3>Financial Projections Review ({{ pitchCoach.financial_projections_review?.credibility_score }}/100)</h3>
                <p>{{ pitchCoach.financial_projections_review?.assessment }}</p>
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
                <div class="qa-a"><strong>Answer Framework:</strong> {{ qa.strong_answer_framework }}</div>
              </div>
            </div>
          </div>
        </section>

        <!-- TAB 3: INVESTOR MATCHING -->
        <section v-if="activeTab === 'investors'" class="panel">
          <div class="panel-top">
            <div>
              <div class="kicker">03 / INVESTOR MATCHING</div>
              <h2>Thesis-Aligned Angels, VCs & Funds</h2>
            </div>
            <button class="primary-btn" :disabled="runningTask === 'investors'" @click="runInvestorMatch">
              {{ runningTask === 'investors' ? 'Matching Investors...' : 'Find Matching Investors' }}
            </button>
          </div>

          <div class="card mb-20">
            <div class="grid-3">
              <div>
                <label class="field-lbl">Target Round / Stage</label>
                <input v-model="investorPrefs.stage" class="mono-input" placeholder="e.g., Pre-Seed, Seed" />
              </div>
              <div>
                <label class="field-lbl">Target Geography</label>
                <input v-model="investorPrefs.location" class="mono-input" placeholder="e.g., US, Europe, India, Global" />
              </div>
              <div>
                <label class="field-lbl">Target Check Size / Raise</label>
                <input v-model="investorPrefs.raise_amount" class="mono-input" placeholder="e.g., $500k - $1.5M" />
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
                <span class="score-pill">{{ inv.match_score }}% Fit</span>
              </div>
              <div class="inv-tags">
                <span>{{ inv.stage_focus }}</span> · <span>{{ inv.location }}</span> · <span>{{ inv.check_size }}</span>
              </div>
              <p class="mt-10">{{ inv.rationale }}</p>
              <div v-if="inv.portfolio_examples?.length" class="muted mt-10">
                <strong>Portfolio:</strong> {{ inv.portfolio_examples.join(', ') }}
              </div>
              <div class="inv-actions">
                <button class="primary-btn sm" @click="prepareOutreach(inv)">Generate Outreach →</button>
              </div>
            </div>
          </div>
        </section>

        <!-- TAB 4: INVESTOR OUTREACH -->
        <section v-if="activeTab === 'outreach'" class="panel">
          <div class="panel-top">
            <div>
              <div class="kicker">04 / INVESTOR OUTREACH</div>
              <h2>Personalized Emails, LinkedIn & Warm Intros</h2>
            </div>
          </div>

          <div class="card mb-20">
            <div class="grid-3">
              <div>
                <label class="field-lbl">Investor Name</label>
                <input v-model="outreachForm.investor_name" class="mono-input" placeholder="e.g., Sarah Chen" />
              </div>
              <div>
                <label class="field-lbl">Firm / Fund</label>
                <input v-model="outreachForm.firm_name" class="mono-input" placeholder="e.g., Horizon Ventures" />
              </div>
              <div>
                <label class="field-lbl">Tone</label>
                <select v-model="outreachForm.tone" class="mono-input">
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
              <span class="badge">{{ new Date(item.created_at).toLocaleDateString() }}</span>
            </div>
            <div class="outreach-block">
              <div class="mini-label">Cold Email — Subject: {{ item.outreach.cold_email?.subject }}</div>
              <pre class="outreach-pre">{{ item.outreach.cold_email?.body }}</pre>
            </div>
            <div class="grid-2 mt-10">
              <div class="outreach-block">
                <div class="mini-label">LinkedIn Connection Note</div>
                <pre class="outreach-pre">{{ item.outreach.linkedin_connection_note }}</pre>
              </div>
              <div class="outreach-block">
                <div class="mini-label">Warm Intro Blurb</div>
                <pre class="outreach-pre">{{ item.outreach.warm_intro_blurb }}</pre>
              </div>
            </div>
            <div class="grid-2 mt-10">
              <div class="outreach-block">
                <div class="mini-label">Follow-up #1</div>
                <pre class="outreach-pre">{{ item.outreach.follow_up_1 }}</pre>
              </div>
              <div class="outreach-block">
                <div class="mini-label">Follow-up #2</div>
                <pre class="outreach-pre">{{ item.outreach.follow_up_2 }}</pre>
              </div>
            </div>
          </div>
        </section>

        <!-- TAB 5: INVESTOR INTELLIGENCE -->
        <section v-if="activeTab === 'intelligence'" class="panel">
          <div class="panel-top">
            <div>
              <div class="kicker">05 / INVESTOR INTELLIGENCE</div>
              <h2>Institutional Due-Diligence System</h2>
            </div>
            <button class="primary-btn" :disabled="runningTask === 'intelligence'" @click="runInvestorIntelligence">
              {{ runningTask === 'intelligence' ? 'Running Due Diligence...' : (investorIntel ? 'Re-run Due Diligence' : 'Run Due Diligence') }}
            </button>
          </div>

          <div v-if="!investorIntel" class="empty-panel">
            Click <strong>Run Due Diligence</strong> to generate an institutional IC memo, 7-dimension diligence scoring, and risk matrix.
          </div>

          <div v-else>
            <div class="score-hero">
              <div class="big-score">{{ investorIntel.conviction_score }}<span>/100</span></div>
              <div>
                <div class="verdict-badge">{{ investorIntel.investment_recommendation }}</div>
                <p class="exec-summary">{{ investorIntel.executive_memo }}</p>
              </div>
            </div>

            <div class="grid-2 mt-20">
              <div v-for="(val, key) in investorIntel.dimensions || {}" :key="key" class="card">
                <div class="dim-head">
                  <h3>{{ formatKey(key) }}</h3>
                  <span class="score-pill">{{ val.score }}/100</span>
                </div>
                <p>{{ val.assessment }}</p>
              </div>
            </div>

            <div class="card mt-20">
              <h3>Risk Matrix</h3>
              <div v-for="(rm, i) in investorIntel.risk_matrix || []" :key="i" class="risk-row">
                <span class="badge">{{ rm.category }}</span>
                <span class="sev-badge" :class="(rm.severity || '').toLowerCase()">{{ rm.severity }}</span>
                <strong>{{ rm.risk }}</strong> — <em>Mitigation:</em> {{ rm.mitigation }}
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
              <div class="kicker">06 / MULTI-AGENT STARTUP SIMULATION</div>
              <h2>6-Agent Startup War Room</h2>
            </div>
          </div>

          <div class="card mb-20">
            <label class="field-lbl">Strategic Question or Assumption to Stress-Test</label>
            <textarea
              v-model="agentQuestion"
              rows="2"
              class="mono-textarea"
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
              <span class="score-pill">Viability: {{ sim.result.synthesis?.overall_viability_score ?? '-' }}/100</span>
            </div>

            <div class="mini-label mt-10">Round 1: Independent Agent Stances</div>
            <div class="grid-2 mt-10">
              <div v-for="a in sim.result.round_1 || []" :key="a.agent_id" class="agent-card">
                <div class="dim-head">
                  <strong>{{ a.agent_name }}</strong>
                  <span class="badge">{{ a.stance }} ({{ a.confidence_score }}/100)</span>
                </div>
                <p class="mt-10">{{ a.opening_statement }}</p>
                <div class="muted mt-10"><strong>Challenge:</strong> {{ a.key_challenge }}</div>
              </div>
            </div>

            <div class="mini-label mt-20">Round 2: Cross-Examination Debate</div>
            <div v-for="(d, idx) in sim.result.round_2_debate || []" :key="idx" class="debate-line">
              <strong>{{ d.speaker_name }}</strong> → <em>{{ d.responding_to }}</em>: {{ d.argument }}
            </div>

            <div class="rewrite-box mt-20">
              <strong>Synthesized Strategy:</strong> {{ sim.result.synthesis?.recommended_strategy }}
            </div>
          </div>
        </section>

        <!-- TAB 7: FUTURE SCENARIO SIMULATION -->
        <section v-if="activeTab === 'scenarios'" class="panel">
          <div class="panel-top">
            <div>
              <div class="kicker">07 / FUTURE SCENARIO SIMULATION</div>
              <h2>What-If Strategic & Market Shock Modeling</h2>
            </div>
          </div>

          <div class="card mb-20">
            <div class="grid-3">
              <div>
                <label class="field-lbl">Scenario Preset</label>
                <select v-model="scenarioForm.type" class="mono-input">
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
                <select v-model="scenarioForm.severity" class="mono-input">
                  <option value="Moderate">Moderate</option>
                  <option value="High">High</option>
                  <option value="Extreme">Extreme</option>
                </select>
              </div>
              <div>
                <label class="field-lbl">Time Horizon</label>
                <select v-model="scenarioForm.horizon" class="mono-input">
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
                class="mono-textarea"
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
            <p class="mt-10">{{ sim.result.executive_forecast }}</p>

            <div class="grid-2 mt-10">
              <div class="agent-card"><strong>Runway Impact:</strong> {{ sim.result.kpi_impacts?.runway_impact }}</div>
              <div class="agent-card"><strong>CAC/LTV Impact:</strong> {{ sim.result.kpi_impacts?.cac_ltv_impact }}</div>
            </div>

            <div class="grid-3 mt-10">
              <div class="agent-card">
                <strong>Best Case ({{ sim.result.outcomes?.best_case?.probability }})</strong>
                <p>{{ sim.result.outcomes?.best_case?.narrative }}</p>
              </div>
              <div class="agent-card">
                <strong>Base Case ({{ sim.result.outcomes?.base_case?.probability }})</strong>
                <p>{{ sim.result.outcomes?.base_case?.narrative }}</p>
              </div>
              <div class="agent-card">
                <strong>Bear Case ({{ sim.result.outcomes?.bear_case?.probability }})</strong>
                <p>{{ sim.result.outcomes?.bear_case?.narrative }}</p>
              </div>
            </div>

            <div class="mt-10">
              <div class="mini-label">Recommended Strategies</div>
              <div v-for="(st, idx) in sim.result.recommended_strategies || []" :key="idx" class="rec-row">
                <span class="badge">{{ st.horizon }}</span>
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

const route = useRoute()
const router = useRouter()
const wsRoot = ref(null)
let gsapCtx = null
const startupId = computed(() => route.params.startupId)

const loading = ref(true)
const loadError = ref('')
const actionError = ref('')
const runningTask = ref('')
const activeTab = ref('overview')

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

const tabs = [
  { id: 'overview', num: '00', label: 'Workspace Inputs' },
  { id: 'analyzer', num: '01', label: 'Startup Analyzer' },
  { id: 'pitch', num: '02', label: 'AI Pitch Coach' },
  { id: 'investors', num: '03', label: 'Investor Matching' },
  { id: 'outreach', num: '04', label: 'Investor Outreach' },
  { id: 'intelligence', num: '05', label: 'Investor Intelligence' },
  { id: 'agents', num: '06', label: 'Multi-Agent Sim' },
  { id: 'scenarios', num: '07', label: 'Future Scenarios' }
]

const startup = computed(() => workspace.value?.startup || {})
const documents = computed(() => workspace.value?.documents || [])
const analyzer = computed(() => workspace.value?.analyses?.latest?.analyzer?.result || null)
const pitchCoach = computed(() => workspace.value?.analyses?.latest?.pitch_coach?.result || null)
const investorIntel = computed(() => workspace.value?.analyses?.latest?.investor_intelligence?.result || null)
const investorMatches = computed(() => workspace.value?.investor_matches || [])
const outreachHistory = computed(() => workspace.value?.investor_outreach || [])
const agentSimulations = computed(() => (workspace.value?.simulations || []).filter(s => s.sim_type === 'multi_agent'))
const scenarioSimulations = computed(() => (workspace.value?.simulations || []).filter(s => s.sim_type === 'scenario'))

const analyzerDimensions = computed(() => {
  if (!analyzer.value) return []
  return [
    { key: 'problem', label: 'Problem', text: analyzer.value.problem?.analysis },
    { key: 'solution', label: 'Solution', text: analyzer.value.solution?.analysis },
    { key: 'market', label: 'Market Opportunity', text: analyzer.value.market?.tam_sam_som_assessment },
    { key: 'competitors', label: 'Competitors & Moat', text: analyzer.value.competitors?.landscape },
    { key: 'customers', label: 'Target Customers', text: analyzer.value.customers?.icp },
    { key: 'business_model', label: 'Business Model & Revenue', text: analyzer.value.business_model?.revenue_streams },
    { key: 'scalability', label: 'Scalability', text: analyzer.value.scalability?.analysis },
    { key: 'product_market_fit', label: 'Product-Market Fit', text: analyzer.value.product_market_fit?.evidence_and_gaps }
  ]
})

function formatKey(key) {
  return String(key).replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase())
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
        stagger: 0.05,
        duration: 0.35,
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
        x: -12,
        stagger: 0.04,
        duration: 0.35,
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
  background: #fafafa;
  color: #0d0d0f;
}

.navbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 14px 32px;
  background: #ffffff;
  border-bottom: 1px solid #e5e5e5;
  position: sticky;
  top: 0;
  z-index: 20;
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
  font-weight: 800;
  font-size: 15px;
  cursor: pointer;
}

.brand-icon {
  width: 26px;
  height: 26px;
}

.sep {
  color: #ccc;
}

.ws-title-crumb {
  font-weight: 700;
  font-size: 14px;
}

.ws-layout {
  display: grid;
  grid-template-columns: 260px 1fr;
  min-height: calc(100vh - 57px);
}

.sidebar {
  background: #ffffff;
  border-right: 1px solid #e5e5e5;
  padding: 24px 16px;
}

.startup-summary {
  padding-bottom: 18px;
  border-bottom: 1px solid #eee;
  margin-bottom: 18px;
}

.s-name {
  font-family: 'Space Grotesk', sans-serif;
  font-size: 18px;
  font-weight: 700;
}

.s-meta,
.s-loc {
  font-size: 12px;
  color: #666;
  margin-top: 4px;
}

.tab-list {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.tab-btn {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 11px 12px;
  border: 1px solid transparent;
  background: transparent;
  text-align: left;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
}

.tab-btn:hover {
  background: #f4f4f5;
}

.tab-btn.active {
  background: #0d0d0f;
  color: #ffffff;
}

.tab-num {
  color: #ff6b2c;
  font-size: 11px;
}

.ws-main {
  padding: 32px 40px;
  max-width: 1120px;
}

.panel-top {
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
  margin-bottom: 24px;
  gap: 16px;
}

.kicker {
  font-size: 11px;
  font-weight: 700;
  color: #ff6b2c;
  letter-spacing: 0.1em;
  margin-bottom: 4px;
}

h2 {
  font-family: 'Space Grotesk', sans-serif;
  font-size: 26px;
  font-weight: 700;
}

h3 {
  font-family: 'Space Grotesk', sans-serif;
  font-size: 16px;
  font-weight: 700;
  margin-bottom: 8px;
}

.primary-btn {
  background: #0d0d0f;
  color: #ffffff;
  border: none;
  padding: 11px 20px;
  font-size: 12px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  cursor: pointer;
}

.primary-btn.sm {
  padding: 8px 14px;
  font-size: 11px;
}

.primary-btn:hover:not(:disabled) {
  background: #ff6b2c;
}

.primary-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.secondary-btn {
  background: #ffffff;
  border: 1px solid #0d0d0f;
  padding: 8px 14px;
  font-size: 12px;
  font-weight: 700;
  cursor: pointer;
}

.card {
  background: #ffffff;
  border: 1px solid #d4d4d8;
  padding: 20px;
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

.url-pill {
  background: #f4f4f5;
  padding: 6px 10px;
  font-size: 12px;
  word-break: break-all;
  margin-bottom: 10px;
}

.muted {
  color: #666;
  font-size: 13px;
}

.warn-text {
  color: #b45309;
  font-size: 12px;
  margin-top: 8px;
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
  background: #0d0d0f;
  color: #fff;
  padding: 6px 12px;
  font-size: 11px;
  font-weight: 700;
  cursor: pointer;
}

.doc-item {
  border-top: 1px solid #eee;
  padding: 12px 0;
}

.doc-preview {
  font-size: 12px;
  color: #555;
  margin-top: 6px;
}

.badge {
  background: #e4e4e7;
  padding: 2px 7px;
  font-size: 11px;
  font-weight: 700;
  margin-left: 6px;
}

.mono-input,
.mono-textarea {
  width: 100%;
  padding: 10px 12px;
  border: 1px solid #cbd5e1;
  font-family: inherit;
  font-size: 13px;
}

.field-lbl {
  display: block;
  font-size: 11px;
  font-weight: 700;
  text-transform: uppercase;
  margin-bottom: 6px;
  color: #555;
}

.empty-panel {
  background: #ffffff;
  border: 1px dashed #ccc;
  padding: 40px;
  text-align: center;
  color: #555;
  font-size: 14px;
}

.score-hero {
  display: flex;
  gap: 24px;
  align-items: center;
  background: #0d0d0f;
  color: #ffffff;
  padding: 24px;
}

.big-score {
  font-family: 'Space Grotesk', sans-serif;
  font-size: 48px;
  font-weight: 800;
  color: #ff6b2c;
  white-space: nowrap;
}

.big-score span {
  font-size: 18px;
  color: #aaa;
}

.verdict-badge {
  display: inline-block;
  background: #ff6b2c;
  color: #fff;
  font-size: 11px;
  font-weight: 700;
  padding: 3px 9px;
  text-transform: uppercase;
  margin-bottom: 8px;
}

.exec-summary {
  font-size: 14px;
  line-height: 1.6;
  color: #e4e4e7;
}

.dim-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 10px;
}

.score-pill {
  background: #0d0d0f;
  color: #ffffff;
  padding: 3px 8px;
  font-size: 11px;
  font-weight: 700;
}

.bullet-list {
  padding-left: 18px;
  font-size: 13px;
  line-height: 1.6;
}

.risk-row,
.rec-row {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  padding: 8px 0;
  border-top: 1px solid #f0f0f0;
  font-size: 13px;
}

.sev-badge {
  padding: 2px 7px;
  font-size: 11px;
  font-weight: 700;
  background: #fef3c7;
  color: #92400e;
}

.sev-badge.high {
  background: #fee2e2;
  color: #991b1b;
}

.slide-card {
  border-top: 1px solid #e5e5e5;
  padding: 16px 0;
}

.mini-label {
  font-size: 11px;
  font-weight: 700;
  text-transform: uppercase;
  color: #666;
  margin-bottom: 4px;
}

.rewrite-box {
  margin-top: 10px;
  background: #fff7ed;
  border-left: 3px solid #ff6b2c;
  padding: 10px 12px;
  font-size: 13px;
}

.qa-item {
  border-top: 1px solid #eee;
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
}

.investor-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
}

.investor-card {
  background: #ffffff;
  border: 1.5px solid #0d0d0f;
  padding: 18px;
}

.inv-name {
  font-family: 'Space Grotesk', sans-serif;
  font-size: 17px;
  font-weight: 700;
}

.inv-firm {
  font-size: 12px;
  color: #ff6b2c;
  font-weight: 700;
}

.inv-tags {
  font-size: 12px;
  color: #666;
  margin-top: 8px;
}

.inv-actions {
  margin-top: 14px;
  display: flex;
  justify-content: flex-end;
}

.outreach-block {
  margin-top: 10px;
}

.outreach-pre {
  background: #f8fafc;
  border: 1px solid #e2e8f0;
  padding: 12px;
  white-space: pre-wrap;
  font-family: inherit;
  font-size: 12px;
  line-height: 1.5;
}

.agent-card {
  background: #f8fafc;
  border: 1px solid #e2e8f0;
  padding: 14px;
  font-size: 13px;
}

.debate-line {
  padding: 10px 12px;
  border-left: 2px solid #0d0d0f;
  background: #f8fafc;
  margin-top: 8px;
  font-size: 13px;
}

.error-banner {
  background: #fef2f2;
  border: 1px solid #ef4444;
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
  .grid-2,
  .grid-3,
  .investor-grid {
    grid-template-columns: 1fr;
  }
}
</style>
