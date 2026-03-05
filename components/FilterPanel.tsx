"use client";

import { useState } from "react";
import { ScrapeRequest, VideoFilters } from "@/lib/types";

type Props = {
  loading: boolean;
  onFilterChange: (filters: VideoFilters) => void;
  onScrape: (request: ScrapeRequest) => Promise<void>;
  onUpload: (file: File) => Promise<void>;
};

const age = ["15-25", "26-35", "36-45", "46-55"];
const gender = ["Male", "Female", "Unknown"];
const emotion = ["Happy", "Angry", "Sad", "Surprise", "Disgust", "Fear", "Neutral"];
const region = ["North India", "South India", "East India", "West India", "Other"];
const lang = ["Hindi", "English"];

export default function FilterPanel({ loading, onFilterChange, onScrape, onUpload }: Props) {
  const [keywords, setKeywords] = useState("indian vlog, street interview, public speaking");
  const [maxResults, setMaxResults] = useState(8);
  const [filters, setFilters] = useState<VideoFilters>({});

  function updateFilter<K extends keyof VideoFilters>(key: K, value: VideoFilters[K]) {
    const next = { ...filters };
    if (value === "" || value === undefined) {
      delete next[key];
    } else {
      next[key] = value;
    }
    setFilters(next);
    onFilterChange(next);
  }

  return (
    <section className="rounded-2xl border border-slate/20 bg-white/80 p-5 shadow-sm">
      <h2 className="text-xl font-semibold text-slate">Filters & Actions</h2>
      <p className="mt-1 text-sm text-slate/80">Only public Hindi/English videos. Max duration: 30 seconds.</p>

      <div className="mt-4 grid gap-3 md:grid-cols-3">
        <select className="rounded-lg border p-2" onChange={(e) => updateFilter("language", e.target.value as never)} defaultValue="">
          <option value="">Language</option>
          {lang.map((v) => <option key={v}>{v}</option>)}
        </select>
        <select className="rounded-lg border p-2" onChange={(e) => updateFilter("age_group", e.target.value as never)} defaultValue="">
          <option value="">Age Group</option>
          {age.map((v) => <option key={v}>{v}</option>)}
        </select>
        <select className="rounded-lg border p-2" onChange={(e) => updateFilter("gender", e.target.value as never)} defaultValue="">
          <option value="">Gender</option>
          {gender.map((v) => <option key={v}>{v}</option>)}
        </select>
        <select className="rounded-lg border p-2" onChange={(e) => updateFilter("emotion", e.target.value as never)} defaultValue="">
          <option value="">Emotion</option>
          {emotion.map((v) => <option key={v}>{v}</option>)}
        </select>
        <select className="rounded-lg border p-2" onChange={(e) => updateFilter("region", e.target.value as never)} defaultValue="">
          <option value="">Region</option>
          {region.map((v) => <option key={v}>{v}</option>)}
        </select>
        <input
          className="rounded-lg border p-2"
          type="number"
          min={1}
          max={20}
          value={maxResults}
          onChange={(e) => setMaxResults(Number(e.target.value))}
          placeholder="Max results"
        />
      </div>

      <div className="mt-3">
        <label className="text-sm text-slate/80">Search keywords (comma separated)</label>
        <input
          className="mt-1 w-full rounded-lg border p-2"
          value={keywords}
          onChange={(e) => setKeywords(e.target.value)}
          placeholder="indian speaker, hindi interview"
        />
      </div>

      <div className="mt-4 flex flex-wrap gap-3">
        <button
          disabled={loading}
          onClick={() =>
            onScrape({
              ...filters,
              keywords: keywords.split(",").map((k) => k.trim()).filter(Boolean),
              max_results: maxResults
            })
          }
          className="rounded-lg bg-accent px-4 py-2 font-medium text-white disabled:opacity-60"
        >
          Analyze YouTube Videos
        </button>

        <label className="cursor-pointer rounded-lg bg-mint px-4 py-2 font-medium text-ink">
          Manual Upload
          <input
            hidden
            type="file"
            accept="video/*"
            onChange={(e) => {
              const f = e.target.files?.[0];
              if (f) onUpload(f);
            }}
          />
        </label>
      </div>
    </section>
  );
}
