import React, { useState } from "react";
import type {
  ValidateRequestPayload,
  DemoDataset,
  ProjectSummary,
} from "../../types/bio";
import {
  Sparkles,
  ChevronDown,
  ChevronUp,
  Upload,
  Play,
  BookmarkPlus,
  Settings2,
} from "lucide-react";

interface PrimerInputFormProps {
  onValidate: (payload: ValidateRequestPayload, projectId?: string) => void;
  isLoading: boolean;
  demoDatasets: DemoDataset[];
  projects: ProjectSummary[];
}

export const PrimerInputForm: React.FC<PrimerInputFormProps> = ({
  onValidate,
  isLoading,
  demoDatasets,
  projects,
}) => {
  const [forwardPrimer, setForwardPrimer] = useState<string>("");
  const [reversePrimer, setReversePrimer] = useState<string>("");
  const [probe, setProbe] = useState<string>("");
  const [targetInput, setTargetInput] = useState<string>("");
  const [analysisName, setAnalysisName] = useState<string>("My Primer Validation");
  const [selectedProjectId, setSelectedProjectId] = useState<string>("");

  // Advanced Settings State
  const [showAdvanced, setShowAdvanced] = useState<boolean>(false);
  const [minAmpliconSize, setMinAmpliconSize] = useState<number>(50);
  const [maxAmpliconSize, setMaxAmpliconSize] = useState<number>(3000);
  const [maxMismatches, setMaxMismatches] = useState<number>(3);
  const [max3PrimeMismatches, setMax3PrimeMismatches] = useState<number>(1);
  const [naConc, setNaConc] = useState<number>(50.0);
  const [primerConc, setPrimerConc] = useState<number>(200.0);

  // Quick Client Validation
  const [inputWarning, setInputWarning] = useState<string | null>(null);

  // Load Demo Dataset
  const handleSelectDemo = (demo: DemoDataset) => {
    setForwardPrimer(demo.forward_primer);
    setReversePrimer(demo.reverse_primer);
    setProbe(demo.probe || "");
    setTargetInput(demo.target_input);
    setAnalysisName(demo.title);
    setInputWarning(null);
  };

  // Handle FASTA File Upload
  const handleFileUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    const reader = new FileReader();
    reader.onload = (event) => {
      const content = event.target?.result as string;
      if (content) {
        setTargetInput(content);
      }
    };
    reader.readAsText(file);
  };

  const handleSubmit = (e: React.FormEvent, shouldSave: boolean = false) => {
    e.preventDefault();
    if (!forwardPrimer.trim() || !reversePrimer.trim() || !targetInput.trim()) {
      setInputWarning("Forward Primer、Reverse Primer、および対象配列を入力してください。");
      return;
    }
    setInputWarning(null);

    const payload: ValidateRequestPayload = {
      forward_primer: forwardPrimer.trim(),
      reverse_primer: reversePrimer.trim(),
      probe: probe.trim() || undefined,
      target_input: targetInput.trim(),
      min_amplicon_size: Number(minAmpliconSize),
      max_amplicon_size: Number(maxAmpliconSize),
      max_mismatches: Number(maxMismatches),
      max_3prime_mismatches: Number(max3PrimeMismatches),
      na_conc_mM: Number(naConc),
      primer_conc_nM: Number(primerConc),
      name: analysisName.trim() || "Primer Validation",
    };

    onValidate(payload, shouldSave && selectedProjectId ? selectedProjectId : undefined);
  };

  return (
    <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-6 space-y-6">
      {/* Demo Preset Bar */}
      {demoDatasets.length > 0 && (
        <div className="bg-teal-50/70 border border-teal-200/80 rounded-lg p-3.5 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3">
          <div className="flex items-center gap-2 text-teal-900 text-xs font-semibold">
            <Sparkles className="w-4 h-4 text-teal-600 flex-shrink-0" />
            <span>デモデータセットですぐに試す:</span>
          </div>
          <div className="flex flex-wrap gap-2">
            {demoDatasets.map((d) => (
              <button
                key={d.id}
                type="button"
                onClick={() => handleSelectDemo(d)}
                className="px-3 py-1.5 bg-white text-teal-800 text-xs font-medium rounded-md border border-teal-200 hover:bg-teal-100/60 transition-colors shadow-2xs"
              >
                {d.title}
              </button>
            ))}
          </div>
        </div>
      )}

      <form onSubmit={(e) => handleSubmit(e, false)} className="space-y-6">
        {/* Section 1: Primers */}
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="text-sm font-bold text-slate-800 flex items-center gap-2">
              <span className="w-5 h-5 rounded-full bg-teal-600 text-white text-xs flex items-center justify-center font-semibold">
                1
              </span>
              プライマー配列の指定 (5' → 3')
            </h3>
            <span className="text-xs text-slate-400">
              ※ Reverse primerはそのまま5'→3'で入力してください
            </span>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {/* Forward Primer */}
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">
                Forward Primer <span className="text-rose-500">*</span>
              </label>
              <input
                type="text"
                value={forwardPrimer}
                onChange={(e) => setForwardPrimer(e.target.value)}
                placeholder="例: GGGTCCCTGAAGGAGTTGTAAA"
                className="w-full px-3 py-2 bg-slate-50 border border-slate-300 rounded-lg font-mono text-sm uppercase text-slate-900 placeholder:text-slate-400 focus:bg-white focus:outline-none focus:ring-2 focus:ring-teal-500/30 focus:border-teal-600 transition-all"
                required
              />
            </div>

            {/* Reverse Primer */}
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">
                Reverse Primer <span className="text-rose-500">*</span>
              </label>
              <input
                type="text"
                value={reversePrimer}
                onChange={(e) => setReversePrimer(e.target.value)}
                placeholder="例: TGCCTTCACCAAGACTATCAAT"
                className="w-full px-3 py-2 bg-slate-50 border border-slate-300 rounded-lg font-mono text-sm uppercase text-slate-900 placeholder:text-slate-400 focus:bg-white focus:outline-none focus:ring-2 focus:ring-teal-500/30 focus:border-teal-600 transition-all"
                required
              />
            </div>
          </div>

          {/* TaqMan Probe (Optional) */}
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">
              Probe 配列（任意 / TaqMan qPCR 等）
            </label>
            <input
              type="text"
              value={probe}
              onChange={(e) => setProbe(e.target.value)}
              placeholder="例: TTGATGAGTGCTGCCTCGTGC（未入力でも解析可能）"
              className="w-full px-3 py-2 bg-slate-50 border border-slate-300 rounded-lg font-mono text-sm uppercase text-slate-900 placeholder:text-slate-400 focus:bg-white focus:outline-none focus:ring-2 focus:ring-teal-500/30 focus:border-teal-600 transition-all"
            />
          </div>
        </div>

        {/* Section 2: Target Sequences */}
        <div className="space-y-4 pt-2 border-t border-slate-100">
          <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-2">
            <h3 className="text-sm font-bold text-slate-800 flex items-center gap-2">
              <span className="w-5 h-5 rounded-full bg-teal-600 text-white text-xs flex items-center justify-center font-semibold">
                2
              </span>
              対象配列の入力 (FASTA / Multi-FASTA / 配列貼り付け)
            </h3>

            {/* File Upload Button */}
            <label className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium text-slate-700 bg-white border border-slate-300 rounded-md hover:bg-slate-50 cursor-pointer transition-colors shadow-2xs">
              <Upload className="w-3.5 h-3.5 text-teal-600" />
              <span>FASTAファイルをアップロード</span>
              <input
                type="file"
                accept=".fasta,.fa,.fna,.txt"
                onChange={handleFileUpload}
                className="hidden"
              />
            </label>
          </div>

          <textarea
            value={targetInput}
            onChange={(e) => setTargetInput(e.target.value)}
            rows={6}
            placeholder={`>Sequence_1 SARS-CoV-2 Spike gene\nATGCGTACCGTAGCTAGCTAGCTA...\n>Sequence_2 Variant\nATGCGTACCGTAGCTAGATAGCTA...`}
            className="w-full p-3 bg-slate-50 border border-slate-300 rounded-lg font-mono text-xs text-slate-900 placeholder:text-slate-400 focus:bg-white focus:outline-none focus:ring-2 focus:ring-teal-500/30 focus:border-teal-600 transition-all resize-y"
            required
          />
        </div>

        {/* Section 3: Advanced Settings (Collapsible) */}
        <div className="pt-2 border-t border-slate-100">
          <button
            type="button"
            onClick={() => setShowAdvanced(!showAdvanced)}
            className="flex items-center gap-2 text-xs font-bold text-slate-700 hover:text-teal-700 transition-colors"
          >
            <Settings2 className="w-4 h-4 text-teal-600" />
            <span>詳細解析設定（許容ミスマッチ、アンプリコン長、塩濃度）</span>
            {showAdvanced ? (
              <ChevronUp className="w-4 h-4" />
            ) : (
              <ChevronDown className="w-4 h-4" />
            )}
          </button>

          {showAdvanced && (
            <div className="mt-4 p-4 bg-slate-50 rounded-lg border border-slate-200 grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-4 text-xs">
              <div>
                <label className="block font-semibold text-slate-700 mb-1">
                  最大許容ミスマッチ数
                </label>
                <input
                  type="number"
                  min={0}
                  max={10}
                  value={maxMismatches}
                  onChange={(e) => setMaxMismatches(Number(e.target.value))}
                  className="w-full px-2.5 py-1.5 bg-white border border-slate-300 rounded text-slate-800"
                />
              </div>

              <div>
                <label className="block font-semibold text-slate-700 mb-1">
                  3'末端(5bp)許容ミスマッチ
                </label>
                <input
                  type="number"
                  min={0}
                  max={5}
                  value={max3PrimeMismatches}
                  onChange={(e) => setMax3PrimeMismatches(Number(e.target.value))}
                  className="w-full px-2.5 py-1.5 bg-white border border-slate-300 rounded text-slate-800"
                />
              </div>

              <div>
                <label className="block font-semibold text-slate-700 mb-1">
                  予測アンプリコン長 (最小〜最大 bp)
                </label>
                <div className="flex items-center gap-1.5">
                  <input
                    type="number"
                    min={20}
                    value={minAmpliconSize}
                    onChange={(e) => setMinAmpliconSize(Number(e.target.value))}
                    className="w-1/2 px-2 py-1.5 bg-white border border-slate-300 rounded text-slate-800 text-center"
                  />
                  <span>〜</span>
                  <input
                    type="number"
                    max={50000}
                    value={maxAmpliconSize}
                    onChange={(e) => setMaxAmpliconSize(Number(e.target.value))}
                    className="w-1/2 px-2 py-1.5 bg-white border border-slate-300 rounded text-slate-800 text-center"
                  />
                </div>
              </div>

              <div>
                <label className="block font-semibold text-slate-700 mb-1">
                  Na+ 濃度 (mM)
                </label>
                <input
                  type="number"
                  min={1}
                  max={1000}
                  value={naConc}
                  onChange={(e) => setNaConc(Number(e.target.value))}
                  className="w-full px-2.5 py-1.5 bg-white border border-slate-300 rounded text-slate-800"
                />
              </div>

              <div>
                <label className="block font-semibold text-slate-700 mb-1">
                  プライマー濃度 (nM)
                </label>
                <input
                  type="number"
                  min={1}
                  max={10000}
                  value={primerConc}
                  onChange={(e) => setPrimerConc(Number(e.target.value))}
                  className="w-full px-2.5 py-1.5 bg-white border border-slate-300 rounded text-slate-800"
                />
              </div>

              <div>
                <label className="block font-semibold text-slate-700 mb-1">
                  解析名（プロジェクト保存用）
                </label>
                <input
                  type="text"
                  value={analysisName}
                  onChange={(e) => setAnalysisName(e.target.value)}
                  className="w-full px-2.5 py-1.5 bg-white border border-slate-300 rounded text-slate-800"
                />
              </div>
            </div>
          )}
        </div>

        {/* Validation Warning Notice */}
        {inputWarning && (
          <div className="p-3 bg-rose-50 border border-rose-200 rounded-lg text-rose-700 text-xs">
            {inputWarning}
          </div>
        )}

        {/* Submit Actions */}
        <div className="pt-3 border-t border-slate-100 flex flex-col sm:flex-row items-center justify-between gap-3">
          {/* Project Select (Optional) */}
          <div className="flex items-center gap-2 w-full sm:w-auto">
            <span className="text-xs text-slate-500 font-medium whitespace-nowrap">
              保存先:
            </span>
            <select
              value={selectedProjectId}
              onChange={(e) => setSelectedProjectId(e.target.value)}
              className="px-2.5 py-1.5 bg-slate-50 border border-slate-300 rounded text-xs text-slate-700"
            >
              <option value="">プロジェクト未指定 (一時解析)</option>
              {projects.map((p) => (
                <option key={p.id} value={p.id}>
                  {p.name}
                </option>
              ))}
            </select>
          </div>

          <div className="flex items-center gap-3 w-full sm:w-auto">
            <button
              type="submit"
              disabled={isLoading}
              className="w-full sm:w-auto px-6 py-2.5 bg-teal-600 hover:bg-teal-700 active:bg-teal-800 text-white font-semibold text-sm rounded-lg shadow-sm transition-all flex items-center justify-center gap-2 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {isLoading ? (
                <>
                  <div className="w-4 h-4 border-2 border-white/40 border-t-white rounded-full animate-spin" />
                  <span>In-silico PCR 解析中...</span>
                </>
              ) : (
                <>
                  <Play className="w-4 h-4 fill-white" />
                  <span>解析を開始</span>
                </>
              )}
            </button>

            <button
              type="button"
              disabled={isLoading}
              onClick={(e) => handleSubmit(e, true)}
              className="w-full sm:w-auto px-4 py-2.5 bg-slate-100 hover:bg-slate-200 text-slate-700 font-semibold text-sm rounded-lg border border-slate-300 transition-all flex items-center justify-center gap-1.5 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              <BookmarkPlus className="w-4 h-4 text-teal-700" />
              <span>保存して解析</span>
            </button>
          </div>
        </div>
      </form>
    </div>
  );
};
