<template>
  <div ref="homeRoot" class="home-shell">
    <!-- Obsidian Top Header & Hero -->
    <header class="obsidian-band">
      <nav class="navbar">
        <div class="nav-brand">
          <svg class="brand-icon" viewBox="0 0 64 64" fill="none">
            <rect width="64" height="64" rx="14" fill="#151821" stroke="rgba(255,255,255,0.12)" />
            <polygon points="32,12 52,48 12,48" stroke="#FFFFFF" stroke-width="2.8" fill="none" />
            <line x1="6" y1="34" x2="25" y2="34" stroke="#FF5A36" stroke-width="3" />
            <line x1="39" y1="30" x2="58" y2="23" stroke="#FF5A36" stroke-width="2.4" />
            <line x1="41" y1="35" x2="58" y2="35" stroke="#F59E0B" stroke-width="2.4" />
            <line x1="43" y1="40" x2="58" y2="47" stroke="#10B981" stroke-width="2.4" />
            <circle cx="32" cy="34" r="4" fill="#FF5A36" />
          </svg>
          <div>
            <span class="brand-name">SEED SPECTROMETER</span>
            <span class="brand-sub">Startup Intelligence & Simulation</span>
          </div>
        </div>
        <div class="nav-links">
          <a href="#studio" class="nav-link">Ingestion Studio</a>
          <a href="#workspaces" class="nav-link">
            Workspaces <span class="nav-count mono">{{ workspaces.length }}</span>
          </a>
          <button type="button" class="api-key-btn" @click="apiModalOpen = true">
            API Key / Model
          </button>
        </div>
      </nav>
      <ApiConfigModal :open="apiModalOpen" @close="apiModalOpen = false" />

      <div class="hero-grid">
        <div class="hero-copy">
          <div class="hero-badge">
            <span class="pulse-dot"></span>
            Venture Screening & Multi-Agent Simulation
          </div>
          <h1 class="hero-title">
            Analyze Your Seed.<br />
            <span class="spectral-text">Simulate the Future.</span>
          </h1>
          <p class="hero-lead">
            Submit a pitch deck, live website, prototype link, or custom prompt. Seed Spectrometer
            synthesizes your startup into a unified workspace with VC-grade screening, slide-by-slide
            pitch coaching, investor matching, and a 6-agent market war room.
          </p>
          <p class="hero-slogan mono">
            Let Agents rehearse the future, let decisions prevail<span class="cursor">_</span>
          </p>
        </div>

        <div class="readiness-panel">
          <div class="rp-head">
            <span>Signal Readiness</span>
            <span class="mono rp-count">{{ activeSignalCount }}/4 Inputs Active</span>
          </div>
          <div class="spectral-bar">
            <div class="spectral-fill" :style="{ width: `${Math.max(8, activeSignalCount * 25)}%` }"></div>
          </div>
          <div class="signal-list">
            <div class="signal-row" :class="{ active: !!form.website_url.trim() }">
              <span class="sig-dot"></span>
              <span>Startup Website Link</span>
              <span class="sig-status mono">{{ form.website_url.trim() ? 'READY' : 'OPTIONAL' }}</span>
            </div>
            <div class="signal-row" :class="{ active: !!form.prototype_url.trim() }">
              <span class="sig-dot"></span>
              <span>Prototype / Demo Link</span>
              <span class="sig-status mono">{{ detectedProtoPlatform || 'OPTIONAL' }}</span>
            </div>
            <div class="signal-row" :class="{ active: selectedFiles.length > 0 }">
              <span class="sig-dot"></span>
              <span>Pitch Decks & Reports</span>
              <span class="sig-status mono">{{ selectedFiles.length ? `${selectedFiles.length} FILE(S)` : 'OPTIONAL' }}</span>
            </div>
            <div class="signal-row" :class="{ active: !!form.custom_prompt.trim() }">
              <span class="sig-dot"></span>
              <span>Founder Prompt & Questions</span>
              <span class="sig-status mono">{{ form.custom_prompt.trim() ? 'READY' : 'OPTIONAL' }}</span>
            </div>
          </div>
        </div>
      </div>
    </header>

    <!-- Main Alabaster Workspace -->
    <main class="main-wrap">
      <!-- Unified Ingestion Studio -->
      <section id="studio" class="studio-card">
        <div class="studio-top">
          <div>
            <h2>Create Startup Workspace</h2>
            <p>Submit any single input independently or combine all four for deeper intelligence.</p>
          </div>
          <button
            class="launch-btn"
            :disabled="submitting || !hasAnyInput"
            @click="createWorkspace"
          >
            {{ submitting ? 'Ingesting & Building Workspace...' : 'Launch Startup Workspace' }}
          </button>
        </div>

        <div class="meta-grid">
          <div class="field">
            <label>Startup Name</label>
            <input v-model="form.name" type="text" placeholder="Auto-detected if blank" />
          </div>
          <div class="field">
            <label>Funding Stage</label>
            <select v-model="form.stage">
              <option value="">Auto-detect</option>
              <option value="Idea">Idea</option>
              <option value="Pre-Seed">Pre-Seed</option>
              <option value="Seed">Seed</option>
              <option value="Series A">Series A</option>
              <option value="Growth">Growth</option>
            </select>
          </div>
          <div class="field">
            <label>Industry</label>
            <input v-model="form.industry" type="text" placeholder="e.g., FinTech, DevTools, Climate" />
          </div>
          <div class="field">
            <label>Location</label>
            <input v-model="form.location" type="text" placeholder="e.g., San Francisco, London, Bengaluru" />
          </div>
        </div>

        <div class="studio-split">
          <!-- Left: Links + Prompt -->
          <div class="studio-col">
            <div class="input-card">
              <div class="ic-head">
                <span class="ic-title">Startup Website Link</span>
                <span class="ic-tag">URL</span>
              </div>
              <input
                v-model="form.website_url"
                type="url"
                class="mono-field"
                placeholder="https://yourstartup.com"
              />
              <span class="ic-hint">Extracts positioning, headings, pricing signals & product claims.</span>
            </div>

            <div class="input-card">
              <div class="ic-head">
                <span class="ic-title">Prototype Link</span>
                <span class="ic-tag">{{ detectedProtoPlatform || 'DEMO' }}</span>
              </div>
              <input
                v-model="form.prototype_url"
                type="url"
                class="mono-field"
                placeholder="https://figma.com/proto/... or https://demo.vercel.app"
              />
              <span class="ic-hint">Supports Figma, Vercel, Framer, Webflow, Streamlit, GitHub & live demos.</span>
            </div>

            <div class="input-card">
              <div class="ic-head">
                <span class="ic-title">Custom Prompt & Strategic Questions</span>
                <span class="ic-tag">AI</span>
              </div>
              <textarea
                v-model="form.custom_prompt"
                rows="4"
                placeholder="Describe your startup, traction, pricing, or ask specific questions for the AI agents..."
              ></textarea>
            </div>
          </div>

          <!-- Right: Upload Dropzone -->
          <div class="studio-col">
            <div class="input-card full-h">
              <div class="ic-head">
                <span class="ic-title">Upload Reports & Pitch Decks</span>
                <span class="ic-tag">PDF · DOCX · PPTX · MD</span>
              </div>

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
                <div class="dz-icon">↑</div>
                <div class="dz-title">Drag & drop pitch decks or business plans</div>
                <div class="dz-sub">or click to browse · Up to 50MB per upload</div>
              </div>

              <div v-if="selectedFiles.length" class="file-list">
                <div v-for="(file, idx) in selectedFiles" :key="idx" class="file-row">
                  <div class="file-info">
                    <span class="file-ext mono">{{ file.name.split('.').pop()?.toUpperCase() }}</span>
                    <span class="file-name">{{ file.name }}</span>
                    <span class="file-size mono">{{ formatSize(file.size) }}</span>
                  </div>
                  <button type="button" class="remove-file" @click="removeFile(idx)">Remove</button>
                </div>
              </div>
              <div v-else class="dz-empty-note">
                PPTX and PDF decks are automatically parsed slide-by-slide for the AI Pitch Coach.
              </div>
            </div>
          </div>
        </div>

        <div v-if="errorMsg" class="error-banner">{{ errorMsg }}</div>
      </section>

      <!-- Saved Startup Workspaces -->
      <section id="workspaces" class="workspaces-section">
        <div class="ws-section-head">
          <div>
            <h2>Saved Startup Workspaces</h2>
            <p>Jump back into any startup's unified evaluation, investor pipeline, and simulations.</p>
          </div>
          <button class="secondary-btn" @click="loadWorkspaces">Refresh</button>
        </div>

        <div v-if="loadingWorkspaces" class="empty-state">Loading workspaces...</div>
        <div v-else-if="workspaces.length === 0" class="empty-state">
          No startup workspaces yet. Submit any input above to create your first workspace.
        </div>

        <div v-else class="workspace-grid">
          <article
            v-for="ws in workspaces"
            :key="ws.id"
            class="workspace-card"
            @click="openWorkspace(ws.id)"
          >
            <div class="ws-card-top">
              <div>
                <h3 class="ws-name">{{ ws.name }}</h3>
                <div class="ws-meta">
                  <span class="stage-pill">{{ ws.stage || 'Early Stage' }}</span>
                  <span>{{ ws.industry || 'General' }}</span>
                  <span v-if="ws.location">· {{ ws.location }}</span>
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

            <p class="ws-tagline">{{ ws.tagline || ws.custom_prompt || 'Unified startup intelligence workspace' }}</p>

            <div class="ws-signals">
              <span :class="{ on: !!ws.website_url }">Web</span>
              <span :class="{ on: !!ws.prototype_url }">Proto</span>
              <span :class="{ on: (ws.counts?.documents || 0) > 0 }">Docs ({{ ws.counts?.documents || 0 }})</span>
              <span :class="{ on: !!ws.custom_prompt }">Prompt</span>
            </div>

            <div class="ws-foot mono">
              <span>{{ ws.counts?.analyses || 0 }} analyses</span>
              <span>{{ ws.counts?.simulations || 0 }} sims</span>
              <span class="open-link">Open Workspace →</span>
            </div>
          </article>
        </div>
      </section>
    </main>
  </div>
