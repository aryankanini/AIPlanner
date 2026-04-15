import { useState } from 'react';
import './ChunkingEmbeddingPopup.css';

const ChunkingEmbeddingPopup = ({ options, goal, onProceed, onCancel }) => {
  const chunkingStrategies = options?.options?.chunking_strategies || options?.chunking_strategies || [];
  const embeddingTechniques = options?.options?.embedding_techniques || options?.embedding_techniques || [];

  const [selectedChunking, setSelectedChunking] = useState(
    () => chunkingStrategies.find(s => s.is_recommended) || chunkingStrategies[0] || null
  );
  const [selectedEmbedding, setSelectedEmbedding] = useState(
    () => embeddingTechniques.find(e => e.is_recommended) || embeddingTechniques[0] || null
  );

  if (!options || options.error) {
    return (
      <div className="popup-overlay">
        <div className="popup-content">
          <h2>ERROR LOADING OPTIONS</h2>
          <p>{options?.error || 'Failed to load options'}</p>
          <button onClick={onCancel}>GO BACK</button>
        </div>
      </div>
    );
  }

  const handleProceed = () => {
    if (!selectedChunking || !selectedEmbedding) {
      alert('Please select both chunking strategy and embedding technique');
      return;
    }
    onProceed(selectedChunking, selectedEmbedding);
  };

  return (
    <div className="popup-overlay">
      <div className="popup-content chunking-embedding-popup">
        <h2>SELECT CHUNKING & EMBEDDING TECHNIQUES</h2>
        <p className="goal-text">{goal}</p>

        <div className="section">
          <h3>CHUNKING STRATEGY</h3>
          <div className="options-grid">
            {chunkingStrategies.map((strategy, idx) => (
              <div
                key={idx}
                className={`option-card ${selectedChunking?.name === strategy.name ? 'selected' : ''} ${strategy.is_recommended ? 'recommended' : ''}`}
                onClick={() => setSelectedChunking(strategy)}
              >
                {strategy.is_recommended && (
                  <div className="recommended-badge">RECOMMENDED</div>
                )}
                <h4>{strategy.name}</h4>
                <p className="description">{strategy.description}</p>
                <div className="specs">
                  <div className="spec-item">
                    <strong>Chunk Size:</strong> {strategy.chunk_size}
                  </div>
                  <div className="spec-item">
                    <strong>Overlap:</strong> {strategy.overlap}
                  </div>
                  <div className="best-for">
                    <strong>Best For:</strong> {strategy.best_for}
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="section">
          <h3>EMBEDDING TECHNIQUE</h3>
          <div className="options-grid">
            {embeddingTechniques.map((technique, idx) => (
              <div
                key={idx}
                className={`option-card ${selectedEmbedding?.name === technique.name ? 'selected' : ''} ${technique.is_recommended ? 'recommended' : ''}`}
                onClick={() => setSelectedEmbedding(technique)}
              >
                {technique.is_recommended && (
                  <div className="recommended-badge">RECOMMENDED</div>
                )}
                <h4>{technique.name}</h4>
                <p className="description">{technique.description}</p>
                <div className="specs">
                  <div className="spec-item">
                    <strong>Model:</strong> {technique.model}
                  </div>
                  <div className="spec-item">
                    <strong>Dimensions:</strong> {technique.dimensions}
                  </div>
                  <div className="spec-item">
                    <strong>Cost:</strong> {technique.cost}
                  </div>
                  <div className="best-for">
                    <strong>Best For:</strong> {technique.best_for}
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="popup-actions">
          <button onClick={onCancel} className="btn-secondary">GO BACK</button>
          <button onClick={handleProceed} className="btn-primary">
            CONTINUE TO TECH STACKS
          </button>
        </div>
      </div>
    </div>
  );
};

export default ChunkingEmbeddingPopup;
