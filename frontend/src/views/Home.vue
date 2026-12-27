<template>
  <div ref="homeRoot" class="home-container">
    <nav class="navbar">
      <div class="nav-brand">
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
      <div class="nav-links">
        <a href="#studio" class="nav-link">New Analysis</a>
        <a href="#workspaces" class="nav-link">Workspaces ({{ workspaces.length }})</a>
      </div>
    </nav>

    <div class="main-content">
      <!-- Hero Section -->
      <section class="hero-section">
        <div class="hero-left">
          <div class="tag-row">
            <span class="orange-tag">AI Startup Evaluation & Swarm Simulation Ecosystem</span>
            <span class="version-text">/ v1.0</span>
          </div>

          <h1 class="main-title">
            Analyze Your Seed,<br />
            <span class="gradient-text">Simulate the Future</span>
          </h1>

          <div class="hero-desc">
            <p>
              From a pitch deck, website, prototype, or prompt,
              <span class="highlight-bold">Seed Spectrometer</span> extracts startup reality seeds
              to auto-generate a parallel market world with
              <span class="highlight-orange">specialized AI Agents</span>. Inject strategic variables
              from a god's-eye view to find the
              <span class="highlight-code">"winning trajectory"</span> before going to market.
            </p>
            <p class="slogan-text">
              Let Agents rehearse the future, let decisions prevail<span class="blinking-cursor">_</span>
            </p>
          </div>
        </div>

        <div class="hero-right">
          <div class="prism-card">
            <div class="prism-header">SPECTRUM MODULES</div>
            <div class="module-grid">
              <div class="module-pill">01 Startup Analyzer</div>
              <div class="module-pill">02 AI Pitch Coach</div>
              <div class="module-pill">03 Investor Matching</div>
              <div class="module-pill">04 Investor Outreach</div>
              <div class="module-pill">05 Investor Intelligence</div>
              <div class="module-pill">06 Multi-Agent Sim</div>
              <div class="module-pill">07 Future Scenarios</div>
              <div class="module-pill">08 Unified Workspace</div>
            </div>
            <a href="#studio" class="hero-cta">Initialize Startup Workspace ↓</a>
          </div>
        </div>
      </section>

      <!-- Multi-Input Startup Studio -->
      <section id="studio" class="studio-section">
        <div class="studio-header">
          <div>
            <div class="panel-header"><span class="status-dot">■</span> UNIFIED INGESTION STUDIO</div>
            <h2 class="section-title">Submit Any Combination of Startup Inputs</h2>
            <p class="section-desc">
              Provide any single input independently or combine all four—website link, prototype link,
              pitch deck/business plan documents, and custom prompt.
            </p>
          </div>
        </div>

        <div class="studio-card">
          <div class="meta-row">
            <div class="field-group">
              <label>Startup Name (Optional)</label>
              <input v-model="form.name" type="text" placeholder="e.g., Acme AI (auto-detected if blank)" />
            </div>
            <div class="field-group">
              <label>Stage (Optional)</label>
              <select v-model="form.stage">
                <option value="">Auto-detect</option>
                <option value="Idea">Idea</option>
                <option value="Pre-Seed">Pre-Seed</option>
                <option value="Seed">Seed</option>
                <option value="Series A">Series A</option>
                <option value="Growth">Growth</option>
              </select>
            </div>
            <div class="field-group">
              <label>Industry (Optional)</label>
              <input v-model="form.industry" type="text" placeholder="e.g., FinTech, DevTools, Climate" />
            </div>
            <div class="field-group">
              <label>Location (Optional)</label>
              <input v-model="form.location" type="text" placeholder="e.g., San Francisco, London, Bengaluru" />
            </div>
          </div>

          <div class="inputs-grid">
            <!-- Input 1: Startup Website Link -->
            <div class="input-box">
              <div class="input-label">01 / STARTUP WEBSITE LINK</div>
              <input
                v-model="form.website_url"
                type="url"
                class="mono-input"
                placeholder="https://yourstartup.com"
              />
              <span class="input-hint">Extracts landing page positioning, messaging, pricing signals & product claims.</span>
            </div>

            <!-- Input 2: Prototype Link -->
            <div class="input-box">
              <div class="input-label">02 / PROTOTYPE LINK</div>
              <input
                v-model="form.prototype_url"
                type="url"
                class="mono-input"
                placeholder="https://figma.com/proto/... or https://demo.vercel.app"
              />
              <span class="input-hint">Supports Figma, Vercel, Framer, Webflow, Streamlit, GitHub demos & live web apps.</span>
            </div>

            <!-- Input 3: Upload Reports -->
            <div class="input-box">
              <div class="input-label">03 / UPLOAD REPORTS & PITCH DECKS</div>
              <div
                class="dropzone"
                :class="{ dragging: isDragging }"
                @dragover.prevent="isDragging = true"
                @dragleave.prevent="isDragging = false"
                @drop.prevent="handleDrop"
                @click="$refs.fileInput.click()"
              >
                <input
                  ref="fileInput"
                  type="file"
                  multiple
                  accept=".pdf,.docx,.pptx,.md,.markdown,.txt,.csv"
                  style="display: none"
                  @change="handleFileSelect"
                />
                <div class="dropzone-text">
                  <strong>Drag & drop files</strong> or click to browse
                </div>
                <div class="dropzone-sub">PDF, DOCX, PPTX, MD, TXT, CSV (up to 50MB)</div>
              </div>

              <div v-if="selectedFiles.length" class="file-list">
                <div v-for="(file, idx) in selectedFiles" :key="idx" class="file-chip">
                  <span>{{ file.name }} ({{ formatSize(file.size) }})</span>
                  <button type="button" class="remove-file" @click="removeFile(idx)">×</button>
                </div>
              </div>
            </div>

            <!-- Input 4: Custom Prompt -->
            <div class="input-box">
              <div class="input-label">04 / CUSTOM PROMPT & SPECIFIC QUESTIONS</div>
              <textarea
                v-model="form.custom_prompt"
                rows="4"
                class="mono-textarea"
                placeholder="Describe your startup, target market, traction, or ask specific questions for the AI agents (e.g., 'Stress-test our $49/mo B2B pricing and find Seed investors in Europe')."
              ></textarea>
            </div>
          </div>

          <div v-if="errorMsg" class="error-banner">{{ errorMsg }}</div>

          <div class="studio-footer">
            <div class="input-summary">
              Active inputs:
              <span :class="{ active: !!form.website_url.trim() }">Website</span> ·
              <span :class="{ active: !!form.prototype_url.trim() }">Prototype</span> ·
              <span :class="{ active: selectedFiles.length > 0 }">Documents ({{ selectedFiles.length }})</span> ·
              <span :class="{ active: !!form.custom_prompt.trim() }">Prompt</span>
            </div>

            <button
              class="launch-btn"
              :disabled="submitting || !hasAnyInput"
              @click="createWorkspace"
            >
              {{ submitting ? 'Ingesting & Building Workspace...' : 'Create Startup Workspace →' }}
            </button>
          </div>
        </div>
      </section>

      <!-- Existing Startup Workspaces -->
      <section id="workspaces" class="workspaces-section">
        <div class="workspaces-header">
          <div>
            <div class="panel-header"><span class="status-dot">■</span> UNIFIED STARTUP WORKSPACES</div>
            <h2 class="section-title">Saved Startup Ecosystems</h2>
          </div>
          <button class="refresh-btn" @click="loadWorkspaces">Refresh</button>
        </div>

        <div v-if="loadingWorkspaces" class="empty-state">Loading workspaces...</div>
        <div v-else-if="workspaces.length === 0" class="empty-state">
          No startup workspaces yet. Submit any input above to create your first workspace.
        </div>

        <div v-else class="workspace-grid">
          <div
            v-for="ws in workspaces"
            :key="ws.id"
            class="workspace-card"
            @click="openWorkspace(ws.id)"
          >
            <div class="ws-top">
              <div>
                <div class="ws-name">{{ ws.name }}</div>
                <div class="ws-meta">
                  {{ ws.industry || 'General' }} · {{ ws.stage || 'Early Stage' }}
                  <span v-if="ws.location"> · {{ ws.location }}</span>
                </div>
              </div>
              <button
                class="delete-ws-btn"
                title="Delete workspace"
                @click.stop="deleteWorkspace(ws.id)"
              >
                ×
              </button>
            </div>
            <p class="ws-tagline">{{ ws.tagline || ws.custom_prompt || 'Startup evaluation workspace' }}</p>
            <div class="ws-counts">
              <span>Docs: {{ ws.counts?.documents || 0 }}</span>
              <span>Analyses: {{ ws.counts?.analyses || 0 }}</span>
              <span>Sims: {{ ws.counts?.simulations || 0 }}</span>
            </div>
          </div>
        </div>
      </section>
    </div>
  </div>
