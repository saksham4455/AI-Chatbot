import { useState } from 'react';

export default function ChatInput({ onSend, disabled }) {
    const [query, setQuery] = useState('');

    const handleSubmit = (e) => {
        e.preventDefault();
        if (query.trim() && !disabled) {
            onSend(query);
            setQuery('');
        }
    };

    return (
        <form onSubmit={handleSubmit} className="chat-input-form">
            <input
                type="text"
                className="chat-input"
                placeholder="Ask a question about the document..."
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                disabled={disabled}
            />
            <button type="submit" className="btn btn-primary" disabled={disabled || !query.trim()}>
                Send
            </button>
        </form>
    );
}
