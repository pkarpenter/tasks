import { createSlice } from '@reduxjs/toolkit';

const initialState = {
  interactionId: null,
  hcpName: '',
  interactionType: 'Meeting',
  date: '',
  time: '',
  attendees: [],
  topicsDiscussed: '',
  materialsShared: [],
  samplesDistributed: [],
  sentiment: '',
  outcomes: '',
  followUpActions: [],
  aiSuggestedFollowups: [],
  chatHistory: [],
  isLoading: false,
  status: 'draft',
};

const interactionSlice = createSlice({
  name: 'interaction',
  initialState,
  reducers: {
    setInteractionId: (state, action) => {
      state.interactionId = action.payload;
    },
    applyFormPatch: (state, action) => {
      const patch = action.payload;
      Object.keys(patch).forEach((key) => {
        if (key in state) {
          state[key] = patch[key];
        }
      });
    },
    addChatMessage: (state, action) => {
      state.chatHistory.push(action.payload);
    },
    setSuggestedFollowups: (state, action) => {
      state.aiSuggestedFollowups = action.payload;
    },
    setLoading: (state, action) => {
      state.isLoading = action.payload;
    },
    setStatus: (state, action) => {
      state.status = action.payload;
    },
    resetForm: () => initialState,
    loadInteraction: (state, action) => {
      const data = action.payload;
      state.interactionId = data.id;
      state.hcpName = data.hcpName || '';
      state.interactionType = data.interactionType || 'Meeting';
      state.date = data.date || '';
      state.time = data.time || '';
      state.attendees = data.attendees || [];
      state.topicsDiscussed = data.topicsDiscussed || '';
      state.materialsShared = data.materialsShared || [];
      state.samplesDistributed = data.samplesDistributed || [];
      state.sentiment = data.sentiment || '';
      state.outcomes = data.outcomes || '';
      state.followUpActions = data.followUpActions || [];
      state.aiSuggestedFollowups = data.aiSuggestedFollowups || [];
      state.status = data.status || 'draft';
    },
  },
});

export const {
  setInteractionId,
  applyFormPatch,
  addChatMessage,
  setSuggestedFollowups,
  setLoading,
  setStatus,
  resetForm,
  loadInteraction,
} = interactionSlice.actions;

export default interactionSlice.reducer;
