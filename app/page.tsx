"use client";

import { useEffect, useState } from "react";
import FilterPanel from "@/components/FilterPanel";
import VideoTable from "@/components/VideoTable";
import VideoPreviewModal from "@/components/VideoPreviewModal";
import { csvExportUrl, fetchVideos, triggerScrape, uploadManual } from "@/lib/api";
import { ScrapeRequest, VideoFilters, VideoRecord } from "@/lib/types";

export default function HomePage() {
  const [records, setRecords] = useState<VideoRecord[]>([]);
  const [filters, setFilters] = useState<VideoFilters>({});
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [status, setStatus] = useState<string | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);

  async function load(activeFilters?: VideoFilters) {
    try {
      const rows = await fetchVideos(activeFilters ?? filters);
      setRecords(rows);
      setError(null);
    } catch (e) {
      setError((e as Error).message);
    }
  }

  useEffect(() => {
    load();
  }, []);

  async function onScrape(request: ScrapeRequest) {
    setLoading(true);
    setError(null);
    setStatus("Searching and analyzing videos... this may take a minute.");
    try {
      const res = await triggerScrape(request);
      await load(filters);
      if (res.added === 0) {
        setStatus("No new videos found matching these criteria on YouTube.");
      } else {
        setStatus(`Successfully analyzed ${res.added} new video(s).`);
      }
    } catch (e) {
      setError((e as Error).message);
      setStatus(null);
    } finally {
      setLoading(false);
    }
  }

  async function onUpload(file: File) {
    setLoading(true);
    setError(null);
    setStatus("Uploading and analyzing video...");
    try {
      await uploadManual(file);
      await load(filters);
      setStatus("Video uploaded and analyzed successfully.");
    } catch (e) {
      setError((e as Error).message);
      setStatus(null);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="space-y-6">
      <header>
        <h1 className="text-3xl font-bold text-slate">Indian Video Behaviour Analyzer</h1>
        <p className="mt-2 max-w-3xl text-sm text-slate/90">
          Public YouTube videos are analyzed for non-identifying behavior traits. Limitations: model inference can be wrong, accent rules are heuristic, and only Hindi/English clips are accepted.
        </p>
      </header>

      <FilterPanel
        loading={loading}
        onFilterChange={(next) => {
          setFilters(next);
          load(next);
        }}
        onScrape={onScrape}
        onUpload={onUpload}
      />

      <div className="flex items-center justify-between">
        <h2 className="text-xl font-semibold text-slate">Repository</h2>
        <a href={csvExportUrl()} className="rounded-lg bg-slate px-4 py-2 text-sm font-medium text-sand">
          Export CSV
        </a>
      </div>

      {status ? <p className="rounded-lg bg-blue-50 p-3 text-sm text-blue-700 border border-blue-200">{status}</p> : null}
      {error ? <p className="rounded-lg bg-red-50 p-3 text-sm text-red-700 border border-red-200">{error}</p> : null}
      <VideoTable records={records} onPreview={setPreviewUrl} />
      <VideoPreviewModal url={previewUrl} onClose={() => setPreviewUrl(null)} />
    </div>
  );
}
