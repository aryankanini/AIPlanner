import { useState } from 'react';

const PdfUploadPopup = ({ goal, onProceed, onCancel }) => {
  const [pdfFiles, setPdfFiles] = useState([]);

  const handleFileChange = (e) => {
    const files = Array.from(e.target.files).filter(
      f => f.type === 'application/pdf' || f.name.toLowerCase().endsWith('.pdf')
    );
    if (files.length !== e.target.files.length) alert('Only PDF files are allowed');
    setPdfFiles(files);
  };

  const handleProceed = () => {
    if (pdfFiles.length === 0) {
      alert('Please upload at least one PDF document');
      return;
    }
    onProceed(pdfFiles);
  };

  return (
    <div className="popup-overlay">
      <div className="popup-content">
        <h2>UPLOAD PDF DOCUMENTS</h2>
        <p className="goal-text">{goal}</p>
        <p style={{ fontSize: '13px', marginBottom: '20px' }}>
          Upload the PDF documents your RAG pipeline will use as its knowledge base.
        </p>

        <input
          type="file"
          accept=".pdf"
          multiple
          onChange={handleFileChange}
          style={{ width: '100%', padding: '15px', border: '2px solid #000', marginBottom: '15px', cursor: 'pointer' }}
        />

        {pdfFiles.length > 0 && (
          <div style={{ padding: '15px', border: '2px solid #000', marginBottom: '20px' }}>
            <strong style={{ display: 'block', marginBottom: '10px' }}>SELECTED FILES ({pdfFiles.length}):</strong>
            <ul style={{ listStyle: 'none', padding: 0, margin: 0 }}>
              {pdfFiles.map((f, i) => (
                <li key={i} style={{ padding: '6px 10px', background: '#f8f8f8', border: '1px solid #000', marginBottom: '4px', fontSize: '12px' }}>
                  {f.name}
                </li>
              ))}
            </ul>
          </div>
        )}

        <div className="popup-actions">
          <button onClick={onCancel} className="btn-secondary">GO BACK</button>
          <button onClick={handleProceed} className="btn-primary">BUILD RAG PIPELINE</button>
        </div>
      </div>
    </div>
  );
};

export default PdfUploadPopup;
