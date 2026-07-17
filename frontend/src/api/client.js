import axios from 'axios';

const api = axios.create({
  baseURL: '/api',
  headers: { 'Content-Type': 'application/json' },
});

/**
 * Send a chat message and get back the AI reply + form patch.
 */
export async function sendChatMessage(interactionId, message) {
  const { data } = await api.post('/chat', {
    interaction_id: interactionId,
    message,
  });
  return data;
}

/**
 * Create a new blank interaction draft.
 */
export async function createInteraction() {
  const { data } = await api.post('/interaction');
  return data;
}

/**
 * Get an interaction with all its related data.
 */
export async function getInteraction(id) {
  const { data } = await api.get(`/interaction/${id}`);
  return data;
}

/**
 * Search HCPs by name.
 */
export async function searchHCPs(query) {
  const { data } = await api.get('/hcp/search', { params: { q: query } });
  return data;
}

/**
 * Finalize an interaction (draft → logged).
 */
export async function logInteraction(id) {
  const { data } = await api.patch(`/interaction/${id}/log`);
  return data;
}

export default api;
