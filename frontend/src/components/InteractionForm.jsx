import { useSelector } from 'react-redux';
import {
  User, Calendar, Clock, Users, FileText, MessageSquare,
  Package, TrendingUp, CheckCircle2, AlertCircle, MinusCircle,
  Stethoscope, Pill
} from 'lucide-react';

/**
 * Read-only interaction form that displays all fields from Redux state.
 * Fields are NEVER directly editable — all mutations come via chat → applyFormPatch.
 */
export default function InteractionForm() {
  const {
    hcpName, interactionType, date, time, attendees,
    topicsDiscussed, materialsShared, samplesDistributed,
    sentiment, outcomes, followUpActions, status,
  } = useSelector((state) => state.interaction);

  const sentimentConfig = {
    Positive: { icon: CheckCircle2, color: '#10b981', bg: 'rgba(16, 185, 129, 0.1)', label: 'Positive' },
    Neutral: { icon: MinusCircle, color: '#f59e0b', bg: 'rgba(245, 158, 11, 0.1)', label: 'Neutral' },
    Negative: { icon: AlertCircle, color: '#ef4444', bg: 'rgba(239, 68, 68, 0.1)', label: 'Negative' },
  };

  const typeIcons = {
    Meeting: '🤝',
    Call: '📞',
    Email: '📧',
    'Video Call': '📹',
    Conference: '🎤',
  };

  const sentimentInfo = sentimentConfig[sentiment];

  return (
    <div className="interaction-form">
      {/* Header */}
      <div className="form-header">
        <div className="form-header-top">
          <h2 className="form-title">
            <Stethoscope size={22} />
            Log Interaction
          </h2>
          <span className={`status-badge ${status}`}>
            {status === 'draft' ? 'Draft' : 'Logged'}
          </span>
        </div>
        <p className="form-subtitle">
          Use the AI assistant to fill in your interaction details
        </p>
      </div>

      {/* HCP Info */}
      <div className="form-section">
        <h3 className="section-title">
          <User size={16} />
          Healthcare Professional
        </h3>
        <div className="field-display">
          {hcpName ? (
            <div className="field-value filled animate-field">{hcpName}</div>
          ) : (
            <div className="field-value empty">Tell the AI assistant about the HCP...</div>
          )}
        </div>
      </div>

      {/* Meeting Details */}
      <div className="form-section">
        <h3 className="section-title">
          <Calendar size={16} />
          Meeting Details
        </h3>
        <div className="field-grid">
          <div className="field-group">
            <label className="field-label">Type</label>
            <div className="field-value filled type-badge">
              <span>{typeIcons[interactionType] || '📋'}</span>
              {interactionType || 'Meeting'}
            </div>
          </div>
          <div className="field-group">
            <label className="field-label">Date</label>
            <div className={`field-value ${date ? 'filled animate-field' : 'empty'}`}>
              {date ? (
                <span className="date-display">
                  <Calendar size={14} />
                  {new Date(date + 'T00:00:00').toLocaleDateString('en-US', {
                    weekday: 'short', year: 'numeric', month: 'short', day: 'numeric'
                  })}
                </span>
              ) : (
                'Not set'
              )}
            </div>
          </div>
          <div className="field-group">
            <label className="field-label">Time</label>
            <div className={`field-value ${time ? 'filled animate-field' : 'empty'}`}>
              {time ? (
                <span className="time-display">
                  <Clock size={14} />
                  {time}
                </span>
              ) : (
                'Not set'
              )}
            </div>
          </div>
        </div>
      </div>

      {/* Attendees */}
      {attendees.length > 0 && (
        <div className="form-section animate-field">
          <h3 className="section-title">
            <Users size={16} />
            Attendees
          </h3>
          <div className="tags-container">
            {attendees.map((attendee, idx) => (
              <span key={idx} className="tag attendee-tag">{attendee}</span>
            ))}
          </div>
        </div>
      )}

      {/* Topics Discussed */}
      <div className="form-section">
        <h3 className="section-title">
          <MessageSquare size={16} />
          Topics Discussed
        </h3>
        <div className={`field-value multiline ${topicsDiscussed ? 'filled animate-field' : 'empty'}`}>
          {topicsDiscussed || 'Describe your conversation in the chat...'}
        </div>
      </div>

      {/* Sentiment */}
      <div className="form-section">
        <h3 className="section-title">
          <TrendingUp size={16} />
          Sentiment
        </h3>
        {sentimentInfo ? (
          <div
            className="sentiment-display animate-field"
            style={{ backgroundColor: sentimentInfo.bg, borderColor: sentimentInfo.color }}
          >
            <sentimentInfo.icon size={20} color={sentimentInfo.color} />
            <span style={{ color: sentimentInfo.color, fontWeight: 600 }}>
              {sentimentInfo.label}
            </span>
          </div>
        ) : (
          <div className="field-value empty">Will be inferred by AI...</div>
        )}
      </div>

      {/* Materials Shared */}
      <div className="form-section">
        <h3 className="section-title">
          <FileText size={16} />
          Materials Shared
        </h3>
        {materialsShared.length > 0 ? (
          <div className="tags-container">
            {materialsShared.map((material, idx) => (
              <span key={idx} className="tag material-tag animate-field">
                <FileText size={12} />
                {material}
              </span>
            ))}
          </div>
        ) : (
          <div className="field-value empty">No materials shared yet</div>
        )}
      </div>

      {/* Samples Distributed */}
      <div className="form-section">
        <h3 className="section-title">
          <Pill size={16} />
          Samples Distributed
        </h3>
        {samplesDistributed.length > 0 ? (
          <div className="tags-container">
            {samplesDistributed.map((sample, idx) => {
              const name = typeof sample === 'string' ? sample : sample.name;
              const qty = typeof sample === 'object' ? sample.quantity : 1;
              return (
                <span key={idx} className="tag sample-tag animate-field">
                  <Package size={12} />
                  {name} {qty > 1 && `×${qty}`}
                </span>
              );
            })}
          </div>
        ) : (
          <div className="field-value empty">No samples distributed yet</div>
        )}
      </div>

      {/* Outcomes */}
      <div className="form-section">
        <h3 className="section-title">
          <CheckCircle2 size={16} />
          Outcomes
        </h3>
        <div className={`field-value multiline ${outcomes ? 'filled animate-field' : 'empty'}`}>
          {outcomes || 'Key outcomes will appear here...'}
        </div>
      </div>

      {/* Follow-up Actions */}
      {followUpActions.length > 0 && (
        <div className="form-section animate-field">
          <h3 className="section-title">
            <CheckCircle2 size={16} />
            Follow-up Actions
          </h3>
          <ul className="followup-list">
            {followUpActions.map((action, idx) => (
              <li key={idx} className="followup-item">
                <CheckCircle2 size={14} className="followup-icon" />
                {action}
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
