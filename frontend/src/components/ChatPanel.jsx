import { useState, useRef, useEffect } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { Send, Bot, User, Loader2, Sparkles } from 'lucide-react';
import { sendChatMessage } from '../api/client';
import {
  addChatMessage, applyFormPatch, setSuggestedFollowups, setLoading,
} from '../redux/interactionSlice';
import FollowupChips from './FollowupChips';

/**
 * AI Chat Assistant panel — the primary interface for logging interactions.
 * Users type natural language here, and the AI updates the form via tools.
 */
export default function ChatPanel() {
  const [input, setInput] = useState('');
  const messagesEndRef = useRef(null);
  const inputRef = useRef(null);
  const dispatch = useDispatch();
  const { chatHistory, isLoading, interactionId, aiSuggestedFollowups } = useSelector(
    (state) => state.interaction
  );

  // Auto-scroll to latest message
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [chatHistory, isLoading]);

  // Focus input on mount
  useEffect(() => {
    inputRef.current?.focus();
  }, []);

  const handleSend = async () => {
    const message = input.trim();
    if (!message || isLoading || !interactionId) return;

    // Add user message to chat
    dispatch(addChatMessage({ role: 'user', content: message }));
    setInput('');
    dispatch(setLoading(true));

    try {
      const response = await sendChatMessage(interactionId, message);

      // Apply form patch from AI response
      if (response.form_patch && Object.keys(response.form_patch).length > 0) {
        dispatch(applyFormPatch(response.form_patch));
      }

      // Add AI reply to chat
      dispatch(addChatMessage({ role: 'assistant', content: response.reply }));

      // Set suggested followups
      if (response.suggested_followups?.length > 0) {
        dispatch(setSuggestedFollowups(response.suggested_followups));
      }
    } catch (error) {
      console.error('Chat error:', error);
      dispatch(
        addChatMessage({
          role: 'assistant',
          content: 'Sorry, I encountered an error. Please try again.',
        })
      );
    } finally {
      dispatch(setLoading(false));
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div className="chat-panel">
      {/* Header */}
      <div className="chat-header">
        <div className="chat-header-info">
          <div className="chat-avatar">
            <Sparkles size={20} />
          </div>
          <div>
            <h3 className="chat-title">AI Assistant</h3>
            <span className="chat-status">
              <span className="status-dot"></span>
              Ready to help
            </span>
          </div>
        </div>
      </div>

      {/* Messages */}
      <div className="chat-messages">
        {/* Welcome message */}
        {chatHistory.length === 0 && (
          <div className="welcome-message">
            <div className="welcome-icon">
              <Sparkles size={32} />
            </div>
            <h3>Welcome to AI-Assisted Logging</h3>
            <p>
              Describe your HCP interaction naturally, and I&apos;ll fill in the form
              for you. Try something like:
            </p>
            <div className="suggestion-cards">
              <button
                className="suggestion-card"
                onClick={() =>
                  setInput(
                    'I met with Dr. Sarah Chen today to discuss the OncoBoost Phase III trial results. She was very positive about the efficacy data.'
                  )
                }
              >
                <span className="suggestion-emoji">🏥</span>
                <span>&ldquo;I met Dr. Sarah Chen today to discuss OncoBoost trial results...&rdquo;</span>
              </button>
              <button
                className="suggestion-card"
                onClick={() =>
                  setInput(
                    'Had a video call with Dr. James Wilson about CardioFlow prescriptions. He had some concerns about side effects.'
                  )
                }
              >
                <span className="suggestion-emoji">📹</span>
                <span>&ldquo;Had a video call with Dr. Wilson about CardioFlow...&rdquo;</span>
              </button>
              <button
                className="suggestion-card"
                onClick={() =>
                  setInput('Can you suggest some follow-up actions based on our conversation?')
                }
              >
                <span className="suggestion-emoji">💡</span>
                <span>&ldquo;Suggest follow-up actions...&rdquo;</span>
              </button>
            </div>
          </div>
        )}

        {/* Chat bubbles */}
        {chatHistory.map((msg, idx) => (
          <div key={idx} className={`chat-bubble ${msg.role}`}>
            <div className="bubble-avatar">
              {msg.role === 'user' ? <User size={16} /> : <Bot size={16} />}
            </div>
            <div className="bubble-content">
              <div className="bubble-text">{msg.content}</div>
            </div>
          </div>
        ))}

        {/* Loading indicator */}
        {isLoading && (
          <div className="chat-bubble assistant">
            <div className="bubble-avatar">
              <Bot size={16} />
            </div>
            <div className="bubble-content">
              <div className="typing-indicator">
                <span></span>
                <span></span>
                <span></span>
              </div>
            </div>
          </div>
        )}

        {/* Follow-up suggestions */}
        {aiSuggestedFollowups.length > 0 && !isLoading && (
          <FollowupChips />
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Input */}
      <div className="chat-input-container">
        <div className="chat-input-wrapper">
          <input
            ref={inputRef}
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder={
              interactionId
                ? 'Describe your interaction or ask me to update fields...'
                : 'Initializing...'
            }
            disabled={isLoading || !interactionId}
            className="chat-input"
            id="chat-input"
          />
          <button
            onClick={handleSend}
            disabled={isLoading || !input.trim() || !interactionId}
            className="send-button"
            id="send-button"
          >
            {isLoading ? <Loader2 size={18} className="spin" /> : <Send size={18} />}
          </button>
        </div>
        <p className="chat-hint">
          Press Enter to send • AI will update the form automatically
        </p>
      </div>
    </div>
  );
}
