import { useDispatch, useSelector } from 'react-redux';
import { CalendarCheck, CheckCircle, Clock, ArrowRight } from 'lucide-react';
import { sendChatMessage } from '../api/client';
import {
  addChatMessage, applyFormPatch, setLoading, setSuggestedFollowups,
} from '../redux/interactionSlice';

/**
 * Renders AI-suggested follow-ups as interactive chips.
 * Clicking a chip sends it as a chat message to schedule the follow-up.
 */
export default function FollowupChips() {
  const dispatch = useDispatch();
  const { aiSuggestedFollowups, interactionId, isLoading } = useSelector(
    (state) => state.interaction
  );

  const handleAccept = async (followup) => {
    if (isLoading || !interactionId) return;

    const message = `Schedule this follow-up: ${followup.description}${
      followup.due_date ? ` by ${followup.due_date}` : ''
    }`;

    dispatch(addChatMessage({ role: 'user', content: message }));
    dispatch(setLoading(true));

    try {
      const response = await sendChatMessage(interactionId, message);

      if (response.form_patch && Object.keys(response.form_patch).length > 0) {
        dispatch(applyFormPatch(response.form_patch));
      }

      dispatch(addChatMessage({ role: 'assistant', content: response.reply }));

      // Remove the accepted followup from suggestions
      const remaining = aiSuggestedFollowups.filter(
        (f) => f.description !== followup.description
      );
      dispatch(setSuggestedFollowups(remaining));
    } catch (error) {
      console.error('Follow-up error:', error);
      dispatch(
        addChatMessage({
          role: 'assistant',
          content: 'Sorry, I could not schedule that follow-up. Please try again.',
        })
      );
    } finally {
      dispatch(setLoading(false));
    }
  };

  if (aiSuggestedFollowups.length === 0) return null;

  return (
    <div className="followup-chips-container">
      <div className="followup-chips-header">
        <CalendarCheck size={16} />
        <span>AI Suggested Follow-ups</span>
      </div>
      <div className="followup-chips">
        {aiSuggestedFollowups.map((followup, idx) => (
          <button
            key={idx}
            className="followup-chip"
            onClick={() => handleAccept(followup)}
            disabled={isLoading}
          >
            <div className="chip-content">
              <CheckCircle size={14} className="chip-icon" />
              <span className="chip-text">{followup.description}</span>
            </div>
            {followup.due_date && (
              <span className="chip-due">
                <Clock size={12} />
                {followup.due_date}
              </span>
            )}
            <ArrowRight size={14} className="chip-arrow" />
          </button>
        ))}
      </div>
    </div>
  );
}
