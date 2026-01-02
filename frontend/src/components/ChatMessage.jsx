export default function ChatMessage({ message }) {
    const isAssistant = message.role === 'assistant';

    return (
        <div className={`message ${message.role}`}>
            <div className="message-content">
                {message.content.split('\n').map((line, i) => (
                    <p key={i} style={{ marginBottom: line ? '0.5rem' : '1rem' }}>{line}</p>
                ))}
            </div>

            {isAssistant && message.sources && message.sources.length > 0 && (
                <div className="sources-container">
                    <p>Cited Sources:</p>
                    <div className="sources-list">
                        {[...new Set(message.sources)].map((source, idx) => (
                            <span key={idx} className="source-badge">
                                {source}
                            </span>
                        ))}
                    </div>
                </div>
            )}
        </div>
    );
}
