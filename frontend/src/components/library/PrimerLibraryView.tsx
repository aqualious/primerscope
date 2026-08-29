import React, { useState } from "react";
import type { DemoDataset } from "../../types/bio";
import { BookOpen, Search, Send, CheckCircle2 } from "lucide-react";

interface PrimerLibraryViewProps {
  demoDatasets: DemoDataset[];
  onSendToValidator: (demo: DemoDataset) => void;
}

export const PrimerLibraryView: React.FC<PrimerLibraryViewProps> = ({
  demoDatasets,
  onSendToValidator,
}) => {
  const [searchQuery, setSearchQuery] = useState<string>("");

  const filtered = demoDatasets.filter(
    (d) =>
      d.title.toLowerCase().includes(searchQuery.toLowerCase()) ||
      d.virus.toLowerCase().includes(searchQuery.toLowerCase()) ||
      d.target_gene.toLowerCase().includes(searchQuery.toLowerCase())
  );

  return (
    <div className="space-y-6">
      {/* Header & Search */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 pb-4 border-b border-slate-200">
        <div>
          <div className="flex items-center gap-2">
            <BookOpen className="w-5 h-5 text-teal-600" />
            <h2 className="text-lg font-bold text-slate-900">
              Primer Library (公開プライマーデータベース)
            </h2>
            <span className="px-2 py-0.5 text-xs font-semibold bg-amber-50 text-amber-700 border border-amber-200 rounded">
              先行プレビュー
            </span>
          </div>
          <p className="text-xs text-slate-500 mt-0.5">
            論文や公的機関で発表された検証済みウイルスプライマーを検索・比較
          </p>
        </div>

        <div className="relative w-full md:w-72">
          <Search className="w-4 h-4 text-slate-400 absolute left-3 top-2.5" />
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder="ウイルス名、遺伝子、論文DOIで検索..."
            className="w-full pl-9 pr-4 py-2 bg-white border border-slate-300 rounded-lg text-xs text-slate-800 placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-teal-500/30 focus:border-teal-600"
          />
        </div>
      </div>

      {/* Primer Set Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
        {filtered.map((item) => (
          <div
            key={item.id}
            className="bg-white rounded-xl border border-slate-200 p-5 shadow-2xs hover:border-teal-300 transition-all space-y-4"
          >
            <div className="flex items-start justify-between gap-3">
              <div>
                <span className="px-2 py-0.5 rounded text-2xs font-bold bg-teal-50 text-teal-700 border border-teal-200 uppercase">
                  {item.virus}
                </span>
                <h3 className="font-bold text-slate-900 text-sm mt-1.5">
                  {item.title}
                </h3>
              </div>
              <button
                onClick={() => onSendToValidator(item)}
                className="inline-flex items-center gap-1.5 px-3 py-1.5 bg-teal-600 hover:bg-teal-700 text-white text-xs font-semibold rounded-lg shadow-2xs transition-colors shrink-0"
              >
                <Send className="w-3.5 h-3.5" />
                <span>Validatorで検証</span>
              </button>
            </div>

            <p className="text-xs text-slate-600 leading-relaxed">
              {item.description}
            </p>

            {/* Primer Sequences Info */}
            <div className="p-3 bg-slate-50 rounded-lg border border-slate-100 font-mono text-xs text-slate-700 space-y-1.5">
              <div className="flex items-center justify-between">
                <span className="text-slate-400 font-semibold">FWD:</span>
                <span className="font-bold text-slate-900 select-all">
                  {item.forward_primer}
                </span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-slate-400 font-semibold">REV:</span>
                <span className="font-bold text-slate-900 select-all">
                  {item.reverse_primer}
                </span>
              </div>
              {item.probe && (
                <div className="flex items-center justify-between">
                  <span className="text-slate-400 font-semibold">PROBE:</span>
                  <span className="font-bold text-slate-900 select-all">
                    {item.probe}
                  </span>
                </div>
              )}
            </div>

            <div className="flex items-center justify-between text-2xs text-slate-400 pt-2 border-t border-slate-100">
              <span>Target: {item.target_gene}</span>
              <span className="flex items-center gap-1 text-emerald-600 font-medium">
                <CheckCircle2 className="w-3 h-3" />
                In-silico 評価済み
              </span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
