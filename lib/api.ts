import { ScrapeRequest, VideoFilters, VideoRecord } from "@/lib/types";

const API_BASE =
  process.env.NEXT_PUBLIC_API_BASE_URL ??
  (process.env.NODE_ENV === "development" ? "http://127.0.0.1:8000" : "/api");

function withQuery(path: string, filters?: VideoFilters): string {
  if (!filters) return `${API_BASE}${path}`;
  const q = new URLSearchParams();
  Object.entries(filters).forEach(([k, v]) => {
    if (v) q.set(k, v);
  });
  const qs = q.toString();
  return `${API_BASE}${path}${qs ? `?${qs}` : ""}`;
}

export async function fetchVideos(filters?: VideoFilters): Promise<VideoRecord[]> {
  const res = await fetch(withQuery("/videos", filters), { cache: "no-store" });
  if (!res.ok) throw new Error("Failed to load videos");
  return res.json();
}

export async function triggerScrape(payload: ScrapeRequest): Promise<{ added: number; records: VideoRecord[] }> {
  const res = await fetch(`${API_BASE}/scrape-and-analyze`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export async function uploadManual(file: File): Promise<VideoRecord> {
  const form = new FormData();
  form.append("file", file);
  const res = await fetch(`${API_BASE}/upload-manual`, { method: "POST", body: form });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export function csvExportUrl(): string {
  return `${API_BASE}/videos/export`;
}
