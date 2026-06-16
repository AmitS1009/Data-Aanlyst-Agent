import axios from "axios";

export const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000/api/v1";

export const api = axios.create({ baseURL: API_BASE_URL });

api.interceptors.request.use((config) => {
  if (typeof window !== "undefined") {
    const token = localStorage.getItem("daa_access_token");
    if (token) config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export type Dataset = {
  id: string;
  name: string;
  version: number;
  content_type: string;
  size_bytes: number;
  schema_summary: Record<string, unknown>;
  pii_findings: Record<string, unknown>;
  quality_report: Record<string, unknown>;
};

export type AnalysisJob = {
  id: string;
  conversation_id: string;
  question: string;
  status: string;
  result: Record<string, any>;
  error?: string | null;
};
