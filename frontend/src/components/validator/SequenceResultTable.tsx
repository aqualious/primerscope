import React, { useState } from "react";
import type { SequenceResultItem } from "../../types/bio";
import {
  CheckCircle2,
  AlertTriangle,
  XCircle,
  ChevronDown,
  ChevronUp,
  Dna,
} from "lucide-react";

interface SequenceResultTableProps {
  sequenceResults: SequenceResultItem[];
}

export const SequenceResultTable: React.FC<SequenceResultTableProps> = ({
  sequenceResults,
}) => {
  const [expandedId, setExpandedId] = useState<string | null>(null);

  const getStatusBadge = (status: string, display: string) => {
    switch (status) {
      case "high_compatibility":
        return (
          <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-semibold bg-emerald-50 text-emerald-700 border border-emerald-200">
            <CheckCircle2 className="w-3.5 h-3.5" />
            {display}
          </span>
        );
      case "compatible_with_caution":
        return (
          <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-semibold bg-amber-50 text-amber-700 border border-amber-200">
            <AlertTriangle className="w-3.5 h-3.5" />
            {display}
          </span>
        );
      case "low_compatibility":
        return (
          <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-semibold bg-orange-50 text-orange-700 border border-orange-200">
            <AlertTriangle className="w-3.5 h-3.5" />
            {display}
          </span>
        );
      default:
        return (
          <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-semibold bg-slate-100 text-slate-600 border border-slate-200">
            <XCircle className="w-3.5 h-3.5" />
            {display}
          </span>
        );
    }
  };

  const toggleExpand = (seqId: string) => {
    setExpandedId(expandedId === seqId ? null : seqId);
  };

  return (
    <div className="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden">
      <div className="px-6 py-4 border-b border-slate-200 bg-slate-50/50 flex items-center justify-between">
        <div>
          <h3 className="text-sm font-bold text-slate-800">
            配列別 解析結果一覧
          </h3>
          <p className="text-xs text-slate-500 mt-0.5">
            全 {sequenceResults.length} 配列の判定・ミスマッチ数・予測アンプリコン
          </p>
        </div>
      </div>

      <div className="overflow-x-auto">
        <table className="w-full text-left text-sm text-slate-700 border-collapse">
          <thead>
            <tr className="border-b border-slate-200 bg-slate-50/80 text-xs font-semibold text-slate-500 uppercase tracking-wider">
              <th className="py-3 px-4">Sequence ID</th>
              <th className="py-3 px-4">判定</th>
              <th className="py-3 px-4 text-center">Amplicon (bp)</th>
              <th className="py-3 px-4 text-center">FWD Mismatch (3')</th>
              <th className="py-3 px-4 text-center">REV Mismatch (3')</th>
              <th className="py-3 px-4">主な理由</th>
              <th className="py-3 px-4 text-right">詳細</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {sequenceResults.map((item) => {
              const isExpanded = expandedId === item.seq_id;
              const amp = item.primary_amplicon;
              const fwdB = amp?.forward_binding;
              const revB = amp?.reverse_binding;

              return (
                <React.Fragment key={item.seq_id}>
                  <tr
                    className={`hover:bg-slate-50/80 transition-colors cursor-pointer ${
                      isExpanded ? "bg-slate-50/60" : ""
                    }`}
                    onClick={() => toggleExpand(item.seq_id)}
                  >
                    <td className="py-3.5 px-4 font-medium text-slate-900">
                      <div className="flex items-center gap-2">
                        <Dna className="w-4 h-4 text-teal-600 flex-shrink-0" />
                        <div>
                          <span className="font-semibold block">
                            {item.seq_id}
                          </span>
                          {item.description && (
                            <span className="text-xs text-slate-400 font-normal truncate block max-w-xs">
                              {item.description}
                            </span>
                          )}
                        </div>
                      </div>
                    </td>
                    <td className="py-3.5 px-4 whitespace-nowrap">
                      {getStatusBadge(
                        item.classification,
                        item.classification_display
                      )}
                    </td>
                    <td className="py-3.5 px-4 text-center font-mono font-medium">
                      {amp ? (
                        <span className="px-2 py-0.5 bg-slate-100 rounded text-slate-800">
                          {amp.length} bp
                        </span>
                      ) : (
                        <span className="text-slate-400">-</span>
                      )}
                    </td>
                    <td className="py-3.5 px-4 text-center font-mono text-xs">
                      {fwdB ? (
                        <span>
                          {fwdB.mismatch_count}
                          {fwdB.three_prime_mismatches_5bp > 0 && (
                            <span className="text-amber-600 font-semibold ml-1">
                              ({fwdB.three_prime_mismatches_5bp})
                            </span>
                          )}
                        </span>
                      ) : (
                        <span className="text-slate-400">-</span>
                      )}
                    </td>
                    <td className="py-3.5 px-4 text-center font-mono text-xs">
                      {revB ? (
                        <span>
                          {revB.mismatch_count}
                          {revB.three_prime_mismatches_5bp > 0 && (
                            <span className="text-amber-600 font-semibold ml-1">
                              ({revB.three_prime_mismatches_5bp})
                            </span>
                          )}
                        </span>
                      ) : (
                        <span className="text-slate-400">-</span>
                      )}
                    </td>
                    <td className="py-3.5 px-4 text-xs text-slate-600 max-w-md">
                      <ul className="list-disc list-inside space-y-0.5">
                        {item.reasons.slice(0, 2).map((r, i) => (
                          <li key={i} className="truncate">
                            {r}
                          </li>
                        ))}
                      </ul>
                    </td>
                    <td className="py-3.5 px-4 text-right">
                      <button
                        onClick={(e) => {
                          e.stopPropagation();
                          toggleExpand(item.seq_id);
                        }}
                        className="p-1 text-slate-400 hover:text-slate-600 rounded"
                      >
                        {isExpanded ? (
                          <ChevronUp className="w-4 h-4" />
                        ) : (
                          <ChevronDown className="w-4 h-4" />
                        )}
                      </button>
                    </td>
                  </tr>

                  {/* Expanded Detailed Alignment & Amplicon View */}
                  {isExpanded && (
                    <tr className="bg-slate-50/90 border-b border-slate-200">
                      <td colSpan={7} className="p-5">
                        <div className="space-y-4">
                          <h4 className="text-xs font-bold text-slate-700 uppercase tracking-wider">
                            プライマー結合アライメント & 詳細座標 ({item.seq_id})
                          </h4>

                          {amp ? (
                            <div className="space-y-3">
                              {/* Forward Alignment */}
                              <div className="bg-white p-3.5 rounded-lg border border-slate-200 font-mono text-xs space-y-1">
                                <div className="text-xs font-bold text-teal-800 mb-1 flex items-center justify-between">
                                  <span>
                                    [+] Forward Primer 結合部位 (pos:{" "}
                                    {fwdB?.start_pos}..{fwdB?.end_pos})
                                  </span>
                                  <span className="text-slate-500 font-normal">
                                    Mismatch: {fwdB?.mismatch_count} (3'末端5bp:{" "}
                                    {fwdB?.three_prime_mismatches_5bp})
                                  </span>
                                </div>
                                {fwdB?.alignment_lines.map((line, lIdx) => (
                                  <div
                                    key={lIdx}
                                    className="whitespace-pre overflow-x-auto text-slate-800"
                                  >
                                    {line}
                                  </div>
                                ))}
                              </div>

                              {/* Reverse Alignment */}
                              <div className="bg-white p-3.5 rounded-lg border border-slate-200 font-mono text-xs space-y-1">
                                <div className="text-xs font-bold text-indigo-800 mb-1 flex items-center justify-between">
                                  <span>
                                    [-] Reverse Primer 結合部位 (pos:{" "}
                                    {revB?.start_pos}..{revB?.end_pos})
                                  </span>
                                  <span className="text-slate-500 font-normal">
                                    Mismatch: {revB?.mismatch_count} (3'末端5bp:{" "}
                                    {revB?.three_prime_mismatches_5bp})
                                  </span>
                                </div>
                                {revB?.alignment_lines.map((line, lIdx) => (
                                  <div
                                    key={lIdx}
                                    className="whitespace-pre overflow-x-auto text-slate-800"
                                  >
                                    {line}
                                  </div>
                                ))}
                              </div>

                              {/* Probe Alignment if present */}
                              {amp.probe_binding && (
                                <div className="bg-white p-3.5 rounded-lg border border-slate-200 font-mono text-xs space-y-1">
                                  <div className="text-xs font-bold text-amber-800 mb-1 flex items-center justify-between">
                                    <span>
                                      [+] TaqMan Probe 結合部位 (pos:{" "}
                                      {amp.probe_binding.start_pos}..
                                      {amp.probe_binding.end_pos})
                                    </span>
                                    <span className="text-slate-500 font-normal">
                                      Mismatch:{" "}
                                      {amp.probe_binding.mismatch_count}
                                    </span>
                                  </div>
                                  {amp.probe_binding.alignment_lines.map(
                                    (line, lIdx) => (
                                      <div
                                        key={lIdx}
                                        className="whitespace-pre overflow-x-auto text-slate-800"
                                      >
                                        {line}
                                      </div>
                                    )
                                  )}
                                </div>
                              )}

                              {/* Amplicon Sequence Preview */}
                              <div className="bg-white p-3.5 rounded-lg border border-slate-200 space-y-1.5">
                                <span className="text-xs font-bold text-slate-700 block">
                                  予測アンプリコン配列 ({amp.length} bp):
                                </span>
                                <div className="font-mono text-xs bg-slate-50 p-2.5 rounded border border-slate-100 break-all select-all text-slate-800 max-h-28 overflow-y-auto">
                                  {amp.amplicon_sequence}
                                </div>
                              </div>
                            </div>
                          ) : (
                            <div className="p-4 bg-slate-100 rounded text-slate-600 text-xs">
                              この配列に対して有効なプライマー結合対（アンプリコン）は検出されませんでした。
                            </div>
                          )}
                        </div>
                      </td>
                    </tr>
                  )}
                </React.Fragment>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
};