</template>

<script setup>
import { computed, nextTick, onMounted, onUnmounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { gsap } from 'gsap'
import { startupApi } from '../api/startup'

const router = useRouter()
const homeRoot = ref(null)
let gsapCtx = null
const workspaces = ref([])
const loadingWorkspaces = ref(false)
const submitting = ref(false)
const errorMsg = ref('')
const isDragging = ref(false)
const selectedFiles = ref([])

const form = reactive({
  name: '',
  stage: '',
  industry: '',
  location: '',
  website_url: '',
  prototype_url: '',
  custom_prompt: ''
})

const hasAnyInput = computed(() => {
  return Boolean(
    form.website_url.trim() ||
    form.prototype_url.trim() ||
    selectedFiles.value.length > 0 ||
    form.custom_prompt.trim()
  )
})

function formatSize(bytes) {
  if (bytes < 1024) return `${bytes} B`
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`
}

function handleFileSelect(event) {
  const files = Array.from(event.target.files || [])
  selectedFiles.value.push(...files)
  event.target.value = ''
}

function handleDrop(event) {
  isDragging.value = false
  const files = Array.from(event.dataTransfer?.files || [])
  selectedFiles.value.push(...files)
}

function removeFile(idx) {
  selectedFiles.value.splice(idx, 1)
}

async function loadWorkspaces() {
  loadingWorkspaces.value = true
  try {
    const res = await startupApi.listWorkspaces()
    workspaces.value = res.data || []
    await nextTick()
    if (homeRoot.value && workspaces.value.length > 0) {
      gsapCtx?.add(() => {
        const mm = gsap.matchMedia()
        mm.add('(prefers-reduced-motion: no-preference)', () => {
          gsap.from('.workspace-card', {
            autoAlpha: 0,
            y: 20,
            stagger: 0.06,
            duration: 0.45,
            ease: 'power2.out',
            clearProps: 'all'
          })
        })
      })
    }
  } catch (err) {
    console.error('Failed to load workspaces', err)
  } finally {
    loadingWorkspaces.value = false
  }
}

async function createWorkspace() {
  if (!hasAnyInput.value || submitting.value) return
  submitting.value = true
  errorMsg.value = ''
  try {
    const fd = new FormData()
    fd.append('name', form.name)
    fd.append('stage', form.stage)
    fd.append('industry', form.industry)
    fd.append('location', form.location)
    fd.append('website_url', form.website_url)
    fd.append('prototype_url', form.prototype_url)
    fd.append('custom_prompt', form.custom_prompt)
    for (const file of selectedFiles.value) {
      fd.append('files', file)
    }
    const res = await startupApi.createWorkspace(fd)
    const startupId = res.data?.startup?.id
    if (startupId) {
      router.push(`/workspace/${startupId}`)
    }
  } catch (err) {
    errorMsg.value = err.message || 'Failed to create startup workspace'
  } finally {
    submitting.value = false
  }
}

function openWorkspace(id) {
  router.push(`/workspace/${id}`)
}

async function deleteWorkspace(id) {
  try {
    await startupApi.deleteWorkspace(id)
    workspaces.value = workspaces.value.filter(w => w.id !== id)
  } catch (err) {
    console.error('Delete failed', err)
  }
}

onMounted(() => {
  loadWorkspaces()
  if (!homeRoot.value) return

  gsapCtx = gsap.context(() => {
    const mm = gsap.matchMedia()
    mm.add('(prefers-reduced-motion: no-preference)', () => {
      const tl = gsap.timeline({ defaults: { ease: 'power3.out' } })
      tl.from('.tag-row', { autoAlpha: 0, y: 16, duration: 0.45 })
        .from('.main-title', { autoAlpha: 0, y: 24, duration: 0.55 }, '-=0.25')
        .from('.hero-desc p', { autoAlpha: 0, y: 16, stagger: 0.1, duration: 0.45 }, '-=0.3')
        .from('.prism-card', { autoAlpha: 0, x: 24, duration: 0.55 }, '-=0.4')
        .from('.module-pill', { autoAlpha: 0, scale: 0.94, stagger: 0.04, duration: 0.3, clearProps: 'all' }, '-=0.3')

      gsap.from('.input-box', {
        scrollTrigger: {
          trigger: '.studio-card',
          start: 'top 85%',
          once: true
        },
        autoAlpha: 0,
        y: 22,
        stagger: 0.08,
        duration: 0.45,
        ease: 'power2.out',
        clearProps: 'all'
      })
    })
  }, homeRoot.value)
})

onUnmounted(() => {
  gsapCtx?.revert()
})
</script>

<style scoped>
.home-container {
  min-height: 100vh;
  background: #ffffff;
  color: #0d0d0f;
}

.navbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 18px 48px;
  border-bottom: 1px solid #e5e5e5;
  position: sticky;
  top: 0;
  background: rgba(255, 255, 255, 0.96);
  backdrop-filter: blur(8px);
  z-index: 20;
}

.nav-brand {
  display: flex;
  align-items: center;
  gap: 12px;
  font-family: 'Space Grotesk', sans-serif;
  font-weight: 800;
  font-size: 18px;
  letter-spacing: 0.08em;
}

.brand-icon {
  width: 32px;
  height: 32px;
}

.nav-links {
  display: flex;
  gap: 24px;
}

.nav-link {
  color: #0d0d0f;
  text-decoration: none;
  font-size: 13px;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.nav-link:hover {
  color: #ff6b2c;
}

.main-content {
  max-width: 1320px;
  margin: 0 auto;
  padding: 48px 32px 80px;
}

.hero-section {
  display: grid;
  grid-template-columns: 1.25fr 0.9fr;
  gap: 48px;
  align-items: center;
  padding-bottom: 56px;
  border-bottom: 1px solid #e5e5e5;
}

.tag-row {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 20px;
}

.orange-tag {
  background: #ff6b2c;
  color: #ffffff;
  font-size: 12px;
  font-weight: 700;
  padding: 4px 10px;
  text-transform: uppercase;
  letter-spacing: 0.06em;
}

.version-text {
  font-size: 12px;
  color: #666;
}

.main-title {
  font-family: 'Space Grotesk', sans-serif;
  font-size: 54px;
  line-height: 1.05;
  font-weight: 800;
  margin-bottom: 24px;
  letter-spacing: -0.02em;
}

.gradient-text {
  background: linear-gradient(90deg, #ff6b2c, #d946ef);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
}

.hero-desc {
  font-size: 15px;
  line-height: 1.7;
  color: #333;
}

.highlight-bold {
  font-weight: 700;
  color: #0d0d0f;
}

.highlight-orange {
  color: #ff6b2c;
  font-weight: 700;
}

.highlight-code {
  background: #f4f4f5;
  padding: 2px 6px;
  border: 1px solid #ddd;
  font-size: 13px;
}

.slogan-text {
  margin-top: 16px;
  font-weight: 700;
  color: #0d0d0f;
}

.blinking-cursor {
  color: #ff6b2c;
  animation: blink 1s step-end infinite;
}

@keyframes blink {
  50% { opacity: 0; }
}

.prism-card {
  background: #0d0d0f;
  color: #ffffff;
  padding: 28px;
  border: 2px solid #0d0d0f;
}

.prism-header {
  font-size: 11px;
  letter-spacing: 0.12em;
  color: #ff6b2c;
  font-weight: 700;
  margin-bottom: 16px;
}

.module-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px;
  margin-bottom: 22px;
}

.module-pill {
  background: #1a1a1f;
  border: 1px solid #2e2e36;
  padding: 10px 12px;
  font-size: 12px;
  color: #e4e4e7;
}

.hero-cta {
  display: block;
  text-align: center;
  background: #ff6b2c;
  color: #ffffff;
  text-decoration: none;
  padding: 12px;
  font-weight: 700;
  font-size: 13px;
  text-transform: uppercase;
  letter-spacing: 0.06em;
}

.studio-section {
  padding: 56px 0;
  border-bottom: 1px solid #e5e5e5;
}

.panel-header {
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.1em;
  color: #666;
  margin-bottom: 8px;
}

.status-dot {
  color: #ff6b2c;
}

.section-title {
  font-family: 'Space Grotesk', sans-serif;
  font-size: 28px;
  font-weight: 700;
  margin-bottom: 8px;
}

.section-desc {
  color: #555;
  font-size: 14px;
  margin-bottom: 24px;
}

.studio-card {
  border: 2px solid #0d0d0f;
  padding: 28px;
  background: #fafafa;
}

.meta-row {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
  margin-bottom: 24px;
}

.field-group label {
  display: block;
  font-size: 11px;
  font-weight: 700;
  text-transform: uppercase;
  margin-bottom: 6px;
  color: #444;
}

.field-group input,
.field-group select {
  width: 100%;
  padding: 10px 12px;
  border: 1px solid #ccc;
  background: #fff;
  font-family: inherit;
  font-size: 13px;
}

.inputs-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;
}

.input-box {
  background: #ffffff;
  border: 1px solid #d4d4d8;
  padding: 18px;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.input-label {
  font-size: 12px;
  font-weight: 700;
  letter-spacing: 0.06em;
  color: #0d0d0f;
}

.mono-input,
.mono-textarea {
  width: 100%;
  padding: 10px 12px;
  border: 1px solid #cbd5e1;
  font-family: inherit;
  font-size: 13px;
}

.input-hint {
  font-size: 12px;
  color: #666;
}

.dropzone {
  border: 1.5px dashed #94a3b8;
  padding: 22px;
  text-align: center;
  cursor: pointer;
  background: #f8fafc;
}

.dropzone.dragging {
  border-color: #ff6b2c;
  background: #fff7ed;
}

.dropzone-text {
  font-size: 13px;
}

.dropzone-sub {
  font-size: 11px;
  color: #666;
  margin-top: 4px;
}

.file-list {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.file-chip {
  background: #0d0d0f;
  color: #fff;
  font-size: 11px;
  padding: 4px 10px;
  display: flex;
  align-items: center;
  gap: 8px;
}

.remove-file {
  background: none;
  border: none;
  color: #ff6b2c;
  cursor: pointer;
  font-weight: 700;
}

.error-banner {
  margin-top: 16px;
  padding: 12px;
  background: #fef2f2;
  border: 1px solid #ef4444;
  color: #b91c1c;
  font-size: 13px;
}

.studio-footer {
  margin-top: 24px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
}

.input-summary {
  font-size: 12px;
  color: #888;
}

.input-summary span.active {
  color: #ff6b2c;
  font-weight: 700;
}

.launch-btn {
  background: #0d0d0f;
  color: #ffffff;
  border: none;
  padding: 14px 28px;
  font-weight: 700;
  font-size: 13px;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  cursor: pointer;
}

.launch-btn:hover:not(:disabled) {
  background: #ff6b2c;
}

.launch-btn:disabled {
  opacity: 0.45;
  cursor: not-allowed;
}

.workspaces-section {
  padding-top: 56px;
}

.workspaces-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
  margin-bottom: 24px;
}

.refresh-btn {
  background: #fff;
  border: 1px solid #0d0d0f;
  padding: 8px 16px;
  font-size: 12px;
  font-weight: 700;
  cursor: pointer;
}

.empty-state {
  padding: 40px;
  border: 1px dashed #ccc;
  text-align: center;
  color: #666;
  font-size: 14px;
}

.workspace-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;
}

.workspace-card {
  border: 1.5px solid #0d0d0f;
  padding: 20px;
  cursor: pointer;
  background: #fff;
  transition: transform 0.12s ease, box-shadow 0.12s ease;
}

.workspace-card:hover {
  transform: translateY(-2px);
  box-shadow: 4px 4px 0 #ff6b2c;
}

.ws-top {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 10px;
}

.ws-name {
  font-family: 'Space Grotesk', sans-serif;
  font-size: 18px;
  font-weight: 700;
}

.ws-meta {
  font-size: 11px;
  color: #666;
  margin-top: 2px;
}

.delete-ws-btn {
  background: none;
  border: none;
  font-size: 18px;
  color: #999;
  cursor: pointer;
}

.delete-ws-btn:hover {
  color: #ef4444;
}

.ws-tagline {
  font-size: 13px;
  color: #333;
  line-height: 1.5;
  margin-bottom: 16px;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.ws-counts {
  display: flex;
  gap: 14px;
  font-size: 11px;
  font-weight: 700;
  color: #0d0d0f;
  border-top: 1px solid #eee;
  padding-top: 10px;
}

@media (max-width: 960px) {
  .hero-section,
  .inputs-grid,
  .meta-row,
  .workspace-grid {
    grid-template-columns: 1fr;
  }
}
</style>
