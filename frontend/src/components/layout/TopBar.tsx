import React, { useState, useEffect } from 'react';
import { Menu, Plus, User, CreditCard } from 'lucide-react';
import { Button } from '../common/Button';
import { getStoredUserId, setStoredUserId } from '../../services/api';
import { useNavigate } from 'react-router-dom';

interface TopBarProps {
  onMenuClick: () => void;
  onOpenAddModal: () => void;
}

export const TopBar: React.FC<TopBarProps> = ({ onMenuClick, onOpenAddModal }) => {
  const [userId, setUserId] = useState(getStoredUserId());
  const navigate = useNavigate();

  useEffect(() => {
    const handleUserChange = () => {
      setUserId(getStoredUserId());
    };
    window.addEventListener('user_id_changed', handleUserChange);
    return () => window.removeEventListener('user_id_changed', handleUserChange);
  }, []);

  const handleUserSelect = (e: React.ChangeEvent<HTMLSelectElement>) => {
    const newId = e.target.value;
    setStoredUserId(newId);
    setUserId(newId);
  };

  return (
    <header className="h-16 bg-white border-b border-slate-200/80 sticky top-0 z-20 px-4 sm:px-6 flex items-center justify-between">
      {/* Left side: Hamburger on mobile + Title/Context */}
      <div className="flex items-center gap-3">
        <button
          onClick={onMenuClick}
          className="p-2 -ml-2 rounded-lg text-slate-500 hover:text-slate-700 hover:bg-slate-100 lg:hidden focus:outline-none"
          aria-label="Toggle navigation"
        >
          <Menu className="w-5 h-5" />
        </button>

        <div className="hidden sm:flex items-center gap-2">
          <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider">Workspace</span>
          <span className="text-xs text-slate-300">/</span>
          <span className="text-xs font-medium text-slate-700">Financial Overview</span>
        </div>
      </div>

      {/* Right side: User selector & Quick action buttons */}
      <div className="flex items-center gap-3">
        {/* User context selector */}
        <div className="flex items-center gap-1.5 bg-[#F8FAFC] border border-slate-200/80 rounded-lg px-2.5 py-1 text-xs">
          <User className="w-3.5 h-3.5 text-slate-400" />
          <span className="text-slate-400 text-[11px] hidden md:inline">User:</span>
          <select
            value={userId}
            onChange={handleUserSelect}
            className="bg-transparent font-medium text-[#0F172A] focus:outline-none cursor-pointer"
          >
            <option value="demo-user-1">demo-user-1 (Primary)</option>
            <option value="user_test_2">user_test_2 (Empty)</option>
            <option value="hackathon-judge">hackathon-judge</option>
          </select>
        </div>

        {/* Quick PayPal Pay shortcut */}
        <Button
          variant="outline"
          size="sm"
          icon={<CreditCard className="w-3.5 h-3.5 text-[#0F766E]" />}
          onClick={() => navigate('/checkout')}
          className="hidden sm:inline-flex text-[#0F766E] border-teal-200 hover:bg-teal-50"
        >
          PayPal Pay
        </Button>

        {/* New Transaction button */}
        <Button
          variant="primary"
          size="sm"
          icon={<Plus className="w-4 h-4" />}
          onClick={onOpenAddModal}
        >
          <span className="hidden xs:inline">Add Transaction</span>
          <span className="xs:hidden">Add</span>
        </Button>
      </div>
    </header>
  );
};

