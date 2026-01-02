import { useState, useEffect, useRef } from 'react';
import axios from 'axios';
import IngestPanel from './components/IngestPanel';
import ChatMessage from './components/ChatMessage';
import ChatInput from './components/ChatInput';
import './App.css';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

function App() {
  const [messages, setMessages] = useState([]);
  const [sessionId, setSessionId] = useState(null);
  const [loading, setLoading] = useState(false);
  const [status, setStatus] = useState('idle'); // idle, ingesting, thinking, error
  const chatWindowRef = useRef(null);

  // Auto-scroll to bottom on new messages
  useEffect(() => {
    if (chatWindowRef.current) {
      chatWindowRef.current.scrollTop = chatWindowRef.current.scrollHeight;
    }
  }, [messages, loading]);

  const handleSendMessage = async (query) => {
    const userMsg = { role: 'user', content: query };
    setMessages(prev => [...prev, userMsg]);
    setLoading(true);
    setStatus('thinking');

    try {
      const response = await axios.post(`${API_URL}/chat`, {
        query,
        session_id: sessionId
      });

      const assistantMsg = {
        role: 'assistant',
        content: response.data.answer,
        sources: response.data.sources
      };

      setSessionId(response.data.session_id);
      setMessages(prev => [...prev, assistantMsg]);
      setStatus('idle');
    } catch (error) {
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: 'Error: Could not connect to the assistant. Make sure the backend is running.'
      }]);
      setStatus('error');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app-container">
      <header>
        <h1>AI Doc Chatbot</h1>
        <div className="status-indicator">
          <div className={`dot ${status === 'ingesting' ? 'ingesting' : ''}`}></div>
          {status === 'ingesting' ? 'Ingesting Document...' :
            status === 'thinking' ? 'AI is thinking...' : 'Ready'}
        </div>
      </header>

      <IngestPanel
        onIngested={() => setMessages([{ role: 'assistant', content: 'Document ready! What would you like to know?' }])}
        onStatusChange={setStatus}
      />

      <div className="chat-window" ref={chatWindowRef}>
        {messages.length === 0 && (
          <div style={{ textAlign: 'center', color: 'var(--text-secondary)', marginTop: '20%' }}>
            <p>Welcome! Ingest a Google Doc to start chatting.</p>
          </div>
        )}
        {messages.map((msg, idx) => (
          <ChatMessage key={idx} message={msg} />
        ))}
        {loading && (
          <div className="message assistant" style={{ opacity: 0.7 }}>
            <p>Analyzing context...</p>
          </div>
        )}
      </div>

      <div className="input-area">
        <ChatInput onSend={handleSendMessage} disabled={loading || status === 'ingesting'} />
      </div>
    </div>
  );
}

export default App;
