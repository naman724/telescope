import type { ActivationItem, Company, CompanyDetail, Feedback, PipelineRun } from "./types";

const API_BASE = import.meta.env.VITE_API_BASE_URL ?? "";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...(init?.headers ?? {})
    },
    ...init
  });

  if (!response.ok) {
    const detail = await response.text();
    throw new Error(detail || `Request failed: ${response.status}`);
  }

  return response.json() as Promise<T>;
}

export function fetchCompanies(params: { search?: string; niche?: string; minScore?: number }) {
  const query = new URLSearchParams();
  if (params.search) query.set("search", params.search);
  if (params.niche) query.set("niche", params.niche);
  if (params.minScore !== undefined) query.set("min_score", String(params.minScore));
  const suffix = query.toString() ? `?${query.toString()}` : "";
  return request<Company[]>(`/api/companies${suffix}`);
}

export function fetchCompany(id: string) {
  return request<CompanyDetail>(`/api/companies/${id}`);
}

export function fetchActivation() {
  return request<ActivationItem[]>("/api/activation");
}

export function fetchLatestRun() {
  return request<PipelineRun>("/api/runs/latest");
}

export function refreshPipeline() {
  return request<{ success: boolean; dagster_run_id: string; latest_run: PipelineRun }>("/api/refresh", {
    method: "POST"
  });
}

export function postFeedback(payload: {
  company_id: string;
  action: "accepted" | "rejected" | "snoozed" | "note";
  note: string;
  actor: string;
}) {
  return request<Feedback>("/api/feedback", {
    method: "POST",
    body: JSON.stringify(payload)
  });
}