</template>

<script setup>
import { computed, nextTick, onMounted, onUnmounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { gsap } from 'gsap'
import { startupApi } from '../api/startup'
import ApiConfigModal from '../components/ApiConfigModal.vue'

const router = useRouter()
const homeRoot = ref(null)
let gsapCtx = null
const apiModalOpen = ref(false)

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

const activeSignalCount = computed(() => {
  let c = 0
  if (form.website_url.trim()) c++
  if (form.prototype_url.trim()) c++
  if (selectedFiles.value.length > 0) c++
  if (form.custom_prompt.trim()) c++
  return c
})

const hasAnyInput = computed(() => activeSignalCount.value > 0)

const detectedProtoPlatform = computed(() => {
  const u = form.prototype_url.trim().toLowerCase()
  if (!u) return ''
  if (u.includes('figma.com')) return 'FIGMA'
  if (u.includes('vercel.app')) return 'VERCEL'
  if (u.includes('framer.')) return 'FRAMER'
  if (u.includes('streamlit.app')) return 'STREAMLIT'
  if (u.includes('github.')) return 'GITHUB'
  return 'WEB DEMO'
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
            y: 18,
            stagger: 0.05,
            duration: 0.4,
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
      tl.from('.hero-badge', { autoAlpha: 0, y: 12, duration: 0.35 })
        .from('.hero-title', { autoAlpha: 0, y: 20, duration: 0.45 }, '-=0.2')
        .from('.hero-lead', { autoAlpha: 0, y: 14, duration: 0.4 }, '-=0.25')
        .from('.readiness-panel', { autoAlpha: 0, x: 20, duration: 0.45 }, '-=0.35')

      gsap.from('.studio-card', {
        autoAlpha: 0,
        y: 20,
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
.home-shell {
  min-height: 100vh;
  background: var(--bg-surface);
}

.obsidian-band {
  background: var(--bg-obsidian);
  color: #f8fafc;
  padding-bottom: 72px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.08);
}

.navbar {
  max-width: 1320px;
  margin: 0 auto;
  padding: 18px 32px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.nav-brand {
  display: flex;
  align-items: center;
  gap: 12px;
}

.brand-icon {
  width: 36px;
  height: 36px;
}

.brand-name {
  display: block;
  font-family: 'Space Grotesk', sans-serif;
  font-weight: 700;
  font-size: 16px;
  letter-spacing: 0.06em;
  color: #ffffff;
}

.brand-sub {
  display: block;
  font-size: 11px;
  color: #94a3b8;
}

.nav-links {
  display: flex;
  align-items: center;
  gap: 24px;
}

.nav-link {
  color: #cbd5e1;
  text-decoration: none;
  font-size: 13px;
  font-weight: 500;
  display: flex;
  align-items: center;
  gap: 6px;
}

.nav-link:hover {
  color: #ffffff;
}

.nav-count {
  background: rgba(255, 255, 255, 0.1);
  padding: 2px 7px;
  border-radius: 999px;
  font-size: 11px;
}

.api-key-btn {
  background: rgba(255, 90, 54, 0.16);
  color: #ff8a6d;
  border: 1px solid rgba(255, 90, 54, 0.35);
  border-radius: var(--radius-sm);
  padding: 6px 12px;
  font-size: 12px;
  font-weight: 600;
  cursor: pointer;
}

.api-key-btn:hover {
  background: rgba(255, 90, 54, 0.28);
}

.hero-grid {
  max-width: 1320px;
  margin: 20px auto 0;
  padding: 0 32px;
  display: grid;
  grid-template-columns: 1.35fr 0.85fr;
  gap: 40px;
  align-items: center;
}

.hero-badge {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  background: rgba(255, 90, 54, 0.14);
  border: 1px solid rgba(255, 90, 54, 0.35);
  color: #ff8a6d;
  font-size: 12px;
  font-weight: 600;
  padding: 5px 12px;
  border-radius: 999px;
  margin-bottom: 18px;
}

.pulse-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: #ff5a36;
}

.hero-title {
  font-size: 46px;
  line-height: 1.08;
  font-weight: 700;
  margin-bottom: 16px;
}

.spectral-text {
  background: var(--spectral-gradient);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
}

.hero-lead {
  font-size: 15px;
  color: #cbd5e1;
  max-width: 620px;
  line-height: 1.65;
}

.hero-slogan {
  margin-top: 14px;
  font-size: 13px;
  color: #94a3b8;
}

.cursor {
  color: var(--accent-coral);
  animation: blink 1s step-end infinite;
}

@keyframes blink {
  50% { opacity: 0; }
}

.readiness-panel {
  background: #131620;
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: var(--radius-lg);
  padding: 22px;
}

.rp-head {
  display: flex;
  justify-content: space-between;
  font-size: 13px;
  font-weight: 600;
  margin-bottom: 10px;
}

.rp-count {
  color: #ff8a6d;
  font-size: 12px;
}

.spectral-bar {
  height: 6px;
  background: rgba(255, 255, 255, 0.08);
  border-radius: 999px;
  overflow: hidden;
  margin-bottom: 16px;
}

.spectral-fill {
  height: 100%;
  background: var(--spectral-gradient);
  transition: width 0.25s ease;
}

.signal-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.signal-row {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 13px;
  color: #94a3b8;
  padding: 8px 10px;
  border-radius: var(--radius-sm);
  background: rgba(255, 255, 255, 0.03);
}

.signal-row.active {
  color: #ffffff;
  background: rgba(16, 185, 129, 0.1);
}

.sig-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: #475569;
}

.signal-row.active .sig-dot {
  background: var(--accent-emerald);
}

.sig-status {
  margin-left: auto;
  font-size: 11px;
  color: #64748b;
}

.signal-row.active .sig-status {
  color: #34d399;
}

.main-wrap {
  max-width: 1320px;
  margin: -38px auto 0;
  padding: 0 32px 80px;
}

.studio-card {
  background: var(--bg-card);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-md);
  padding: 28px;
}

.studio-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
  padding-bottom: 20px;
  border-bottom: 1px solid var(--border-subtle);
  margin-bottom: 20px;
}

.studio-top h2 {
  font-size: 22px;
  font-weight: 700;
}

.studio-top p {
  font-size: 13px;
  color: var(--text-secondary);
  margin-top: 2px;
}

.launch-btn {
  background: var(--bg-obsidian);
  color: #ffffff;
  border: none;
  border-radius: var(--radius-sm);
  padding: 12px 22px;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  transition: background 0.15s ease;
}

.launch-btn:hover:not(:disabled) {
  background: var(--accent-coral);
}

.launch-btn:disabled {
  opacity: 0.45;
  cursor: not-allowed;
}

.meta-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 14px;
  margin-bottom: 20px;
}

