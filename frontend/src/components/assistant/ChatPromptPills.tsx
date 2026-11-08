import React from 'react';
import { Sparkles } from 'lucide-react';

interface ChatPromptPillsProps {
  onSelectPrompt: (prompt: string) => void;
  disabled?: boolean;
}

export const ChatPromptPills: React.FC<ChatPromptPillsProps> = ({
  onSelectPrompt,
  disabled = false,
}) => {
  const suggestions = [
    'How much did I spend on Groceries?',
    'What were my 5 largest expenses?',
    'Show my spending breakdown by category',
    'Show my recent transactions',
    'What is my total income vs expense?',
  ];

  return (
    <div className="space-y-2">
      <div className="flex items-center gap-1.5 text-xs text-slate-500 font-medium">
        <Sparkles className="w-3.5 h-3.5 text-[#14B8A6]" />
        <span>Suggested verified queries:</span>
      </div>
      <div className="flex flex-wrap gap-2">
        {suggestions.map((s) => (
          <button
            key={s}
            onClick={() => onSelectPrompt(s)}
            disabled={disabled}
            className="text-xs bg-white hover:bg-slate-50 border border-slate-200/90 text-slate-700 px-3 py-1.5 rounded-lg transition-colors shadow-2xs hover:border-[#14B8A6] focus:outline-none focus:ring-1 focus:ring-[#14B8A6] disabled:opacity-50 text-left"
          >
            {s}
          </button>
        ))}
      </div>
    </div>
  );
};

