import React from 'react';
import { Dna, GitBranch, Search, Sparkles } from 'lucide-react';

interface HeaderProps {
  currentTab: 'data' | 'tree' | 'validate' | 'design';
  setCurrentTab: (tab: 'data' | 'tree' | 'validate' | 'design') => void;
  hasSequences: boolean;
  hasTree: boolean;
  inGroupCount: number;
  outGroupCount: number;
}

export const Header: React.FC<HeaderProps> = ({
  currentTab,
  setCurrentTab,
  hasSequences,
  inGroupCount,
  outGroupCount,
}) => {
  const steps = [
    { id: 'data', label: '1. データ取込 & MSA', icon: Dna, enabled: true },
    { id: 'tree', label: '2. 系統樹 & クレード選択', icon: GitBranch, enabled: hasSequences },
    { id: 'validate', label: '3. プライマー検証 (In Silico)', icon: Search, enabled: hasSequences },
    { id: 'design', label: '4. 特異的プライマー自動設計', icon: Sparkles, enabled: hasSequences && inGroupCount > 0 },
  ];

  return (
    <header className="glass-panel sticky top-0 z-50 border-b border-slate-800/80 px-6 py-3.5 mb-6">
      <div className="max-w-7xl mx-auto flex flex-col md:flex-row items-center justify-between gap-4">
        {/* App Branding */}
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-indigo-600 via-sky-500 to-emerald-400 p-0.5 flex items-center justify-center shadow-lg shadow-indigo-500/20">
            <div className="w-full h-full bg-slate-950 rounded-[10px] flex items-center justify-center">
              <Dna className="w-6 h-6 text-sky-400 animate-pulse" />
            </div>
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h1 className="font-bold text-lg text-transparent bg-clip-text bg-gradient-to-r from-white via-slate-200 to-slate-400 tracking-tight">
                PhyloPrimer Analytics
              </h1>
              <span className="text-[10px] font-semibold tracking-wide uppercase px-2 py-0.5 rounded-full bg-indigo-500/10 text-indigo-400 border border-indigo-500/20">
                v1.0
              </span>
            </div>
            <p className="text-xs text-slate-400">
              系統樹クラスタリング &amp; クラスター特異的アレル識別プライマー設計
            </p>
          </div>
        </div>

        {/* Workflow Navigation Tabs */}
        <div className="flex items-center gap-1.5 p-1 bg-slate-900/90 rounded-xl border border-slate-800">
          {steps.map((step) => {
            const Icon = step.icon;
            const isActive = currentTab === step.id;
            return (
              <button
                key={step.id}
                disabled={!step.enabled}
                onClick={() => setCurrentTab(step.id as any)}
                className={`flex items-center gap-2 px-3.5 py-1.5 rounded-lg text-xs font-medium transition-all ${
                  isActive
                    ? 'bg-gradient-to-r from-indigo-600 to-indigo-700 text-white shadow-md shadow-indigo-600/30'
                    : step.enabled
                    ? 'text-slate-300 hover:text-white hover:bg-slate-800/60'
                    : 'text-slate-600 cursor-not-allowed opacity-50'
                }`}
              >
                <Icon className={`w-3.5 h-3.5 ${isActive ? 'text-white' : 'text-slate-400'}`} />
                <span>{step.label}</span>
              </button>
            );
          })}
        </div>

        {/* Clade Status Pill */}
        {hasSequences && (
          <div className="hidden lg:flex items-center gap-2 text-xs bg-slate-900/60 px-3 py-1.5 rounded-lg border border-slate-800">
            <span className="text-slate-400">ターゲット指定:</span>
            <span className="flex items-center gap-1 text-emerald-400 font-medium">
              <span className="w-2 h-2 rounded-full bg-emerald-400"></span>
              In-group: {inGroupCount}
            </span>
            <span className="text-slate-600">|</span>
            <span className="flex items-center gap-1 text-rose-400 font-medium">
              <span className="w-2 h-2 rounded-full bg-rose-400"></span>
              Out-group: {outGroupCount}
            </span>
          </div>
        )}
      </div>
    </header>
  );
};
