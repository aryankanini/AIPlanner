import { useState } from 'react';
import Button from '../ui/Button';

const QuestionsModal = ({ questions, goal, onSubmit, onCancel }) => {
  const [answers, setAnswers] = useState({});

  const handleSubmit = (e) => {
    e.preventDefault();
    
    // Get the questions array - handle both direct array and object with questions property
    const questionsArray = Array.isArray(questions) ? questions : (questions?.questions || []);
    
    // Check if this is from /plan endpoint response (has workflow_type)
    const workflowType = questions?.workflow_type || 'generic';
    
    // For RAG workflow, don't set stage to 'basic'
    const answersToSubmit = {
      ...answers,
      workflow_type: workflowType
    };
    
    // Only add stage for AI workflow
    if (workflowType === 'ai') {
      const currentStage = questionsArray.length > 0 && questionsArray[0].stage 
        ? questionsArray[0].stage 
        : 'basic';
      answersToSubmit.stage = currentStage;
    }
    
    console.log('Submitting answers:', answersToSubmit);
    onSubmit(answersToSubmit);
  };

  // Get the questions array - handle both direct array and object with questions property
  const questionsArray = Array.isArray(questions) ? questions : (questions?.questions || []);

  if (!questionsArray || questionsArray.length === 0) {
    return (
      <div className="modal-overlay">
        <div className="modal-content">
          <h2>ERROR</h2>
          <p>No questions available</p>
          <Button onClick={onCancel}>CANCEL</Button>
        </div>
      </div>
    );
  }

  return (
    <div className="modal-overlay">
      <div className="modal-content">
        <h2>ANSWER THESE QUESTIONS</h2>
        <p className="modal-subtitle">Help us create a better plan for: {goal}</p>
        
        <form onSubmit={handleSubmit}>
          {questionsArray.map((q) => (
            <div key={q.id} className="question-block">
              <label className="question-label">
                {q.question}
                {q.why_asking && <span className="why-asking">({q.why_asking})</span>}
              </label>
              
              {q.type === 'textarea' ? (
                <textarea
                  value={answers[q.question] || ''}
                  onChange={(e) => setAnswers({...answers, [q.question]: e.target.value})}
                  placeholder={q.placeholder || ''}
                  rows={4}
                  required
                />
              ) : q.type === 'select' || q.options ? (
                <select
                  value={answers[q.question] || ''}
                  onChange={(e) => setAnswers({...answers, [q.question]: e.target.value})}
                  required
                >
                  <option value="">Select an option...</option>
                  {q.options && q.options.map((opt, i) => (
                    <option key={i} value={opt}>{opt}</option>
                  ))}
                </select>
              ) : (
                <input
                  type="text"
                  value={answers[q.question] || ''}
                  onChange={(e) => setAnswers({...answers, [q.question]: e.target.value})}
                  required
                />
              )}
            </div>
          ))}
          
          <div className="modal-actions">
            <Button type="button" onClick={onCancel} variant="secondary">CANCEL</Button>
            <Button type="submit">GENERATE PLAN</Button>
          </div>
        </form>
      </div>
    </div>
  );
};

export default QuestionsModal;
