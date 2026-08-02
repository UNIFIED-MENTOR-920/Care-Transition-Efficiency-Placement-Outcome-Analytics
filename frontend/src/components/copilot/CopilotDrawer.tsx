import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { X, Send, Sparkles, Bot, User, RefreshCw, FileText } from 'lucide-react';
import { useAppStore } from '../../store/useAppStore';
import { api } from '../../services/api';

const PRESET_PROMPTS = [
  'What is the 30-day forecast for HHS care population?',
  'Analyze current Transfer Efficiency bottlenecks.',
  'Generate an Executive Briefing summary.',
  'What capacity optimization actions are recommended?'
];

export const CopilotDrawer: React.FC = () => {
  const { copilotOpen, setCopilotOpen, chatHistory, addChatMessage, clearChatHistory } = useAppStore();
  const [inputQuery, setInputQuery] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSend = async (queryText: string) => {
    const query = queryText || inputQuery;
    if (!query.trim()) return;

    const userMsg = {
      id: `user_${Date.now()}`,
      sender: 'user' as const,
      text: query,
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    };
    addChatMessage(userMsg);
    setInputQuery('');
    setLoading(true);

    try {
      if (query.toLowerCase().includes('briefing') || query.toLowerCase().includes('summary')) {
        const briefing = await api.getExecutiveBriefing();
        const copilotMsg = {
          id: `copilot_${Date.now()}`,
          sender: 'copilot' as const,
          text: `${briefing.summary_text}\n\nKey Insights:\n${briefing.key_insights.map(i => `• ${i}`).join('\n')}`,
          category: 'Executive Briefing',
          timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
        };
        addChatMessage(copilotMsg);
      } else {
        const res = await api.askCopilot(query);
        const copilotMsg = {
          id: `copilot_${Date.now()}`,
          sender: 'copilot' as const,
          text: res.answer,
          category: res.category,
          timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
        };
        addChatMessage(copilotMsg);
      }
    } catch (err) {
      addChatMessage({
        id: `err_${Date.now()}`,
        sender: 'copilot',
        text: 'I encountered an issue connecting to the CareFlow AI FastAPI engine. Please ensure the backend is running.',
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
      });
    } finally {
      setLoading(false);
    }
  };

  return (
    <AnimatePresence>
      {copilotOpen && (
        <>
          {/* Overlay */}
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={() => setCopilotOpen(false)}
            className="fixed inset-0 bg-black/60 backdrop-blur-sm z-40"
          />

          {/* Drawer */}
          <motion.div
            initial={{ x: '100%' }}
            animate={{ x: 0 }}
            exit={{ x: '100%' }}
            transition={{ type: 'spring', damping: 25, stiffness: 200 }}
            className="fixed right-0 top-0 bottom-0 w-full sm:w-[480px] bg-[#12141D] border-l border-white/10 z-50 flex flex-col shadow-2xl"
          >
            {/* Drawer Header */}
            <div className="p-4 border-b border-white/10 flex items-center justify-between bg-[#1A1D29]/50">
              <div className="flex items-center gap-3">
                <div className="p-2 rounded-xl bg-gradient-to-tr from-brand-500 to-teal-accent text-white">
                  <Sparkles className="w-5 h-5" />
                </div>
                <div>
                  <h3 className="text-sm font-bold text-gray-100">CareFlow AI Copilot</h3>
                  <p className="text-[10px] text-gray-400">Enterprise Decision Intelligence Assistant</p>
                </div>
              </div>
              <div className="flex items-center gap-2">
                <button
                  onClick={clearChatHistory}
                  className="p-1.5 rounded-lg text-gray-400 hover:text-gray-200 hover:bg-white/5 transition-colors"
                  title="Clear Chat"
                >
                  <RefreshCw className="w-4 h-4" />
                </button>
                <button
                  onClick={() => setCopilotOpen(false)}
                  className="p-1.5 rounded-lg text-gray-400 hover:text-gray-200 hover:bg-white/5 transition-colors"
                >
                  <X className="w-5 h-5" />
                </button>
              </div>
            </div>

            {/* Chat Messages */}
            <div className="flex-1 p-4 overflow-y-auto space-y-4">
              {chatHistory.map((msg) => {
                const isUser = msg.sender === 'user';
                return (
                  <div key={msg.id} className={`flex gap-3 ${isUser ? 'flex-row-reverse' : ''}`}>
                    <div className={`w-8 h-8 rounded-xl flex items-center justify-center flex-shrink-0 text-white ${
                      isUser ? 'bg-indigo-600' : 'bg-gradient-to-tr from-brand-500 to-teal-accent'
                    }`}>
                      {isUser ? <User className="w-4 h-4" /> : <Bot className="w-4 h-4" />}
                    </div>

                    <div className={`max-w-[80%] rounded-2xl p-3.5 text-xs leading-relaxed ${
                      isUser
                        ? 'bg-brand-500 text-white rounded-tr-none'
                        : 'bg-[#1A1D29] border border-white/10 text-gray-200 rounded-tl-none shadow-md'
                    }`}>
                      {msg.category && (
                        <div className="text-[10px] font-semibold text-brand-400 uppercase tracking-wider mb-1">
                          {msg.category}
                        </div>
                      )}
                      <div className="whitespace-pre-line">{msg.text}</div>
                      <div className="text-[9px] text-gray-400 mt-2 text-right">{msg.timestamp}</div>
                    </div>
                  </div>
                );
              })}

              {loading && (
                <div className="flex gap-3">
                  <div className="w-8 h-8 rounded-xl bg-gradient-to-tr from-brand-500 to-teal-accent text-white flex items-center justify-center animate-pulse">
                    <Bot className="w-4 h-4" />
                  </div>
                  <div className="bg-[#1A1D29] border border-white/10 p-3.5 rounded-2xl rounded-tl-none text-xs text-gray-400 flex items-center gap-2">
                    <Sparkles className="w-4 h-4 animate-spin text-brand-500" />
                    <span>Evaluating CareFlow Intelligence Models...</span>
                  </div>
                </div>
              )}
            </div>

            {/* Presets */}
            <div className="p-3 border-t border-white/5 bg-white/[0.02]">
              <div className="text-[10px] font-bold text-gray-400 uppercase tracking-wider mb-2">
                Suggested Prompts
              </div>
              <div className="flex flex-wrap gap-1.5">
                {PRESET_PROMPTS.map((prompt, idx) => (
                  <button
                    key={idx}
                    onClick={() => handleSend(prompt)}
                    className="text-[10px] bg-white/5 hover:bg-white/10 text-gray-300 border border-white/10 px-2.5 py-1.5 rounded-lg transition-all text-left"
                  >
                    {prompt}
                  </button>
                ))}
              </div>
            </div>

            {/* Input Box */}
            <div className="p-4 border-t border-white/10 bg-[#1A1D29]">
              <form
                onSubmit={(e) => {
                  e.preventDefault();
                  handleSend(inputQuery);
                }}
                className="flex items-center gap-2"
              >
                <input
                  type="text"
                  value={inputQuery}
                  onChange={(e) => setInputQuery(e.target.value)}
                  placeholder="Ask CareFlow AI Copilot..."
                  className="flex-1 bg-white/5 border border-white/10 rounded-xl px-3.5 py-2 text-xs text-gray-200 focus:outline-none focus:border-brand-500"
                />
                <button
                  type="submit"
                  disabled={loading || !inputQuery.trim()}
                  className="p-2 bg-gradient-to-r from-brand-500 to-indigo-600 hover:opacity-90 disabled:opacity-50 text-white rounded-xl shadow-lg transition-all"
                >
                  <Send className="w-4 h-4" />
                </button>
              </form>
            </div>
          </motion.div>
        </>
      )}
    </AnimatePresence>
  );
};
