import React, { useState, useEffect, useRef } from 'react';
import { MessageSquare, X, Send, ShieldCheck, ChevronDown } from 'lucide-react';
import chatbotApi from '../services/chatbot';

const ChatAssistant = () => {
  const [isOpen, setIsOpen] = useState(false);
  const [query, setQuery] = useState('');
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);
  const scrollRef = useRef(null);
  
  // Initialize with welcome message and tip of the day
  useEffect(() => {
    const initChat = async () => {
      try {
        const tipData = await chatbotApi.getTipOfTheDay();
        
        setMessages([
          {
            id: 'welcome',
            type: 'bot',
            text: "Hello! I'm your LinkGuard Security Assistant. How can I help you stay safe today?",
            time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
          },
          {
            id: 'tip',
            type: 'bot',
            isTip: true,
            text: `Security Tip: ${tipData.tip}`,
            time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
          }
        ]);
      } catch (error) {
        console.error("Chat init failed:", error);
      }
    };
    
    initChat();
  }, []);

  // Auto-scroll to bottom
  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [messages, isOpen]);

  const handleSend = async (text) => {
    if (!text?.trim()) return;
    
    const userMsg = {
      id: Date.now(),
      type: 'user',
      text: text.trim(),
      time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    };

    setMessages(prev => [...prev, userMsg]);
    setQuery('');
    setLoading(true);

    try {
      const response = await chatbotApi.askChatbot(text.trim());
      const botMsg = {
        id: Date.now() + 1,
        type: 'bot',
        text: response.answer,
        time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
      };
      setMessages(prev => [...prev, botMsg]);
    } catch {
      const errorMsg = {
        id: Date.now() + 1,
        type: 'bot',
        text: "Sorry, I'm having trouble connecting to the security database. Please try again later.",
        time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
      };
      setMessages(prev => [...prev, errorMsg]);
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    handleSend(query);
  };

  // Floating button - responsive positioning
  const floatingButton = (
    <button
      onClick={() => setIsOpen(true)}
      className="fixed bottom-4 sm:bottom-6 right-4 sm:right-6 z-50 bg-indigo-600 hover:bg-indigo-700 text-white p-3 sm:p-4 rounded-full shadow-lg transition-all duration-300 hover:scale-110 flex items-center justify-center group"
      title="Security Assistant"
    >
      <MessageSquare className="w-5 h-5 sm:w-6 sm:h-6" />
      {/* Notification dot */}
      <span className="absolute -top-1 -right-1 flex h-2.5 w-2.5 sm:h-3 sm:w-3">
        <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-indigo-400 opacity-75"></span>
        <span className="relative inline-flex rounded-full h-2.5 w-2.5 sm:h-3 sm:w-3 bg-indigo-500"></span>
      </span>
    </button>
  );

  // Chat window - fully responsive
  const chatWindow = (
    <div className="fixed inset-0 sm:inset-auto sm:bottom-4 sm:right-4 sm:left-auto left-0 z-50 flex items-end sm:items-start justify-start sm:justify-end">
      {/* Backdrop for mobile */}
      <div 
        className="absolute inset-0 bg-black/50 sm:hidden"
        onClick={() => setIsOpen(false)}
      />
      
      {/* Chat container */}
      <div className="relative bg-white dark:bg-slate-900 w-full sm:w-80 md:w-96 h-[calc(100vh-4rem)] sm:h-[500px] sm:max-h-[600px] rounded-none sm:rounded-2xl shadow-2xl flex flex-col border border-slate-200 dark:border-slate-800 overflow-hidden animate-in slide-in-from-bottom duration-300">
        {/* Header */}
        <div className="bg-indigo-600 p-3 sm:p-4 flex items-center justify-between text-white shadow-md shrink-0">
          <div className="flex items-center gap-2 sm:gap-3">
            <div className="bg-white/20 p-1.5 sm:p-2 rounded-lg">
              <ShieldCheck className="w-4 h-5 sm:w-5" />
            </div>
            <div>
              <h3 className="font-semibold text-sm sm:text-base">Security Assistant</h3>
              <p className="text-[10px] sm:text-xs text-indigo-100 uppercase tracking-wider hidden sm:block">Powered by AI</p>
            </div>
          </div>
          <div className="flex items-center gap-1">
            {/* Mobile: show close at top, desktop: close in header */}
            <button 
              onClick={() => setIsOpen(false)}
              className="sm:hidden p-2 hover:bg-white/10 rounded-full transition-colors"
            >
              <ChevronDown className="w-5 h-5" />
            </button>
            <button 
              onClick={() => setIsOpen(false)}
              className="hidden sm:block p-1.5 sm:p-2 hover:bg-white/10 rounded-full transition-colors"
            >
              <X className="w-4 h-5 sm:w-5" />
            </button>
          </div>
        </div>

        {/* Messages Area */}
        <div 
          ref={scrollRef}
          className="flex-1 overflow-y-auto p-3 sm:p-4 space-y-3 sm:space-y-4 scroll-smooth bg-slate-50 dark:bg-slate-950/50"
        >
          {messages.map((msg) => (
            <div 
              key={msg.id} 
              className={`flex ${msg.type === 'user' ? 'justify-end' : 'justify-start'}`}
            >
              <div 
                className={`max-w-[90%] sm:max-w-[85%] rounded-xl sm:rounded-2xl p-2.5 sm:p-3 text-xs sm:text-sm shadow-sm ${
                  msg.type === 'user' 
                    ? 'bg-indigo-600 text-white rounded-tr-sm sm:rounded-tr-none' 
                    : msg.isTip 
                      ? 'bg-indigo-50 dark:bg-indigo-900/20 border border-indigo-100 dark:border-indigo-800 text-indigo-800 dark:text-indigo-200 rounded-tl-sm sm:rounded-tl-none italic' 
                      : 'bg-white dark:bg-slate-800 text-slate-700 dark:text-slate-200 border border-slate-100 dark:border-slate-700 rounded-tl-sm sm:rounded-tl-none'
                }`}
              >
                <p className="whitespace-pre-wrap">{msg.text}</p>
                <span className={`text-[10px] block mt-1 opacity-50 ${msg.type === 'user' ? 'text-right' : ''}`}>
                  {msg.time}
                </span>
              </div>
            </div>
          ))}
          {loading && (
            <div className="flex justify-start">
              <div className="bg-white dark:bg-slate-800 rounded-xl sm:rounded-2xl rounded-tl-none p-2.5 sm:p-3 shadow-sm border border-slate-100 dark:border-slate-700">
                <div className="flex gap-1">
                  <div className="w-2 sm:w-1.5 h-2 sm:h-1.5 bg-indigo-500 rounded-full animate-bounce"></div>
                  <div className="w-2 sm:w-1.5 h-2 sm:h-1.5 bg-indigo-500 rounded-full animate-bounce [animation-delay:-0.15s]"></div>
                  <div className="w-2 sm:w-1.5 h-2 sm:h-1.5 bg-indigo-500 rounded-full animate-bounce [animation-delay:-0.3s]"></div>
                </div>
              </div>
            </div>
          )}
        </div>

        {/* Input Area */}
        <div className="p-3 sm:p-4 bg-white dark:bg-slate-900 border-t border-slate-100 dark:border-slate-800 shrink-0">
          <form 
            onSubmit={handleSubmit}
            className="flex items-center gap-2"
          >
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Ask about security..."
              className="flex-1 bg-slate-50 dark:bg-slate-800 border-none rounded-xl px-3 sm:px-4 py-2.5 text-xs sm:text-sm focus:ring-2 focus:ring-indigo-500 placeholder:text-slate-400 dark:text-slate-200 transition-all shadow-inner"
            />
            <button
              disabled={!query.trim() || loading}
              type="submit"
              className="bg-indigo-600 hover:bg-indigo-700 disabled:opacity-50 disabled:cursor-not-allowed text-white p-2.5 rounded-xl transition-all shadow-md active:scale-95"
            >
              <Send className="w-4 h-4" />
            </button>
          </form>
        </div>
      </div>
    </div>
  );

  return (
    <>
      {!isOpen && floatingButton}
      {isOpen && chatWindow}
    </>
  );
};

export default ChatAssistant;