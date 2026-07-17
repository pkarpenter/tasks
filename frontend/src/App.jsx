import { useEffect } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { Activity, LogOut } from 'lucide-react';
import InteractionForm from './components/InteractionForm';
import ChatPanel from './components/ChatPanel';
import { createInteraction, logInteraction as logInteractionApi } from './api/client';
import { loadInteraction, setStatus } from './redux/interactionSlice';

export default function App() {
  const dispatch = useDispatch();
  const { interactionId, status, hcpName } = useSelector((state) => state.interaction);

  // Create a new interaction draft on mount
  useEffect(() => {
    async function init() {
      try {
        const data = await createInteraction();
        dispatch(loadInteraction(data));
      } catch (error) {
        console.error('Failed to create interaction:', error);
      }
    }
    init();
  }, [dispatch]);

  const handleLog = async () => {
    if (!interactionId) return;
    try {
      const data = await logInteractionApi(interactionId);
      dispatch(setStatus('logged'));
    } catch (error) {
      console.error('Failed to log interaction:', error);
    }
  };

  return (
    <div className="app">
      {/* Top Navigation */}
      <nav className="app-nav">
        <div className="nav-left">
          <div className="nav-logo">
            <Activity size={24} />
            <span className="nav-brand">MedCRM</span>
          </div>
          <span className="nav-separator">|</span>
          <span className="nav-page">Log Interaction</span>
        </div>
        <div className="nav-right">
          {hcpName && (
            <span className="nav-hcp-name">
              {hcpName}
            </span>
          )}
          <button
            className={`log-button ${status === 'logged' ? 'logged' : ''}`}
            onClick={handleLog}
            disabled={status === 'logged'}
            id="log-interaction-button"
          >
            {status === 'logged' ? (
              <>
                <LogOut size={16} />
                Logged ✓
              </>
            ) : (
              <>
                <LogOut size={16} />
                Log Interaction
              </>
            )}
          </button>
        </div>
      </nav>

      {/* Main Content — Two Panel Layout */}
      <main className="app-main">
        <div className="panel-left">
          <InteractionForm />
        </div>
        <div className="panel-right">
          <ChatPanel />
        </div>
      </main>
    </div>
  );
}
