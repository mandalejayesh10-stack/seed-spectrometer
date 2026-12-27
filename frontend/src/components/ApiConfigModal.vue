<template>
  <div v-if="open" class="modal-backdrop" @click.self="$emit('close')">
    <div class="modal-card">
      <div class="modal-head">
        <div>
          <h3>AI Model & API Key Configuration</h3>
          <p>Connect your Google Gemini, OpenAI, or custom LLM key to run agents.</p>
        </div>
        <button class="close-btn" @click="$emit('close')">×</button>
      </div>

      <div class="modal-body">
        <div class="field-group">
          <label>Provider</label>
          <div class="provider-tabs">
            <button
              type="button"
              class="prov-btn"
              :class="{ active: form.provider === 'gemini' }"
              @click="selectProvider('gemini')"
            >
              Google Gemini
            </button>
            <button
              type="button"
              class="prov-btn"
              :class="{ active: form.provider === 'openai' }"
              @click="selectProvider('openai')"
            >
              OpenAI
            </button>
            <button
              type="button"
              class="prov-btn"
              :class="{ active: form.provider === 'custom' }"
              @click="selectProvider('custom')"
            >
              Custom
            </button>
          </div>
        </div>

        <div class="field-group">
          <label>
            API Key
            <span v-if="currentMasked" class="current-pill mono">Current: {{ currentMasked }}</span>
          </label>
          <div class="key-row">
            <input
              v-model="form.api_key"
              :type="showKey ? 'text' : 'password'"
              class="field-input mono"
              :placeholder="currentMasked ? 'Leave blank to keep current key, or paste new key' : 'Paste your Gemini API key (AIza...)'"
            />
            <button type="button" class="toggle-btn" @click="showKey = !showKey">
              {{ showKey ? 'Hide' : 'Show' }}
            </button>
          </div>
        </div>

        <div class="field-group">
          <label>Model Name</label>
          <select v-if="form.provider === 'gemini'" v-model="form.model_name" class="field-input mono">
            <option value="gemini-2.5-flash">gemini-2.5-flash (Recommended)</option>
            <option value="gemini-2.5-pro">gemini-2.5-pro</option>
            <option value="gemini-2.0-flash">gemini-2.0-flash</option>
          </select>
          <input
            v-else
            v-model="form.model_name"
            type="text"
            class="field-input mono"
            placeholder="e.g., gpt-4o-mini or qwen-plus"
          />
        </div>

        <div class="field-group">
          <label>Base URL</label>
          <input v-model="form.base_url" type="url" class="field-input mono" />
        </div>

        <div v-if="statusMsg" class="status-box" :class="statusType">
          {{ statusMsg }}
        </div>
      </div>

      <div class="modal-foot">
        <button type="button" class="secondary-btn" :disabled="busy" @click="saveOnly">
          Save
        </button>
        <button type="button" class="primary-btn" :disabled="busy" @click="saveAndTest">
          {{ busy ? 'Testing Connection...' : 'Save & Test Connection' }}
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref, watch } from 'vue'
import { startupApi } from '../api/startup'