.field label {
  display: block;
  font-size: 12px;
  font-weight: 600;
  color: var(--text-secondary);
  margin-bottom: 5px;
}

.field input,
.field select {
  width: 100%;
  padding: 9px 12px;
  border: 1px solid var(--border-strong);
  border-radius: var(--radius-sm);
  font-size: 13px;
  background: #ffffff;
}

.studio-split {
  display: grid;
  grid-template-columns: 1.1fr 0.9fr;
  gap: 18px;
}

.studio-col {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.input-card {
  background: #f8fafc;
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-md);
  padding: 16px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.input-card.full-h {
  height: 100%;
}

.ic-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.ic-title {
  font-size: 13px;
  font-weight: 600;
  color: var(--text-primary);
}

.ic-tag {
  font-family: 'JetBrains Mono', monospace;
  font-size: 10px;
  font-weight: 600;
  padding: 2px 7px;
  border-radius: 999px;
  background: #e2e8f0;
  color: #334155;
}

.input-card input,
.input-card textarea {
  width: 100%;
  padding: 10px 12px;
  border: 1px solid var(--border-strong);
  border-radius: var(--radius-sm);
  background: #ffffff;
  font-size: 13px;
}

.mono-field {
  font-family: 'JetBrains Mono', monospace;
}

.ic-hint {
  font-size: 12px;
  color: var(--text-muted);
}

.dropzone {
  border: 1.5px dashed #94a3b8;
  border-radius: var(--radius-md);
  padding: 32px 20px;
  text-align: center;
  cursor: pointer;
  background: #ffffff;
  transition: border-color 0.15s ease, background 0.15s ease;
}

.dropzone:hover,
.dropzone.dragging {
  border-color: var(--accent-coral);
  background: #fff7ed;
}

.dz-icon {
  width: 36px;
  height: 36px;
  margin: 0 auto 10px;
  border-radius: 50%;
  background: #0f172a;
  color: #ffffff;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 700;
}

.dz-title {
  font-size: 14px;
  font-weight: 600;
}

.dz-sub {
  font-size: 12px;
  color: var(--text-muted);
  margin-top: 4px;
}

.file-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin-top: 8px;
}

