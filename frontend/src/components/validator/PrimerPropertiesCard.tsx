import React from "react";
import type { PrimerInfo } from "../../types/bio";
import { CheckCircle, AlertCircle, AlertTriangle } from "lucide-react";

interface PrimerPropertiesCardProps {
  forward: PrimerInfo;
  reverse: PrimerInfo;
  probe?: PrimerInfo | null;
}

export const PrimerPropertiesCard: React.FC<PrimerPropertiesCardProps> = ({
  forward,
  reverse,
  probe,
}) => {
  const renderOligoCard = (
    title: string,
    badgeText: string,
    info: PrimerInfo,
    colorClass: string
  ) => {
    const { properties } = info;
    const isOptimal = properties.evaluation_status === "optimal";

    return (
      <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm space-y-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <span className={`px-2.5 py-0.5 rounded text-xs font-bold ${colorClass}`}>
              {badgeText}
            </span>
            <h4 className="font-semibold text-slate-800 text-sm">{title}</h4>
          </div>
          <span
            className={`text-xs px-2 py-0.5 rounded-full flex items-center gap-1 font-medium ${
              isOptimal
                ? "bg-emerald-50 text-emerald-700 border border-emerald-200"
                : "bg-amber-50 text-amber-700 border border-amber-200"
            }`}
          >
            {isOptimal ? (
              <CheckCircle className="w-3.5 h-3.5" />
            ) : (
              <AlertTriangle className="w-3.5 h-3.5" />
            )}
            {isOptimal ? "特性良好" : "注意項目あり"}
          </span>
        </div>

        {/* Sequence Display */}
        <div className="bg-slate-50 p-2.5 rounded-md border border-slate-100 font-mono text-xs text-slate-800 break-all select-all">
          <span className="text-slate-400 select-none">5'- </span>
          {info.normalized_sequence}
          <span className="text-slate-400 select-none"> -3'</span>
        </div>

        {/* Properties Grid */}
        <div className="grid grid-cols-3 gap-2 text-center text-xs">
          <div className="p-2 bg-slate-50 rounded border border-slate-100">
            <span className="text-slate-400 block mb-0.5">Length</span>
            <span className="font-bold text-slate-800">{properties.length} bp</span>
          </div>
          <div className="p-2 bg-slate-50 rounded border border-slate-100">
            <span className="text-slate-400 block mb-0.5">GC Content</span>
            <span className="font-bold text-slate-800">{properties.gc_content}%</span>
          </div>
          <div className="p-2 bg-slate-50 rounded border border-slate-100">
            <span className="text-slate-400 block mb-0.5">Tm (Salt Adj.)</span>
            <span className="font-bold text-teal-700">{properties.salt_adjusted_tm}℃</span>
          </div>
        </div>

        {/* GC Clamp & Warnings */}
        <div className="space-y-1.5 text-xs text-slate-600">
          <div className="flex items-start gap-1.5">
            <span className="text-slate-400 font-medium">3' Clamp:</span>
            <span>{properties.gc_clamp.message}</span>
          </div>
          {properties.evaluation_reasons.map((r, i) => (
            <div key={i} className="flex items-start gap-1.5 text-amber-700">
              <AlertCircle className="w-3.5 h-3.5 flex-shrink-0 mt-0.5" />
              <span>{r}</span>
            </div>
          ))}
        </div>
      </div>
    );
  };

  return (
    <div className="space-y-3">
      <h3 className="text-sm font-bold text-slate-800 tracking-tight">
        プライマー・プローブ基本物性
      </h3>
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {renderOligoCard(
          "Forward Primer",
          "FWD",
          forward,
          "bg-teal-100 text-teal-800"
        )}
        {renderOligoCard(
          "Reverse Primer",
          "REV",
          reverse,
          "bg-indigo-100 text-indigo-800"
        )}
        {probe &&
          renderOligoCard(
            "TaqMan Probe",
            "PROBE",
            probe,
            "bg-amber-100 text-amber-800"
          )}
      </div>
    </div>
  );
};