const props = defineProps({
  open: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['close', 'updated'])

const showKey = ref(false)
const busy = ref(false)
const currentMasked = ref('')
const statusMsg = ref('')
const statusType = ref('ok')

const form = reactive({
  provider: 'gemini',
  api_key: '',
  model_name: 'gemini-2.5-flash',
  base_url: 'https://generativelanguage.googleapis.com/v1beta/openai/'
})

function selectProvider(p) {
  form.provider = p
  if (p === 'gemini') {
    form.base_url = 'https://generativelanguage.googleapis.com/v1beta/openai/'
    if (!form.model_name.startsWith('gemini')) form.model_name = 'gemini-2.5-flash'
  } else if (p === 'openai') {
    form.base_url = 'https://api.openai.com/v1'
    if (form.model_name.startsWith('gemini')) form.model_name = 'gpt-4o-mini'
  }
}

async function loadSettings() {
  try {
    const res = await startupApi.getLlmSettings()
    const d = res.data || {}
    currentMasked.value = d.masked_api_key || ''
    if (d.provider) form.provider = d.provider
    if (d.base_url) form.base_url = d.base_url
    if (d.model_name) form.model_name = d.model_name
  } catch (err) {
    console.error('Failed to load LLM settings', err)
  }
}

async function saveOnly() {
  busy.value = true
  statusMsg.value = ''
  try {
    const res = await startupApi.updateLlmSettings({ ...form })
    currentMasked.value = res.data?.masked_api_key || ''
    form.api_key = ''
    statusType.value = 'ok'
    statusMsg.value = `Saved ${res.data?.model_name} configuration to .env`
    emit('updated', res.data)
  } catch (err) {
    statusType.value = 'err'
    statusMsg.value = err.message || 'Failed to save API settings'
  } finally {
    busy.value = false
  }
}

async function saveAndTest() {
  busy.value = true
  statusMsg.value = ''
  try {
    const saveRes = await startupApi.updateLlmSettings({ ...form })
    currentMasked.value = saveRes.data?.masked_api_key || ''
    form.api_key = ''
    const testRes = await startupApi.testLlmConnection()
    statusType.value = 'ok'
    statusMsg.value = `Connected to ${testRes.data?.model}! Response: "${testRes.data?.reply}"`
    emit('updated', saveRes.data)
  } catch (err) {
    statusType.value = 'err'
    statusMsg.value = err.message || 'Connection test failed'
  } finally {
    busy.value = false
  }
}

watch(() => props.open, (isOpen) => {
  if (isOpen) {
    statusMsg.value = ''
    loadSettings()
  }
})

onMounted(loadSettings)
</script>

<style scoped>
.modal-backdrop {
  position: fixed;
  inset: 0;
  background: rgba(11, 13, 18, 0.72);
  backdrop-filter: blur(4px);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 100;
  padding: 20px;
}

.modal-card {
  width: 100%;
  max-width: 520px;
  background: #ffffff;
  color: var(--text-primary);
  border-radius: var(--radius-lg);
  box-shadow: 0 24px 60px rgba(0, 0, 0, 0.25);
  overflow: hidden;
}

.modal-head {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  padding: 20px 24px;
  border-bottom: 1px solid var(--border-subtle);
}

.modal-head h3 {
  font-size: 18px;
  font-weight: 700;
}

.modal-head p {
  font-size: 12px;
  color: var(--text-muted);
  margin-top: 2px;
}

.close-btn {
  background: none;
  border: none;
  font-size: 22px;
  color: var(--text-muted);
  cursor: pointer;
}

.modal-body {
  padding: 20px 24px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.field-group label {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 12px;
  font-weight: 600;
  color: var(--text-secondary);
  margin-bottom: 6px;
}

.current-pill {
  background: #ecfdf5;
  color: #047857;
  font-size: 11px;
  padding: 2px 7px;
  border-radius: 999px;
}

.provider-tabs {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 8px;
}

.prov-btn {
  padding: 8px 10px;
  border: 1px solid var(--border-strong);
  border-radius: var(--radius-sm);
  background: #f8fafc;
  font-size: 12px;
  font-weight: 600;
  cursor: pointer;
}

.prov-btn.active {
  background: var(--bg-obsidian);
  color: #ffffff;
  border-color: var(--bg-obsidian);
}

.key-row {
  display: flex;
  gap: 8px;
}

.field-input {
  width: 100%;
  padding: 9px 12px;
  border: 1px solid var(--border-strong);
  border-radius: var(--radius-sm);
  font-size: 12px;
  background: #ffffff;
}

.toggle-btn {
  padding: 0 12px;
  border: 1px solid var(--border-strong);
  border-radius: var(--radius-sm);
  background: #f8fafc;
  font-size: 12px;
  font-weight: 600;
  cursor: pointer;
}

.status-box {
  padding: 10px 12px;
  border-radius: var(--radius-sm);
  font-size: 12px;
}

.status-box.ok {
  background: #ecfdf5;
  border: 1px solid #a7f3d0;
  color: #065f46;
}

.status-box.err {
  background: #fef2f2;
  border: 1px solid #fecaca;
  color: #b91c1c;
}

.modal-foot {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
  padding: 16px 24px;
  background: #f8fafc;
  border-top: 1px solid var(--border-subtle);
}

.primary-btn {
  background: var(--bg-obsidian);
  color: #ffffff;
  border: none;
  border-radius: var(--radius-sm);
  padding: 9px 16px;
  font-size: 12px;
  font-weight: 600;
  cursor: pointer;
}

.primary-btn:hover:not(:disabled) {
  background: var(--accent-coral);
}

.secondary-btn {
  background: #ffffff;
  border: 1px solid var(--border-strong);
  border-radius: var(--radius-sm);
  padding: 9px 14px;
  font-size: 12px;
  font-weight: 600;
  cursor: pointer;
}

.primary-btn:disabled,
.secondary-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}
</style>
