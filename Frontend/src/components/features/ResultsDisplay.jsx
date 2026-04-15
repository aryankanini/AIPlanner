import { renderJSON } from '../../utils/jsonRenderer';
import Button from '../ui/Button';

const ResultsDisplay = ({ result, onReset }) => {
  if (!result) return null;

  // Handle chatbot result
  if (result.is_chatbot) {
    return (
      <div className="results">
        <div className="results-header">
          <h2>CHATBOT GENERATED</h2>
          <Button onClick={onReset} variant="secondary">NEW PLAN</Button>
        </div>
        <div className="chatbot-success">
          <h3>✓ Your chatbot has been created and opened in a new window!</h3>
          <p>Goal: {result.goal}</p>
          {result.chatbot_data?.chatbot_name && (
            <p>Chatbot Name: {result.chatbot_data.chatbot_name}</p>
          )}
          {result.chatbot_data?.description && (
            <p>Description: {result.chatbot_data.description}</p>
          )}
          <Button onClick={() => {
            const chatbotHtml = result.chatbot_data?.html_code;
            if (chatbotHtml) {
              const newWindow = window.open('', '_blank', 'width=800,height=600');
              if (newWindow) {
                newWindow.document.open();
                newWindow.document.write(chatbotHtml);
                newWindow.document.close();
              } else {
                alert('Please allow pop-ups to view the chatbot');
              }
            }
          }}>OPEN CHATBOT AGAIN</Button>
        </div>
      </div>
    );
  }

  // Safely check if result has summary and steps
  if (!result.summary || !result.steps) {
    return (
      <div className="results">
        <div className="results-header">
          <h2>RESULTS</h2>
          <Button onClick={onReset} variant="secondary">NEW PLAN</Button>
        </div>
        <div className="error-message">
          <p>Unable to display results. Invalid response format.</p>
          <pre>{JSON.stringify(result, null, 2)}</pre>
        </div>
      </div>
    );
  }

  // Check if this is a RAG project
  const isRagProject = result.is_rag_project;

  return (
    <div className="results">
      <div className="results-header">
        <h2>{isRagProject ? 'RAG PIPELINE PLAN' : 'EXECUTION RESULTS'}</h2>
        <Button onClick={onReset} variant="secondary">NEW PLAN</Button>
      </div>
      
      {isRagProject && result.pdf_count && (
        <div className="summary">
          <h3>DOCUMENTS PROCESSED</h3>
          <div className="summary-stats">
            <span>PDF FILES: {result.pdf_count}</span>
          </div>
        </div>
      )}
      
      <div className="summary">
        <h3>SUMMARY</h3>
        <div className="summary-stats">
          <span>STEPS: {result.summary?.total_steps || 0}</span>
          <span>TIME: {(result.summary?.actual_time_seconds || 0).toFixed(2)}s</span>
          <span>COST: ${(result.summary?.estimated_cost_usd || 0).toFixed(3)}</span>
          <span>SUCCESS: {Math.round((result.summary?.success_rate || 0) * 100)}%</span>
        </div>
      </div>

      <div className="steps">
        <h3>AGENT EXECUTION</h3>
        {result.steps && result.steps.length > 0 ? (
          result.steps.map((step, index) => (
            <div key={index} className={`step ${step.success ? 'success' : 'error'}`}>
              <div className="step-header">
                <h4>STEP {index + 1}: {step.agent_name}</h4>
                <span className="step-time">{(step.execution_time || 0).toFixed(2)}s</span>
              </div>
              
              {step.success ? (
                <div className="step-data">
                  <div className="json-beautifier">
                    {renderJSON(step.data)}
                  </div>
                </div>
              ) : (
                <div className="step-error">
                  <strong>ERROR:</strong> {step.error || 'Unknown error'}
                </div>
              )}
            </div>
          ))
        ) : (
          <p>No steps to display</p>
        )}
      </div>
    </div>
  );
};

export default ResultsDisplay;
