import { useState } from 'react';
import axios from 'axios';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export default function IngestPanel({ onIngested, onStatusChange }) {
    const [url, setUrl] = useState('');
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState('');

    const handleIngest = async (e) => {
        e.preventDefault();
        if (!url.trim()) return;

        setLoading(true);
        setError('');
        onStatusChange('ingesting');

        try {
            const response = await axios.post(`${API_URL}/ingest`, { url });
            onIngested(response.data);
            onStatusChange('idle');
            setUrl('');
            alert('Document ingested successfully!');
        } catch (err) {
            setError(err.response?.data?.detail || 'Failed to ingest document');
            onStatusChange('error');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="ingest-panel">
            <form onSubmit={handleIngest} className="ingest-form">
                <input
                    type="text"
                    placeholder="Paste Google Doc Public Link (e.g., https://docs.google.com/document/d/.../edit)"
                    className="ingest-input"
                    value={url}
                    onChange={(e) => setUrl(e.target.value)}
                    disabled={loading}
                />
                <button type="submit" className="btn btn-primary" disabled={loading}>
                    {loading ? 'Ingesting...' : 'Ingest Doc'}
                </button>
            </form>
            {error && <div style={{ color: '#ef4444', marginTop: '8px', fontSize: '0.85rem' }}>{error}</div>}
        </div>
    );
}
