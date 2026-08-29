import React from "react";
import { Dna, BookOpen, CheckCircle2, FolderGit2, Info } from "lucide-react";

interface HeaderProps {
  currentTab: "validator" | "library" | "projects";
  setCurrentTab: (tab: "validator" | "library" | "projects") => void;
  onOpenGuide: () => void;
}

export const Header: React.FC<HeaderProps> = ({
  currentTab,
  setCurrentTab,
  onOpenGuide,
}) => {
  return (
    <header className="border-b border-slate-200 bg-white sticky top-0 z-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          {/* Logo & Platform Name */}
          <div
            className="flex items-center gap-3 cursor-pointer"
            onClick={() => setCurrentTab("validator")}
          >
            <div className="w-10 h-10 rounded-lg bg-teal-600 flex items-center justify-center text-white shadow-sm">
              <Dna className="w-6 h-6" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <span className="text-xl font-bold text-slate-900 tracking-tight">
                  PrimerScope
                </span>
                <span className="px-2 py-0.5 text-xs font-medium bg-teal-50 text-teal-700 rounded border border-teal-200">
                  MVP v1.0
                </span>
              </div>
              <p className="text-xs text-slate-500 hidden sm:block">
                ウイルスプライマー統合評価・In-silico PCRプラットフォーム
              </p>
            </div>
          </div>

          {/* Navigation Tabs */}
          <nav className="flex items-center space-x-1 sm:space-x-2">
            <button
              onClick={() => setCurrentTab("validator")}
              className={`flex items-center gap-2 px-3.5 py-2 rounded-md text-sm font-medium transition-colors ${
                currentTab === "validator"
                  ? "bg-slate-100 text-teal-800 font-semibold"
                  : "text-slate-600 hover:text-slate-900 hover:bg-slate-50"
              }`}
            >
              <CheckCircle2 className="w-4 h-4 text-teal-600" />
              <span>自作プライマー検証</span>
            </button>

            <button
              onClick={() => setCurrentTab("library")}
              className={`flex items-center gap-2 px-3.5 py-2 rounded-md text-sm font-medium transition-colors ${
                currentTab === "library"
                  ? "bg-slate-100 text-teal-800 font-semibold"
                  : "text-slate-600 hover:text-slate-900 hover:bg-slate-50"
              }`}
            >
              <BookOpen className="w-4 h-4 text-slate-500" />
              <span>Primer Library</span>
            </button>

            <button
              onClick={() => setCurrentTab("projects")}
              className={`flex items-center gap-2 px-3.5 py-2 rounded-md text-sm font-medium transition-colors ${
                currentTab === "projects"
                  ? "bg-slate-100 text-teal-800 font-semibold"
                  : "text-slate-600 hover:text-slate-900 hover:bg-slate-50"
              }`}
            >
              <FolderGit2 className="w-4 h-4 text-slate-500" />
              <span>プロジェクト・履歴</span>
            </button>

            <button
              onClick={onOpenGuide}
              className="p-2 text-slate-500 hover:text-slate-700 hover:bg-slate-100 rounded-md transition-colors ml-2"
              title="利用ガイド・解析上の注意"
            >
              <Info className="w-5 h-5" />
            </button>
          </nav>
        </div>
      </div>
    </header>
  );
};
