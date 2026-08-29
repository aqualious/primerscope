import React from "react";
import {
  CheckCircle2,
  AlertTriangle,
  XCircle,
  HelpCircle,
  FileSpreadsheet,
  FileCode,
  RotateCcw,
  SlidersHorizontal,
} from "lucide-react";
import type { ValidateResponse, CompatibilityClassification } from "../../types/bio";
import { getExportCsvUrl, getExportFastaUrl } from "../../services/api";

interface ResultSummaryCardProps {
  result: ValidateResponse;
  onReset: () => void;
}

export const ResultSummaryCard: React.FC<ResultSummaryCardProps> = ({
  result,
  onReset,
}) => {
  const { summary, metadata, job_id, sequence_results } = result;

  const getStatusBadge = (classification: CompatibilityClassification) => {
    switch (classification) {
      case "high_compatibility":
        return {
          bg: "bg-emerald-50 border-emerald-200 text-emerald-800",
          icon: <CheckCircle2 className="w-5 h-5 text-emerald-600" />,
          title: "適合性が高い",
        };
      case "compatible_with_caution":
        return {
          bg: "bg-amber-50 border-amber-200 text-amber-800",
          icon: <AlertTriangle className="w-5 h-5 text-amber-600" />,
          title: "注意付きで適合",
        };
      case "low_compatibility":
        return {
          bg: "bg-orange-50 border-orange-200 text-orange-800",
          icon: <AlertTriangle className="w-5 h-5 text-orange-600" />,
          title: "適合性が低い可能性",
        };
      case "no_candidate":
        return {
          bg: "bg-slate-100 border-slate-300 text-slate-800",
          icon: <XCircle className="w-5 h-5 text-slate-500" />,
          title: "増幅候補なし",
        };
      case "inconclusive":
      default:
        return {
          bg: "bg-slate-50 border-slate-200 text-slate-700",
          icon: <HelpCircle className="w-5 h-5 text-slate-500" />,
          title: "判定不能",
        };
    }
  };

  const badge = getStatusBadge(summary.overall_classification);

  const handleDownloadCsvDirect = () => {
    if (job_id) {
      window.open(getExportCsvUrl(job_id), "_blank");
      return;
    }
    const headers = [
      "Sequence ID",
      "Description",
      "Length (bp)",
      "Classification",
      "Amplicon Length (bp)",
      "Amplicon Start",
      "Amplicon End",
      "Forward Mismatches",
      "Reverse Mismatches",
      "Reasons",
    ];
    const rows = sequence_results.map((seq) => [
      `"${seq.seq_id}"`,
      `"${seq.description}"`,
      seq.length,
      `"${seq.classification_display}"`,
      seq.primary_amplicon?.length || "N/A",
      seq.primary_amplicon?.start_pos || "N/A",
      seq.primary_amplicon?.end_pos || "N/A",
      seq.primary_amplicon?.forward_binding.mismatch_count ?? "N/A",
      seq.primary_amplicon?.reverse_binding.mismatch_count ?? "N/A",
      `"${seq.reasons.join(" | ")}"`,
    ]);

    const csvContent =
      "\uFEFF" + [headers.join(","), ...rows.map((r) => r.join(","))].join("\n");
    const blob = new Blob([csvContent], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = `primerscope_results_${Date.now()}.csv`;
    link.click();
    URL.revokeObjectURL(url);
  };

  const handleDownloadFastaDirect = () => {
    if (job_id) {
      window.open(getExportFastaUrl(job_id), "_blank");
      return;
    }
    const fastaLines: string[] = [];
    sequence_results.forEach((seq) => {
      if (seq.primary_amplicon?.amplicon_sequence) {
        fastaLines.push(
          `>${seq.seq_id}_amplicon_${seq.primary_amplicon.length}bp pos:${seq.primary_amplicon.start_pos}..${seq.primary_amplicon.end_pos}`
        );
        const s = seq.primary_amplicon.amplicon_sequence;
        for (let i = 0; i < s.length; i += 60) {
          fastaLines.push(s.slice(i, i + 60));
        }
      }
    });

    const blob = new Blob([fastaLines.join("\n")], {
      type: "text/plain;charset=utf-8;",
    });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = `primerscope_amplicons_${Date.now()}.fasta`;
    link.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-6 space-y-6">
      {/* Top Banner: Status + Actions */}
      <div className="flex flex-col md:flex-row items-start md:items-center justify-between gap-4 pb-5 border-b border-slate-100">
        <div>
          <div className="flex items-center gap-3 mb-1">
            <span
              className={`inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-sm font-semibold border ${badge.bg}`}
            >
              {badge.icon}
              総合判定：{badge.title}
            </span>
            <span className="text-xs text-slate-400">
              Engine v{metadata.algorithm_version}
            </span>
          </div>
          <p className="text-xs text-slate-500 mt-1 max-w-2xl">
            {summary.disclaimer}
          </p>
        </div>

        {/* Action Buttons */}
        <div className="flex items-center gap-2 flex-wrap">
          <button
            onClick={handleDownloadCsvDirect}
            className="inline-flex items-center gap-1.5 px-3 py-2 text-xs font-medium text-slate-700 bg-white border border-slate-300 rounded-lg hover:bg-slate-50 transition-colors shadow-sm"
          >
            <FileSpreadsheet className="w-4 h-4 text-emerald-600" />
            CSV出力
          </button>
          <button
            onClick={handleDownloadFastaDirect}
            className="inline-flex items-center gap-1.5 px-3 py-2 text-xs font-medium text-slate-700 bg-white border border-slate-300 rounded-lg hover:bg-slate-50 transition-colors shadow-sm"
          >
            <FileCode className="w-4 h-4 text-blue-600" />
            アンプリコンFASTA
          </button>
          <button
            onClick={onReset}
            className="inline-flex items-center gap-1.5 px-3 py-2 text-xs font-medium text-slate-600 bg-slate-100 rounded-lg hover:bg-slate-200 transition-colors"
          >
            <RotateCcw className="w-3.5 h-3.5" />
            条件を変更して再解析
          </button>
        </div>
      </div>

      {/* Metric Cards Grid */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
        <div className="p-4 bg-slate-50 rounded-lg border border-slate-100">
          <span className="text-xs font-medium text-slate-500 block mb-1">
            解析対象配列
          </span>
          <div className="flex items-baseline gap-1">
            <span className="text-2xl font-bold text-slate-800">
              {summary.total_sequences}
            </span>
            <span className="text-xs text-slate-500">配列</span>
          </div>
        </div>

        <div className="p-4 bg-slate-50 rounded-lg border border-slate-100">
          <span className="text-xs font-medium text-slate-500 block mb-1">
            増幅候補検出
          </span>
          <div className="flex items-baseline gap-1">
            <span className="text-2xl font-bold text-teal-700">
              {summary.candidates_count}
            </span>
            <span className="text-xs text-slate-500">
              / {summary.total_sequences} (
              {summary.total_sequences > 0
                ? Math.round(
                    (summary.candidates_count / summary.total_sequences) * 100
                  )
                : 0}
              %)
            </span>
          </div>
        </div>

        <div className="p-4 bg-slate-50 rounded-lg border border-slate-100">
          <span className="text-xs font-medium text-slate-500 block mb-1">
            完全一致 / 3'末端ミスマッチ
          </span>
          <div className="flex items-baseline gap-1.5">
            <span className="text-xl font-bold text-emerald-700">
              {summary.perfect_match_count}
            </span>
            <span className="text-xs text-slate-400">/</span>
            <span
              className={`text-xl font-bold ${
                summary.three_prime_mismatch_count > 0
                  ? "text-amber-600"
                  : "text-slate-600"
              }`}
            >
              {summary.three_prime_mismatch_count}
            </span>
          </div>
        </div>

        <div className="p-4 bg-slate-50 rounded-lg border border-slate-100">
          <span className="text-xs font-medium text-slate-500 block mb-1">
            予測アンプリコン長
          </span>
          <div className="flex items-baseline gap-1">
            {summary.candidates_count > 0 ? (
              <>
                <span className="text-2xl font-bold text-slate-800">
                  {summary.amplicon_length_range[0] ===
                  summary.amplicon_length_range[1]
                    ? summary.amplicon_length_range[0]
                    : `${summary.amplicon_length_range[0]} - ${summary.amplicon_length_range[1]}`}
                </span>
                <span className="text-xs text-slate-500">bp</span>
              </>
            ) : (
              <span className="text-lg font-bold text-slate-400">N/A</span>
            )}
          </div>
        </div>
      </div>

      {/* Key Findings / Reasons List */}
      <div className="p-4 rounded-lg bg-slate-50/70 border border-slate-200">
        <h4 className="text-xs font-semibold text-slate-700 uppercase tracking-wider mb-2 flex items-center gap-1.5">
          <SlidersHorizontal className="w-3.5 h-3.5 text-teal-600" />
          主な確認事項・解析根拠
        </h4>
        <ul className="space-y-1.5 text-sm text-slate-700">
          {summary.key_points.map((pt, idx) => (
            <li key={idx} className="flex items-start gap-2">
              <span className="text-teal-600 font-bold">•</span>
              <span>{pt}</span>
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
};
