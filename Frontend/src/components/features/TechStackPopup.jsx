import { useState } from 'react';
import './TechStackPopup.css';

const TechStackPopup = ({ techStacks, goal, onProceed, onCancel }) => {
  const stackData = techStacks?.tech_stacks || techStacks;
  const stacks = stackData?.recommended_stacks || [];
  const recommendedIndex = stacks.findIndex(s => s.is_recommended);
  const initialIndex = recommendedIndex !== -1 ? recommendedIndex : 0;

  const [selectedStack, setSelectedStack] = useState(initialIndex);
  const [pdfFiles, setPdfFiles] = useState([]);

  const isRagWorkflow = techStacks?.workflow_type === 'rag';

  if (!techStacks || stackData.error) {
    return (
      <div className="popup-overlay">
        <div className="popup-content">
          <h2>ERROR LOADING TECH STACKS</h2>
          <p>{stackData?.error || 'Failed to load recommendations'}</p>
          <button onClick={onCancel}>GO BACK</button>
        </div>
      </div>
    );
  }

  const trending = stackData.trending_technologies || [];

  const handleFileChange = (e) => {
    const files = Array.from(e.target.files);
    const validFiles = files.filter(file => {
      const validTypes = ['application/pdf'];
      return validTypes.includes(file.type) || file.name.toLowerCase().endsWith('.pdf');
    });
    
    if (validFiles.length !== files.length) {
      alert('Only PDF files are allowed');
    }
    
    setPdfFiles(validFiles);
  };

  const handleProceed = () => {
    if (isRagWorkflow && pdfFiles.length === 0) {
      alert('Please upload at least one PDF document for the RAG pipeline');
      return;
    }
    onProceed(stacks[selectedStack], isRagWorkflow ? pdfFiles : null);
  };

  return (
    <div className="popup-overlay">
      <div className="popup-content tech-stack-popup">
        <h2>RECOMMENDED TECH STACKS</h2>
        <p className="goal-text">{goal}</p>

        <div className="stacks-grid">
          {stacks.slice(0, 3).map((stack, idx) => (
            <div 
              key={idx} 
              className={`stack-card ${selectedStack === idx ? 'selected' : ''} ${stack.is_recommended ? 'recommended' : ''}`}
              onClick={() => setSelectedStack(idx)}
            >
              {stack.is_recommended && (
                <>
                  <div className="recommended-badge">RECOMMENDED</div>
                  <div className="recommendation-reason">{stack.recommendation_reason}</div>
                </>
              )}
              <h3>{stack.stack_name}</h3>
              <p className="use-case">{stack.use_case}</p>
              
              <div className="tech-list">
                {Object.entries(stack.technologies || {}).slice(0, 3).map(([key, tech]) => (
                  <div key={key} className="tech-item">
                    <strong>{tech.name}</strong>
                    <span className="version">{tech.version}</span>
                  </div>
                ))}
              </div>

              <div className="stack-meta">
                <span className="badge">{stack.learning_curve}</span>
                <span className="badge">{stack.popularity_2024}</span>
              </div>
              <div className="cost">{stack.estimated_cost}</div>
            </div>
          ))}
        </div>

        {trending.length > 0 && (
          <div className="trending-section">
            <h3>TRENDING TECHNOLOGIES 2024-2025</h3>
            <div className="trending-grid">
              {trending.slice(0, 6).map((tech, idx) => (
                <div key={idx} className="trending-item">
                  <strong>{tech.name}</strong>
                  <span className="category">{tech.category}</span>
                  {tech.github_stars && <span className="stars">{tech.github_stars} STARS</span>}
                </div>
              ))}
            </div>
          </div>
        )}

        {isRagWorkflow && (
          <div className="pdf-upload-section">
            <h3>UPLOAD PDF DOCUMENTS</h3>
            <p className="upload-hint">Upload one or multiple PDFs to feed context into your RAG pipeline</p>
            <input
              type="file"
              accept=".pdf"
              multiple
              onChange={handleFileChange}
              className="pdf-input"
            />
            {pdfFiles.length > 0 && (
              <div className="selected-files">
                <strong>Selected Files ({pdfFiles.length}):</strong>
                <ul>
                  {pdfFiles.map((file, idx) => (
                    <li key={idx}>{file.name}</li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        )}

        <div className="popup-actions">
          <button onClick={onCancel} className="btn-secondary">GO BACK</button>
          <button onClick={handleProceed} className="btn-primary">
            PROCEED WITH {stacks[selectedStack]?.stack_name || 'SELECTED STACK'}
          </button>
        </div>
      </div>
    </div>
  );
};

export default TechStackPopup;
