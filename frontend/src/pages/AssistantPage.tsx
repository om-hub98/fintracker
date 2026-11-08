import React, { useState, useEffect, useRef } from 'react';
import { useSearchParams } from 'react-router-dom';
import { ChatMessage } from '../components/assistant/ChatMessage';
import { ChatPromptPills } from '../components/assistant/ChatPromptPills';
import { assistantApi } from '../services/assistantApi';
import { ChatMessage as ChatMessageType } from '../types/assistant';
import { Button } from '../components/common/Button';
import { Send, Bot, ShieldCheck, Trash2 } from 'lucide-react';

export const AssistantPage: React.FC = () => {
  const [searchParams, setSearchParams] = useSearchParams();
  const initialQuery = searchParams.get('q');

  const [messages, setMessages] = useState<ChatMessageType[]>([
    {
      id: 'welcome-1',
      sender: 'assistant',
      content:
        "Hello! I am your FinTracker Financial Assistant. I answer natural language questions about your spending and budgets using verified, deterministic SQL tools.\n\nTry asking me about your category breakdowns, largest expenses, or recent transactions!",
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
    },
  ]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  // Handle URL prefilled query from Dashboard
  useEffect(() => {
    if (initialQuery && !isLoading) {
      sendMessage(initialQuery);
      setSearchParams({});
    }
  }, [initialQuery]);

  const sendMessage = async (questionText: string) => {
    const trimmed = questionText.trim();
    if (!trimmed || isLoading) return;

    const userMessage: ChatMessageType = {
      id: `user-${Date.now()}`,
      sender: 'user',
      content: trimmed,
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
    };

    const loadingAssistantMessage: ChatMessageType = {
      id: `assistant-${Date.now()}`,
      sender: 'assistant',
      content: '',
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
      isLoading: true,
    };

    setMessages((prev) => [...prev, userMessage, loadingAssistantMessage]);
    setInput('');
    setIsLoading(true);

    try {
      const response = await assistantApi.chat({ question: trimmed });

      setMessages((prev) =>
        prev.map((msg) =>
          msg.id === loadingAssistantMessage.id
            ? {
              ...msg,
              content: response.answer,
              toolUsed: response.tool_used,
              verifiedData: response.verified_data,
              isLoading: false,
            }
            : msg
        )
      );
    } catch (err: any) {
      setMessages((prev) =>
        prev.map((msg) =>
          msg.id === loadingAssistantMessage.id
            ? {
              ...msg,
              content:
                'Sorry, I encountered an issue querying your financial records. Please ensure the backend is running and try again.',
              isLoading: false,
            }
            : msg
        )
      );
    } finally {
      setIsLoading(false);
    }
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    sendMessage(input);
  };

  const handleClearHistory = () => {
    setMessages([
      {
        id: `welcome-${Date.now()}`,
        sender: 'assistant',
        content: "Chat cleared. What financial questions would you like to explore?",
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
      },
    ]);
  };

  return (
    <div className="h-[calc(100vh-8.5rem)] flex flex-col bg-white border border-slate-200/80 rounded-2xl shadow-2xs overflow-hidden">
      {/* Assistant Header */}
      <div className="px-6 py-4 border-b border-slate-100 flex items-center justify-between bg-white">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-[#2563EB] to-[#14B8A6] flex items-center justify-center text-white shadow-2xs">
            <Bot className="w-5 h-5" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h2 className="text-sm font-bold text-[#0F172A]">FinTracker AI Copilot</h2>
              <span className="text-[10px] bg-emerald-50 text-[#16A34A] border border-emerald-100 px-2 py-0.5 rounded-full font-semibold flex items-center gap-1">
                <ShieldCheck className="w-3 h-3" /> Zero-Hallucination
              </span>
            </div>
            <p className="text-xs text-slate-400">
              Deterministic calculations via backend Python & SQL aggregations
            </p>
          </div>
        </div>

        <button
          onClick={handleClearHistory}
          className="text-xs text-slate-400 hover:text-slate-600 flex items-center gap-1 p-1.5 rounded-lg hover:bg-slate-100 transition-colors"
          title="Clear conversation"
        >
          <Trash2 className="w-3.5 h-3.5" />
          <span className="hidden sm:inline">Clear Chat</span>
        </button>
      </div>

      {/* Messages Stream */}
      <div className="flex-1 overflow-y-auto p-4 sm:p-6 space-y-5 bg-[#F8FAFC]/50">
        {messages.map((msg) => (
          <ChatMessage key={msg.id} message={msg} />
        ))}
        <div ref={messagesEndRef} />
      </div>

      {/* Suggested Query Chips */}
      <div className="px-6 pt-3 pb-2 bg-white border-t border-slate-100">
        <ChatPromptPills onSelectPrompt={sendMessage} disabled={isLoading} />
      </div>

      {/* Input Form */}
      <div className="p-4 bg-white border-t border-slate-100">
        <form onSubmit={handleSubmit} className="flex items-center gap-2">
          <input
            type="text"
            placeholder="Ask anything about your spending, categories, or recent purchases..."
            value={input}
            onChange={(e) => setInput(e.target.value)}
            disabled={isLoading}
            className="flex-1 bg-[#F8FAFC] border border-slate-200 rounded-xl px-4 py-2.5 text-xs sm:text-sm text-[#0F172A] placeholder:text-slate-400 focus:outline-none focus:border-[#2563EB] focus:ring-1 focus:ring-[#2563EB] transition-colors disabled:opacity-50"
          />
          <Button
            type="submit"
            variant="primary"
            disabled={!input.trim() || isLoading}
            icon={<Send className="w-4 h-4" />}
          >
            <span className="hidden sm:inline">Ask</span>
          </Button>
        </form>
      </div>
    </div>
  );
};

