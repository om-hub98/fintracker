import React, { useState } from 'react';
import { ChatMessage as ChatMessageType } from '../../types/assistant';
import { Bot, User, Database, ChevronDown, ChevronUp, CheckCircle2 } from 'lucide-react';

interface ChatMessageProps {
  message: ChatMessageType;
}

export const ChatMessage: React.FC<ChatMessageProps> = ({ message }) => {
  const isUser = message.sender === 'user';
  const [showVerifiedData, setShowVerifiedData] = useState(false);

  return (
    <div className={`flex gap-3 max-w-3xl ${isUser ? 'ml-auto flex-row-reverse' : 'mr-auto'}`}>
      {/* Avatar Icon */}
      <div
        className={`w-8 h-8 rounded-xl flex items-center justify-center shrink-0 shadow-2xs ${isUser
            ? 'bg-[#0F172A] text-white'
            : 'bg-gradient-to-tr from-[#2563EB] to-[#14B8A6] text-white'
          }`}
      >
        {isUser ? <User className="w-4 h-4" /> : <Bot className="w-4 h-4" />}
      </div>

      {/* Bubble Container */}
      <div className={`space-y-2 max-w-[85%] ${isUser ? 'items-end' : 'items-start'}`}>
        <div
          className={`p-4 rounded-2xl text-xs sm:text-sm leading-relaxed shadow-xs ${isUser
              ? 'bg-[#0F172A] text-white rounded-tr-xs'
              : 'bg-white border border-slate-200/90 text-[#0F172A] rounded-tl-xs'
            }`}
        >
          {message.isLoading ? (
            <div className="flex items-center gap-2 py-1">
              <span className="w-2 h-2 rounded-full bg-[#14B8A6] animate-bounce" />
              <span className="w-2 h-2 rounded-full bg-[#14B8A6] animate-bounce [animation-delay:0.2s]" />
              <span className="w-2 h-2 rounded-full bg-[#14B8A6] animate-bounce [animation-delay:0.4s]" />
              <span className="text-xs text-slate-400 font-normal ml-2">Consulting verified database...</span>
            </div>
          ) : (
            <div className="whitespace-pre-line font-normal">{message.content}</div>
          )}
        </div>

        {/* Deterministic Data Inspector Accordion */}
        {!isUser && !message.isLoading && message.toolUsed && (
          <div className="bg-slate-50 border border-slate-200/80 rounded-xl overflow-hidden text-xs">
            <button
              onClick={() => setShowVerifiedData(!showVerifiedData)}
              className="w-full px-3 py-2 flex items-center justify-between text-slate-600 hover:text-[#0F172A] hover:bg-slate-100/70 transition-colors"
            >
              <div className="flex items-center gap-1.5 font-medium">
                <CheckCircle2 className="w-3.5 h-3.5 text-[#16A34A]" />
                <span className="text-[11px] font-mono text-[#0F766E]">
                  Tool: {message.toolUsed}
                </span>
                <span className="text-[10px] text-slate-400 bg-white border border-slate-200 px-1.5 py-0.2 rounded font-sans">
                  Deterministic
                </span>
              </div>
              <div className="flex items-center gap-1 text-[11px] text-slate-400">
                <span>{showVerifiedData ? 'Hide calculations' : 'Inspect SQL data'}</span>
                {showVerifiedData ? (
                  <ChevronUp className="w-3.5 h-3.5" />
                ) : (
                  <ChevronDown className="w-3.5 h-3.5" />
                )}
              </div>
            </button>

            {showVerifiedData && message.verifiedData && (
              <div className="p-3 bg-white border-t border-slate-200/60 font-mono text-[11px] text-slate-700 overflow-x-auto max-h-48">
                <pre>{JSON.stringify(message.verifiedData, null, 2)}</pre>
              </div>
            )}
          </div>
        )}

        {/* Timestamp */}
        <div className={`text-[10px] text-slate-400 px-1 ${isUser ? 'text-right' : 'text-left'}`}>
          {message.timestamp}
        </div>
      </div>
    </div>
  );
};