.file-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: #ffffff;
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-sm);
  padding: 8px 12px;
  font-size: 12px;
}

.file-info {
  display: flex;
  align-items: center;
  gap: 8px;
  overflow: hidden;
}

.file-ext {
  background: var(--bg-obsidian);
  color: #ffffff;
  font-size: 10px;
  padding: 2px 6px;
  border-radius: 4px;
}

.file-name {
  font-weight: 500;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.file-size {
  color: var(--text-muted);
  font-size: 11px;
}

.remove-file {
  background: none;
  border: none;
  color: #ef4444;
  font-size: 12px;
  font-weight: 600;
  cursor: pointer;
}

.dz-empty-note {
  margin-top: auto;
  font-size: 12px;
  color: var(--text-muted);
  padding-top: 8px;
}

.error-banner {
  margin-top: 16px;
  padding: 12px 14px;
  background: #fef2f2;
  border: 1px solid #fecaca;
  border-radius: var(--radius-sm);
  color: #b91c1c;
  font-size: 13px;
}

.workspaces-section {
  margin-top: 48px;
}

.ws-section-head {
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
  margin-bottom: 20px;
}

.ws-section-head h2 {
  font-size: 22px;
}

.ws-section-head p {
  font-size: 13px;
  color: var(--text-secondary);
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

.empty-state {
  background: #ffffff;
  border: 1px dashed var(--border-strong);
  border-radius: var(--radius-md);
  padding: 40px;
  text-align: center;
  color: var(--text-muted);
  font-size: 14px;
}

.workspace-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 18px;
}

.workspace-card {
  background: #ffffff;
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-md);
  padding: 20px;
  cursor: pointer;
  box-shadow: var(--shadow-sm);
  transition: transform 0.15s ease, box-shadow 0.15s ease, border-color 0.15s ease;
}

