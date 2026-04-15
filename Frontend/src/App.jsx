import { usePlanner } from './hooks/usePlanner';
import GoalInput from './components/features/GoalInput';
import ResultsDisplay from './components/features/ResultsDisplay';
import QuestionsModal from './components/features/QuestionsModal';
import ChunkingEmbeddingPopup from './components/features/ChunkingEmbeddingPopup';
import TechStackPopup from './components/features/TechStackPopup';
import PdfUploadPopup from './components/features/PdfUploadPopup';
import LoadingIndicator from './components/ui/LoadingIndicator';
import './App.css';

function App() {
  const { loading, result, error, questions, chunkingEmbedding, techStacks, pdfUpload, submitGoal, submitAnswers, proceedWithChunkingEmbedding, proceedWithTechStack, executeRagWithPdfs, reset } = usePlanner();

  return (
    <div className="app">
      <div className="container">
        {loading && <LoadingIndicator message="PROCESSING YOUR REQUEST..." />}
        
        {!result && !questions && !chunkingEmbedding && !techStacks && !pdfUpload && (
          <GoalInput onSubmit={submitGoal} loading={loading} />
        )}
        
        {error && (
          <div className="error">
            <h3>EXECUTION ERROR</h3>
            <p>{error}</p>
            <button onClick={reset}>RETRY</button>
          </div>
        )}
        
        {questions && (
          <QuestionsModal
            questions={questions}
            goal={questions.goal}
            onSubmit={submitAnswers}
            onCancel={reset}
          />
        )}
        
        {chunkingEmbedding && (
          <ChunkingEmbeddingPopup
            options={chunkingEmbedding}
            goal={chunkingEmbedding.goal}
            onProceed={proceedWithChunkingEmbedding}
            onCancel={reset}
          />
        )}
        
        {techStacks && (
          <TechStackPopup
            techStacks={techStacks}
            goal={techStacks.goal}
            onProceed={proceedWithTechStack}
            onCancel={reset}
          />
        )}
        
        <ResultsDisplay result={result} onReset={reset} />

        {pdfUpload && <PdfUploadPopup goal={pdfUpload.goal} onProceed={executeRagWithPdfs} onCancel={reset} />}
      </div>
    </div>
  );
}

export default App;