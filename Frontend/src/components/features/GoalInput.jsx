import { useState } from 'react';
import Button from '../ui/Button';

const GoalInput = ({ onSubmit, loading }) => {
  const [goal, setGoal] = useState('');
  const [file, setFile] = useState(null);

  const handleSubmit = (e) => {
    e.preventDefault();
    if (goal.trim()) {
      onSubmit(goal.trim(), file);
    }
  };

  const handleFileChange = (e) => {
    const selectedFile = e.target.files[0];
    if (selectedFile) {
      const validTypes = [
        'application/pdf',
        'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
        'application/msword',
        'text/plain'
      ];
      const validExtensions = ['.pdf', '.docx', '.doc', '.txt'];
      const fileExtension = selectedFile.name.toLowerCase().slice(selectedFile.name.lastIndexOf('.'));
      
      if (validTypes.includes(selectedFile.type) || validExtensions.includes(fileExtension)) {
        setFile(selectedFile);
      } else {
        alert('Please upload PDF, DOC, DOCX, or TXT files only');
        e.target.value = '';
      }
    }
  };

  return (
    <div className="goal-input">
      <h1>The All-IN-ONE PLANNER</h1>
      <form onSubmit={handleSubmit}>
        <textarea
          value={goal}
          onChange={(e) => setGoal(e.target.value)}
          placeholder="DESCRIBE YOUR PROJECT OR GOAL..."
          rows={4}
          disabled={loading}
          required
        />
        
        <div className="file-upload-section">
          <label htmlFor="file-upload" className="file-upload-label">
            UPLOAD REQUIREMENTS (OPTIONAL)
          </label>
          <input
            id="file-upload"
            type="file"
            accept=".pdf,.docx,.doc,.txt"
            onChange={handleFileChange}
            disabled={loading}
            className="file-input"
          />
          {file && (
            <div className="file-selected">
              SELECTED: {file.name}
              <button 
                type="button" 
                onClick={() => setFile(null)}
                className="remove-file"
              >
                REMOVE
              </button>
            </div>
          )}
        </div>

        <Button type="submit" disabled={loading || !goal.trim()}>
          {loading ? 'PROCESSING...' : 'EXECUTE PLAN'}
        </Button>
      </form>
    </div>
  );
};

export default GoalInput;