.workspace-card:hover {
  transform: translateY(-2px);
  box-shadow: var(--shadow-md);
  border-color: var(--accent-coral);
}

.ws-card-top {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 10px;
}

.ws-name {
  font-size: 17px;
  font-weight: 700;
}

.ws-meta {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  color: var(--text-muted);
  margin-top: 4px;
}

.stage-pill {
  background: #f1f5f9;
  color: #0f172a;
  font-weight: 600;
  padding: 1px 7px;
  border-radius: 4px;
  font-size: 11px;
}

.delete-ws-btn {
  background: none;
  border: none;
  font-size: 18px;
  color: #94a3b8;
  cursor: pointer;
}

.delete-ws-btn:hover {
  color: #ef4444;
}

.ws-tagline {
  font-size: 13px;
  color: var(--text-secondary);
  margin-bottom: 14px;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.ws-signals {
  display: flex;
  gap: 6px;
  margin-bottom: 14px;
}

.ws-signals span {
  font-size: 11px;
  padding: 2px 8px;
  border-radius: 999px;
  background: #f1f5f9;
  color: #94a3b8;
  font-weight: 500;
}

.ws-signals span.on {
  background: #ecfdf5;
  color: #047857;
  font-weight: 600;
}

.ws-foot {
  display: flex;
  justify-content: space-between;
  font-size: 11px;
  color: var(--text-muted);
  border-top: 1px solid var(--border-subtle);
  padding-top: 10px;
}

.open-link {
  color: var(--accent-coral);
  font-weight: 600;
}

@media (max-width: 960px) {
  .hero-grid,
  .meta-grid,
  .studio-split,
  .workspace-grid {
    grid-template-columns: 1fr;
  }
  .studio-top {
    flex-direction: column;
    align-items: flex-start;
  }
}
</style>
