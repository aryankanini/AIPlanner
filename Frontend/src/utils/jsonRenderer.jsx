export const renderStepDetails = (step) => {
  return (
    <div className="step-details">
      <div className="step-info">
        <span className="step-number">Step {step.step_number}</span>
        <h5 className="step-title">{step.title}</h5>
      </div>
      <p className="step-description">{step.description}</p>
      <div className="step-meta">
        <span className="time-badge">{step.estimated_time}</span>
        {step.materials_needed?.length > 0 && (
          <div className="materials">
            <strong>Materials:</strong> {step.materials_needed.join(', ')}
          </div>
        )}
        {step.tips?.length > 0 && (
          <div className="tips">
            <strong>Tips:</strong>
            <ul>
              {step.tips.map((tip, i) => <li key={i}>{tip}</li>)}
            </ul>
          </div>
        )}
      </div>
    </div>
  );
};

export const renderJSON = (data) => {
  // Special handling for detailed_steps
  if (Array.isArray(data) && data.length > 0 && data[0].step_number) {
    return (
      <div className="detailed-steps">
        {data.map((step, index) => (
          <div key={index} className="step-card">
            {renderStepDetails(step)}
          </div>
        ))}
      </div>
    );
  }
  
  if (Array.isArray(data)) {
    return (
      <div className="json-array">
        {data.map((item, index) => (
          <div key={index} className="json-array-item">
            <span className="json-bullet">▪</span>
            <div className="json-item-content">
              {typeof item === 'object' && item !== null ? renderJSON(item) : 
               <span className="json-string">{String(item)}</span>}
            </div>
          </div>
        ))}
      </div>
    );
  }
  
  if (typeof data === 'object' && data !== null) {
    return (
      <div className="json-object">
        {Object.entries(data).map(([key, value]) => (
          <div key={key} className="json-property">
            <span className="json-key">{key.toUpperCase().replace(/_/g, ' ')}:</span>
            <div className="json-value">
              {typeof value === 'object' ? renderJSON(value) : 
               <span className="json-string">{String(value)}</span>}
            </div>
          </div>
        ))}
      </div>
    );
  }
  
  return <span className="json-string">{String(data)}</span>;
};