/**
 * PrimerScope - API Service Client
 */
import type {
  ValidateRequestPayload,
  ValidateResponse,
  DemoDataset,
  ProjectSummary,
  AnalysisJobSummary,
} from "../types/bio";

const API_BASE = import.meta.env.VITE_API_BASE || "/api/v1";

export async function quickValidate(
  payload: ValidateRequestPayload
): Promise<ValidateResponse> {
  const res = await fetch(`${API_BASE}/analyses/quick-validate`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });

  if (!res.ok) {
    const errorData = await res.json().catch(() => ({}));
    throw new Error(
      errorData.detail || "解析リクエストの送信中にエラーが発生しました。"
    );
  }

  return res.json();
}

export async function saveAndValidate(
  payload: ValidateRequestPayload,
  projectId?: string
): Promise<ValidateResponse> {
  const url = projectId
    ? `${API_BASE}/analyses/save-and-validate?project_id=${projectId}`
    : `${API_BASE}/analyses/save-and-validate`;

  const res = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });

  if (!res.ok) {
    const errorData = await res.json().catch(() => ({}));
    throw new Error(
      errorData.detail || "解析の保存および実行中にエラーが発生しました。"
    );
  }

  return res.json();
}

export async function getAnalysisById(jobId: string): Promise<ValidateResponse> {
  const res = await fetch(`${API_BASE}/analyses/${jobId}`);
  if (!res.ok) {
    throw new Error("保存された解析結果の取得に失敗しました。");
  }
  return res.json();
}

export async function getRecentAnalyses(): Promise<AnalysisJobSummary[]> {
  const res = await fetch(`${API_BASE}/analyses/recent`);
  if (!res.ok) {
    return [];
  }
  return res.json();
}

export async function getDemoDatasets(): Promise<DemoDataset[]> {
  const res = await fetch(`${API_BASE}/demos`);
  if (!res.ok) {
    return [];
  }
  return res.json();
}

export async function getProjects(): Promise<ProjectSummary[]> {
  const res = await fetch(`${API_BASE}/projects`);
  if (!res.ok) {
    return [];
  }
  return res.json();
}

export async function createProject(name: string, description?: string): Promise<ProjectSummary> {
  const res = await fetch(`${API_BASE}/projects`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ name, description }),
  });
  if (!res.ok) {
    throw new Error("プロジェクトの作成に失敗しました。");
  }
  return res.json();
}

export function getExportCsvUrl(jobId: string): string {
  return `${API_BASE}/analyses/${jobId}/export/csv`;
}

export function getExportFastaUrl(jobId: string): string {
  return `${API_BASE}/analyses/${jobId}/export/fasta`;
}
