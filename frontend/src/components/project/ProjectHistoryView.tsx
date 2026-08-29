import React, { useState, useEffect } from "react";
import type {
  ProjectSummary,
  AnalysisJobSummary,
  ValidateResponse,
} from "../../types/bio";
import {
  getProjects,
  getRecentAnalyses,
  getAnalysisById,
  createProject,
} from "../../services/api";
import {
  FolderGit2,
  Clock,
  Plus,
  ArrowRight,
  RotateCw,
  FolderOpen,
} from "lucide-react";

interface ProjectHistoryViewProps {
  onLoadAnalysis: (res: ValidateResponse) => void;
  onRefreshList?: () => void;
}

export const ProjectHistoryView: React.FC<ProjectHistoryViewProps> = ({
  onLoadAnalysis,
}) => {
  const [projects, setProjects] = useState<ProjectSummary[]>([]);
  const [recentAnalyses, setRecentAnalyses] = useState<AnalysisJobSummary[]>([]);
  const [newProjectName, setNewProjectName] = useState<string>("");
  const [isCreating, setIsCreating] = useState<boolean>(false);

  const loadData = async () => {
    try {
      const [projList, recentList] = await Promise.all([
        getProjects(),
        getRecentAnalyses(),
      ]);
      setProjects(projList);
      setRecentAnalyses(recentList);
    } catch (err) {
      console.error(err);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const handleCreateProject = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newProjectName.trim()) return;
    try {
      await createProject(newProjectName.trim());
      setNewProjectName("");
      setIsCreating(false);
      loadData();
    } catch (err) {
      alert("プロジェクトの作成に失敗しました。");
    }
  };

  const handleSelectJob = async (jobId: string) => {
    try {
      const res = await getAnalysisById(jobId);
      onLoadAnalysis(res);
    } catch (err) {
      alert("解析データの読み込みに失敗しました。");
    }
  };

  return (
    <div className="space-y-6">
      {/* Header Bar */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-slate-200">
        <div>
          <h2 className="text-lg font-bold text-slate-900 flex items-center gap-2">
            <FolderGit2 className="w-5 h-5 text-teal-600" />
            プロジェクト & 解析履歴管理
          </h2>
          <p className="text-xs text-slate-500 mt-0.5">
            過去に実行・保存されたIn-silico PCR解析の再現、確認、データ管理
          </p>
        </div>

        <div className="flex items-center gap-2">
          <button
            onClick={loadData}
            className="p-2 text-slate-500 hover:text-slate-700 bg-white border border-slate-300 rounded-lg shadow-2xs"
            title="更新"
          >
            <RotateCw className="w-4 h-4" />
          </button>
          <button
            onClick={() => setIsCreating(!isCreating)}
            className="inline-flex items-center gap-1.5 px-3.5 py-2 bg-teal-600 hover:bg-teal-700 text-white text-xs font-semibold rounded-lg shadow-2xs transition-colors"
          >
            <Plus className="w-4 h-4" />
            新規プロジェクト作成
          </button>
        </div>
      </div>

      {/* New Project Form */}
      {isCreating && (
        <form
          onSubmit={handleCreateProject}
          className="p-4 bg-teal-50/50 border border-teal-200 rounded-xl space-y-3"
        >
          <h4 className="text-xs font-bold text-teal-900">
            新しいプロジェクトを作成
          </h4>
          <div className="flex items-center gap-2">
            <input
              type="text"
              value={newProjectName}
              onChange={(e) => setNewProjectName(e.target.value)}
              placeholder="例: 2026年 SFTSV サーベイランス評価"
              className="flex-1 px-3 py-2 bg-white border border-slate-300 rounded-lg text-xs text-slate-800"
              required
            />
            <button
              type="submit"
              className="px-4 py-2 bg-teal-700 text-white text-xs font-semibold rounded-lg hover:bg-teal-800"
            >
              作成
            </button>
            <button
              type="button"
              onClick={() => setIsCreating(false)}
              className="px-3 py-2 bg-slate-100 text-slate-600 text-xs rounded-lg hover:bg-slate-200"
            >
              キャンセル
            </button>
          </div>
        </form>
      )}

      {/* Projects List */}
      <div className="space-y-3">
        <h3 className="text-sm font-bold text-slate-800 flex items-center gap-2">
          <FolderOpen className="w-4 h-4 text-slate-500" />
          プロジェクト一覧 ({projects.length})
        </h3>
        {projects.length === 0 ? (
          <div className="p-6 bg-slate-50 border border-slate-200 rounded-xl text-center text-xs text-slate-500">
            登録されているプロジェクトはありません。「新規プロジェクト作成」から作成できます。
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {projects.map((p) => (
              <div
                key={p.id}
                className="p-4 bg-white border border-slate-200 rounded-xl hover:border-teal-300 transition-all shadow-2xs space-y-2"
              >
                <div className="flex items-start justify-between">
                  <h4 className="font-bold text-slate-900 text-sm">{p.name}</h4>
                  <span className="text-xs px-2 py-0.5 bg-slate-100 rounded text-slate-600 font-medium">
                    {p.analysis_count} 解析
                  </span>
                </div>
                {p.description && (
                  <p className="text-xs text-slate-500 truncate">
                    {p.description}
                  </p>
                )}
                <div className="text-2xs text-slate-400 pt-2 border-t border-slate-100 flex items-center justify-between">
                  <span>作成: {new Date(p.created_at).toLocaleDateString()}</span>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Recent Analyses Table */}
      <div className="space-y-3 pt-4">
        <h3 className="text-sm font-bold text-slate-800 flex items-center gap-2">
          <Clock className="w-4 h-4 text-slate-500" />
          最近の解析履歴 ({recentAnalyses.length})
        </h3>

        {recentAnalyses.length === 0 ? (
          <div className="p-6 bg-slate-50 border border-slate-200 rounded-xl text-center text-xs text-slate-500">
            保存された解析履歴はありません。
          </div>
        ) : (
          <div className="bg-white rounded-xl border border-slate-200 shadow-2xs overflow-hidden">
            <table className="w-full text-left text-xs text-slate-700">
              <thead className="bg-slate-50 border-b border-slate-200 text-slate-500 font-semibold uppercase tracking-wider">
                <tr>
                  <th className="py-3 px-4">解析名</th>
                  <th className="py-3 px-4">プライマー</th>
                  <th className="py-3 px-4 text-center">判定</th>
                  <th className="py-3 px-4 text-center">増幅候補 / 全数</th>
                  <th className="py-3 px-4">解析日時</th>
                  <th className="py-3 px-4 text-right">アクション</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {recentAnalyses.map((job) => (
                  <tr
                    key={job.id}
                    className="hover:bg-slate-50 transition-colors cursor-pointer"
                    onClick={() => handleSelectJob(job.id)}
                  >
                    <td className="py-3 px-4 font-semibold text-slate-900">
                      {job.name}
                    </td>
                    <td className="py-3 px-4 font-mono text-slate-600">
                      <div className="truncate max-w-xs">
                        F: {job.forward_primer} / R: {job.reverse_primer}
                      </div>
                    </td>
                    <td className="py-3 px-4 text-center">
                      <span className="px-2 py-0.5 rounded-full text-2xs font-semibold bg-teal-50 text-teal-700 border border-teal-200">
                        {job.overall_classification || "完了"}
                      </span>
                    </td>
                    <td className="py-3 px-4 text-center font-mono font-medium">
                      {job.candidates_count} / {job.total_sequences}
                    </td>
                    <td className="py-3 px-4 text-slate-400 whitespace-nowrap">
                      {job.created_at
                        ? new Date(job.created_at).toLocaleString()
                        : "-"}
                    </td>
                    <td className="py-3 px-4 text-right">
                      <button
                        onClick={(e) => {
                          e.stopPropagation();
                          handleSelectJob(job.id);
                        }}
                        className="inline-flex items-center gap-1 px-2.5 py-1 bg-teal-50 text-teal-700 hover:bg-teal-100 rounded text-xs font-semibold transition-colors"
                      >
                        <span>結果を開く</span>
                        <ArrowRight className="w-3 h-3" />
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
};
