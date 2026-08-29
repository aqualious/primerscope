import { useState, useEffect } from "react";
import { Header } from "./components/layout/Header";
import { PrimerInputForm } from "./components/validator/PrimerInputForm";
import { ResultSummaryCard } from "./components/validator/ResultSummaryCard";
import { PrimerPropertiesCard } from "./components/validator/PrimerPropertiesCard";
import { SequenceResultTable } from "./components/validator/SequenceResultTable";
import { ProjectHistoryView } from "./components/project/ProjectHistoryView";
import { PrimerLibraryView } from "./components/library/PrimerLibraryView";
import { UserGuideModal } from "./components/ui/UserGuideModal";
import type {
  ValidateResponse,
  ValidateRequestPayload,
  DemoDataset,
  ProjectSummary,
} from "./types/bio";
import {
  quickValidate,
  saveAndValidate,
  getDemoDatasets,
  getProjects,
} from "./services/api";
import {
  Dna,
  BookOpen,
  SlidersHorizontal,
  Table,
  Sparkles,
  FileCode,
  Info,
} from "lucide-react";

export function App() {
  const [currentTab, setCurrentTab] = useState<
    "validator" | "library" | "projects"
  >("validator");
  const [resultTab, setResultTab] = useState<
    "overview" | "sequences" | "alignment" | "amplicons" | "params"
  >("overview");

  const [isLoading, setIsLoading] = useState<boolean>(false);
  const [analysisResult, setAnalysisResult] =
    useState<ValidateResponse | null>(null);
  const [demoDatasets, setDemoDatasets] = useState<DemoDataset[]>([]);
  const [projects, setProjects] = useState<ProjectSummary[]>([]);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [isGuideOpen, setIsGuideOpen] = useState<boolean>(false);

  // Initial Data Fetch
  useEffect(() => {
    getDemoDatasets()
      .then((data) => setDemoDatasets(data))
      .catch((err) => console.error("Failed to load demo datasets", err));

    getProjects()
      .then((data) => setProjects(data))
      .catch((err) => console.error("Failed to load projects", err));
  }, []);

  const handleValidate = async (
    payload: ValidateRequestPayload,
    projectId?: string
  ) => {
    setIsLoading(true);
    setErrorMessage(null);
    try {
      let res: ValidateResponse;
      if (projectId) {
        res = await saveAndValidate(payload, projectId);
      } else {
        res = await quickValidate(payload);
      }

      if (res.success === false) {
        setErrorMessage(
          res.error_type === "INVALID_PRIMER_SEQUENCE"
            ? "プライマー配列に無効な文字が含まれています。"
            : "FASTA配列の解析中にエラーが発生しました。"
        );
      } else {
        setAnalysisResult(res);
        setResultTab("overview");
      }
    } catch (err: any) {
      setErrorMessage(
        err.message || "解析処理中に予期せぬエラーが発生しました。"
      );
    } finally {
      setIsLoading(false);
    }
  };

  const handleReset = () => {
    setAnalysisResult(null);
    setErrorMessage(null);
  };

  const handleSendFromLibrary = (_demo: DemoDataset) => {
    setCurrentTab("validator");
    setAnalysisResult(null);
  };

  return (
    <div className="min-h-screen bg-slate-50 text-slate-800 flex flex-col font-sans antialiased">
      {/* Top Header */}
      <Header
        currentTab={currentTab}
        setCurrentTab={setCurrentTab}
        onOpenGuide={() => setIsGuideOpen(true)}
      />

      {/* Main Content Area */}
      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8">
        {/* Tab 1: My Primer Validator */}
        {currentTab === "validator" && (
          <div className="space-y-6">
            {!analysisResult ? (
              <>
                {/* Hero Banner */}
                <div className="bg-gradient-to-r from-teal-800 to-slate-900 rounded-2xl p-6 sm:p-8 text-white shadow-sm flex flex-col md:flex-row items-start md:items-center justify-between gap-6">
                  <div className="space-y-2 max-w-2xl">
                    <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-teal-500/20 text-teal-200 text-xs font-semibold border border-teal-400/30">
                      <Sparkles className="w-3.5 h-3.5" />
                      In-Silico PCR & 適合性総合評価
                    </div>
                    <h1 className="text-2xl sm:text-3xl font-extrabold tracking-tight">
                      自作プライマーを検証する
                    </h1>
                    <p className="text-slate-300 text-xs sm:text-sm leading-relaxed">
                      Forward/ReverseプライマーとFASTA配列から、結合位置、3'末端ミスマッチ、予測アンプリコンサイズを即時に解析・可視化します。
                    </p>
                  </div>

                  <div className="flex items-center gap-3">
                    <button
                      onClick={() => setCurrentTab("library")}
                      className="px-4 py-2.5 bg-white/10 hover:bg-white/20 text-white rounded-xl text-xs font-semibold border border-white/20 transition-colors flex items-center gap-2"
                    >
                      <BookOpen className="w-4 h-4 text-teal-300" />
                      <span>公開プライマーを探す</span>
                    </button>
                  </div>
                </div>

                {/* Error Banner if any */}
                {errorMessage && (
                  <div className="p-4 bg-rose-50 border border-rose-200 rounded-xl text-rose-700 text-xs font-medium">
                    {errorMessage}
                  </div>
                )}

                {/* Input Form */}
                <PrimerInputForm
                  onValidate={handleValidate}
                  isLoading={isLoading}
                  demoDatasets={demoDatasets}
                  projects={projects}
                />
              </>
            ) : (
              /* Analysis Result View */
              <div className="space-y-6">
                {/* Top Summary Banner */}
                <ResultSummaryCard
                  result={analysisResult}
                  onReset={handleReset}
                />

                {/* Result Tabs Navigation */}
                <div className="border-b border-slate-200 flex items-center gap-2 overflow-x-auto">
                  <button
                    onClick={() => setResultTab("overview")}
                    className={`flex items-center gap-2 px-4 py-3 border-b-2 text-xs font-bold transition-colors whitespace-nowrap ${
                      resultTab === "overview"
                        ? "border-teal-600 text-teal-700 bg-white"
                        : "border-transparent text-slate-500 hover:text-slate-800"
                    }`}
                  >
                    <SlidersHorizontal className="w-4 h-4" />
                    <span>概要 & プライマー物性</span>
                  </button>

                  <button
                    onClick={() => setResultTab("sequences")}
                    className={`flex items-center gap-2 px-4 py-3 border-b-2 text-xs font-bold transition-colors whitespace-nowrap ${
                      resultTab === "sequences"
                        ? "border-teal-600 text-teal-700 bg-white"
                        : "border-transparent text-slate-500 hover:text-slate-800"
                    }`}
                  >
                    <Table className="w-4 h-4" />
                    <span>配列別結果一覧 ({analysisResult.sequence_results.length})</span>
                  </button>

                  <button
                    onClick={() => setResultTab("amplicons")}
                    className={`flex items-center gap-2 px-4 py-3 border-b-2 text-xs font-bold transition-colors whitespace-nowrap ${
                      resultTab === "amplicons"
                        ? "border-teal-600 text-teal-700 bg-white"
                        : "border-transparent text-slate-500 hover:text-slate-800"
                    }`}
                  >
                    <FileCode className="w-4 h-4" />
                    <span>予測アンプリコン産物</span>
                  </button>

                  <button
                    onClick={() => setResultTab("params")}
                    className={`flex items-center gap-2 px-4 py-3 border-b-2 text-xs font-bold transition-colors whitespace-nowrap ${
                      resultTab === "params"
                        ? "border-teal-600 text-teal-700 bg-white"
                        : "border-transparent text-slate-500 hover:text-slate-800"
                    }`}
                  >
                    <Info className="w-4 h-4" />
                    <span>解析条件 & 再現性メタデータ</span>
                  </button>
                </div>

                {/* Sub Tab Contents */}
                {resultTab === "overview" && (
                  <div className="space-y-6">
                    <PrimerPropertiesCard
                      forward={analysisResult.primers.forward}
                      reverse={analysisResult.primers.reverse}
                      probe={analysisResult.primers.probe}
                    />

                    {/* Breakdown by Classification */}
                    <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm space-y-3">
                      <h3 className="text-sm font-bold text-slate-800">
                        判定区分別の配列内訳
                      </h3>
                      <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs">
                        <div className="p-3 bg-emerald-50 border border-emerald-200 rounded-lg">
                          <span className="text-emerald-700 font-semibold block">
                            適合性が高い
                          </span>
                          <span className="text-xl font-bold text-emerald-900 mt-1 block">
                            {
                              analysisResult.summary.classification_counts
                                .high_compatibility
                            }{" "}
                            配列
                          </span>
                        </div>

                        <div className="p-3 bg-amber-50 border border-amber-200 rounded-lg">
                          <span className="text-amber-700 font-semibold block">
                            注意付きで適合
                          </span>
                          <span className="text-xl font-bold text-amber-900 mt-1 block">
                            {
                              analysisResult.summary.classification_counts
                                .compatible_with_caution
                            }{" "}
                            配列
                          </span>
                        </div>

                        <div className="p-3 bg-orange-50 border border-orange-200 rounded-lg">
                          <span className="text-orange-700 font-semibold block">
                            適合性が低い可能性
                          </span>
                          <span className="text-xl font-bold text-orange-900 mt-1 block">
                            {
                              analysisResult.summary.classification_counts
                                .low_compatibility
                            }{" "}
                            配列
                          </span>
                        </div>

                        <div className="p-3 bg-slate-100 border border-slate-200 rounded-lg">
                          <span className="text-slate-600 font-semibold block">
                            増幅候補なし
                          </span>
                          <span className="text-xl font-bold text-slate-800 mt-1 block">
                            {
                              analysisResult.summary.classification_counts
                                .no_candidate
                            }{" "}
                            配列
                          </span>
                        </div>
                      </div>
                    </div>

                    {/* Brief Table Preview */}
                    <SequenceResultTable
                      sequenceResults={analysisResult.sequence_results}
                    />
                  </div>
                )}

                {resultTab === "sequences" && (
                  <SequenceResultTable
                    sequenceResults={analysisResult.sequence_results}
                  />
                )}

                {resultTab === "amplicons" && (
                  <div className="space-y-4">
                    <h3 className="text-sm font-bold text-slate-800">
                      検出された予測アンプリコン一覧
                    </h3>
                    <div className="space-y-4">
                      {analysisResult.sequence_results
                        .filter((s) => s.primary_amplicon)
                        .map((item) => (
                          <div
                            key={item.seq_id}
                            className="bg-white rounded-xl border border-slate-200 p-5 shadow-2xs space-y-2.5"
                          >
                            <div className="flex items-center justify-between">
                              <span className="font-bold text-slate-900 text-xs flex items-center gap-2">
                                <Dna className="w-4 h-4 text-teal-600" />
                                {item.seq_id}
                              </span>
                              <span className="px-2.5 py-0.5 bg-teal-50 text-teal-800 text-xs font-mono font-bold rounded">
                                {item.primary_amplicon?.length} bp (pos:{" "}
                                {item.primary_amplicon?.start_pos}..
                                {item.primary_amplicon?.end_pos})
                              </span>
                            </div>
                            <div className="font-mono text-xs bg-slate-50 p-3 rounded-lg border border-slate-200 text-slate-800 break-all select-all">
                              {item.primary_amplicon?.amplicon_sequence}
                            </div>
                          </div>
                        ))}
                    </div>
                  </div>
                )}

                {resultTab === "params" && (
                  <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm space-y-4">
                    <h3 className="text-sm font-bold text-slate-800">
                      解析条件・再現性メタデータ
                    </h3>
                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-xs">
                      <div className="p-3 bg-slate-50 rounded border border-slate-100 space-y-1">
                        <span className="text-slate-400 font-semibold block">
                          Algorithm Version
                        </span>
                        <span className="font-mono text-slate-800 font-bold">
                          v{analysisResult.metadata.algorithm_version}
                        </span>
                      </div>
                      <div className="p-3 bg-slate-50 rounded border border-slate-100 space-y-1">
                        <span className="text-slate-400 font-semibold block">
                          Analyzed At
                        </span>
                        <span className="font-mono text-slate-800">
                          {new Date(
                            analysisResult.metadata.analyzed_at
                          ).toLocaleString()}
                        </span>
                      </div>
                      <div className="p-3 bg-slate-50 rounded border border-slate-100 space-y-1">
                        <span className="text-slate-400 font-semibold block">
                          アンプリコン長 範囲
                        </span>
                        <span className="font-mono text-slate-800">
                          {analysisResult.metadata.parameters.min_amplicon_size} ～{" "}
                          {analysisResult.metadata.parameters.max_amplicon_size} bp
                        </span>
                      </div>
                      <div className="p-3 bg-slate-50 rounded border border-slate-100 space-y-1">
                        <span className="text-slate-400 font-semibold block">
                          許容ミスマッチ (全体 / 3'末端5bp)
                        </span>
                        <span className="font-mono text-slate-800">
                          全体:{" "}
                          {analysisResult.metadata.parameters.max_mismatches} / 3'末端:{" "}
                          {
                            analysisResult.metadata.parameters
                              .max_3prime_mismatches
                          }
                        </span>
                      </div>
                    </div>
                  </div>
                )}
              </div>
            )}
          </div>
        )}

        {/* Tab 2: Primer Library */}
        {currentTab === "library" && (
          <PrimerLibraryView
            demoDatasets={demoDatasets}
            onSendToValidator={handleSendFromLibrary}
          />
        )}

        {/* Tab 3: Projects & History */}
        {currentTab === "projects" && (
          <ProjectHistoryView
            onLoadAnalysis={(jobRes) => {
              setAnalysisResult(jobRes);
              setCurrentTab("validator");
            }}
          />
        )}
      </main>

      {/* Footer */}
      <footer className="border-t border-slate-200 bg-white py-6 mt-12 text-center text-xs text-slate-400">
        <div className="max-w-7xl mx-auto px-4 flex flex-col sm:flex-row items-center justify-between gap-2">
          <span>
            PrimerScope - ウイルスプライマー統合評価Webプラットフォーム (MVP)
          </span>
          <span>In-silico PCR & Primer Validation Engine</span>
        </div>
      </footer>

      {/* User Guide Modal */}
      <UserGuideModal
        isOpen={isGuideOpen}
        onClose={() => setIsGuideOpen(false)}
      />
    </div>
  );
}

export default App;
