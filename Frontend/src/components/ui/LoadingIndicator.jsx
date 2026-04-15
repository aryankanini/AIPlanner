import './LoadingIndicator.css';

const LoadingIndicator = ({ message = "PROCESSING...", agents = [] }) => {
  return (
    <div className="loading-container">
      <div className="loading-box">
        <div className="loading-pulse"></div>
        <h3>{message}</h3>
        {agents.length > 0 && (
          <div className="agent-status">
            {agents.map((agent, idx) => (
              <div key={idx} className={`agent-item ${agent.status}`}>
                <span className="agent-name">{agent.name}</span>
                <span className="agent-indicator">{agent.status === 'running' ? '⚡' : '✓'}</span>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default LoadingIndicator;
