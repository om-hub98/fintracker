import React from 'react';
import { useNavigate } from 'react-router-dom';
import { Sparkles, ArrowRight } from 'lucide-react';

export const QuickPromptBanner: React.FC = () => {
  const navigate = useNavigate();

  const prompts = [
    { label: 'Top 5 Largest Expenses', query: 'What were my 5 largest expenses?' },
    { label: 'Spending on Groceries', query: 'How much did I spend on Groceries?' },
    { label: 'Category Breakdown', query: 'Show my spending breakdown by category' },
    { label: 'Monthly Summary', query: 'Give me a summary of my financial activity this month' },
  ];

  const handlePromptClick = (query: string) => {
    navigate(`/assistant?q=${encodeURIComponent(query)}`);
  };

  return (
    <div className="bg-gradient-to-r from-blue-900 via-[#0F766E] to-[#14B8A6] rounded-2xl p-5 text-white shadow-sm flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
      <div className="flex items-center gap-3">
        <div className="w-10 h-10 rounded-xl bg-white/10 backdrop-blur-md flex items-center justify-center shrink-0">
          <Sparkles className="w-5 h-5 text-teal-200" />
        </div>
        <div>
          <h4 className="text-sm font-semibold tracking-wide flex items-center gap-2">
            Ask FinTracker AI Assistant
            <span className="text-[10px] bg-white/20 px-2 py-0.5 rounded-full font-medium">
              Deterministic Calculations
            </span>
          </h4>
          <p className="text-xs text-teal-50/80 mt-0.5">
            Query your finances in plain English with backend SQL-verified precision.
          </p>
        </div>
      </div>

      <div className="flex flex-wrap items-center gap-2">
        {prompts.map((p) => (
          <button
            key={p.label}
            onClick={() => handlePromptClick(p.query)}
            className="text-xs bg-white/15 hover:bg-white/25 active:bg-white/30 text-white px-3 py-1.5 rounded-lg font-medium transition-all flex items-center gap-1.5 border border-white/10"
          >
            <span>{p.label}</span>
            <ArrowRight className="w-3 h-3 text-teal-200" />
          </button>
        ))}
      </div>
    </div>
  );
};

