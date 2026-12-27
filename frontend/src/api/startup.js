import service from './index'

export const startupApi = {
  listWorkspaces() {
    return service.get('/api/startup/workspaces')
  },

  createWorkspace(formData) {
    return service.post('/api/startup/workspaces', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
  },

  getWorkspace(startupId) {
    return service.get(`/api/startup/workspaces/${startupId}`)
  },

  updateWorkspace(startupId, payload) {
    return service.patch(`/api/startup/workspaces/${startupId}`, payload)
  },

  uploadDocuments(startupId, formData) {
    return service.post(`/api/startup/workspaces/${startupId}/documents`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
  },

  deleteWorkspace(startupId) {
    return service.delete(`/api/startup/workspaces/${startupId}`)
  },

  runAnalyzer(startupId) {
    return service.post(`/api/startup/workspaces/${startupId}/analyze`)
  },

  runPitchCoach(startupId, focusNotes = '') {
    return service.post(`/api/startup/workspaces/${startupId}/pitch-coach`, {
      focus_notes: focusNotes
    })
  },

  matchInvestors(startupId, preferences = {}) {
    return service.post(`/api/startup/workspaces/${startupId}/investors/match`, preferences)
  },

  generateOutreach(startupId, investor, tone = 'concise_founder') {
    return service.post(`/api/startup/workspaces/${startupId}/investors/outreach`, {
      investor,
      tone
    })
  },

  runInvestorIntelligence(startupId) {
    return service.post(`/api/startup/workspaces/${startupId}/investor-intelligence`)
  },

  runMultiAgentSimulation(startupId, question = '', rounds = 2) {
    return service.post(`/api/startup/workspaces/${startupId}/simulate/agents`, {
      question,
      rounds
    })
  },

  runScenarioSimulation(startupId, scenarioType, params = {}) {
    return service.post(`/api/startup/workspaces/${startupId}/simulate/scenario`, {
      scenario_type: scenarioType,
      params
    })
  },

  getLlmSettings() {
    return service.get('/api/startup/settings/llm')
  },

  updateLlmSettings(payload) {
    return service.post('/api/startup/settings/llm', payload)
  },

  testLlmConnection() {
    return service.post('/api/startup/settings/llm/test')
  }
}
