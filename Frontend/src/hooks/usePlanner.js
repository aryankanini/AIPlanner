import { useState } from 'react';
import { plannerAPI } from '../services/api';

export const usePlanner = () => {
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [questions, setQuestions] = useState(null);
  const [chunkingEmbedding, setChunkingEmbedding] = useState(null);
  const [techStacks, setTechStacks] = useState(null);
  const [pdfUpload, setPdfUpload] = useState(null);
  const [currentGoal, setCurrentGoal] = useState(null);
  const [previousAnswers, setPreviousAnswers] = useState({});

  const submitGoal = async (goal, file = null) => {
    setLoading(true);
    setError(null);
    
    try {
      const response = await plannerAPI.submitGoal(goal, file);

      if (response.is_chatbot) {
        const chatbotHtml = response.chatbot_data?.html_code;
        console.log('Chatbot response:', response);
        console.log('HTML code length:', chatbotHtml?.length);
        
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
        setResult(response);
      } else if (response.requires_questions) {
        // Store workflow type in questions object
        const questionsWithType = {
          ...response,
          workflow_type: response.workflow_type
        };
        setQuestions(questionsWithType);
        setCurrentGoal(goal);
      } else {
        setResult(response);
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const submitAnswers = async (answers) => {
    setLoading(true);
    setError(null);
    
    try {
      const allAnswers = { ...previousAnswers, ...answers };
      
      // Ensure workflow_type and layer are preserved
      if (questions?.workflow_type && !allAnswers.workflow_type) {
        allAnswers.workflow_type = questions.workflow_type;
      }
      if (questions?.layer) {
        allAnswers.layer = questions.layer;
      }
      
      const response = await plannerAPI.submitWithAnswers(currentGoal, allAnswers);
      
      if (response.requires_questions) {
        // Next layer of questions
        setPreviousAnswers(allAnswers);
        setQuestions(response);
      } else if (response.show_chunking_embedding) {
        // RAG workflow - show chunking/embedding options
        setPreviousAnswers(allAnswers);
        setChunkingEmbedding(response);
        setQuestions(null);
      } else if (response.show_tech_stacks) {
        // Show tech stacks popup
        setPreviousAnswers(allAnswers);
        setTechStacks(response);
        setQuestions(null);
      } else if (response.is_chatbot) {
        const chatbotHtml = response.steps?.[0]?.data?.html_code;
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
        setResult(response);
        setQuestions(null);
        setPreviousAnswers({});
      } else {
        // Final result
        setResult(response);
        setQuestions(null);
        setChunkingEmbedding(null);
        setTechStacks(null);
        setPreviousAnswers({});
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const proceedWithChunkingEmbedding = async (selectedChunking, selectedEmbedding) => {
    setLoading(true);
    setError(null);
    
    try {
      const allAnswers = {
        ...previousAnswers,
        selected_chunking: selectedChunking,
        selected_embedding: selectedEmbedding
      };
      
      const response = await plannerAPI.proceedChunkingEmbedding(currentGoal, allAnswers);
      
      if (response.show_tech_stacks) {
        setPreviousAnswers(allAnswers);
        setTechStacks(response);
        setChunkingEmbedding(null);
      } else {
        setResult(response);
        setChunkingEmbedding(null);
        setTechStacks(null);
        setPreviousAnswers({});
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const proceedWithTechStack = async (selectedTechStack) => {
    setLoading(true);
    setError(null);
    
    try {
      const allAnswers = {
        ...previousAnswers,
        selected_tech_stack: selectedTechStack
      };
      
      const response = await plannerAPI.proceedTechStack(currentGoal, allAnswers);
      
      if (response.show_pdf_upload) {
        setPreviousAnswers(allAnswers);
        setPdfUpload(response);
        setTechStacks(null);
      } else {
        setResult(response);
        setTechStacks(null);
        setChunkingEmbedding(null);
        setPreviousAnswers({});
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const executeRagWithPdfs = async (pdfFiles) => {
    setLoading(true);
    setError(null);
    try {
      const techStack = previousAnswers.selected_tech_stack || {};
      const response = await plannerAPI.executeRagWithPdfs(currentGoal, previousAnswers, techStack, pdfFiles);
      setResult(response);
      setPdfUpload(null);
      setTechStacks(null);
      setPreviousAnswers({});
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const reset = () => {
    setResult(null);
    setError(null);
    setQuestions(null);
    setChunkingEmbedding(null);
    setTechStacks(null);
    setPdfUpload(null);
    setCurrentGoal(null);
    setPreviousAnswers({});
  };

  return {
    result,
    loading,
    error,
    questions,
    chunkingEmbedding,
    techStacks,
    pdfUpload,
    submitGoal,
    submitAnswers,
    proceedWithChunkingEmbedding,
    proceedWithTechStack,
    executeRagWithPdfs,
    reset
  };
};
