"use client";

import { VideoRecord } from "@/lib/types";

type Props = {
  records: VideoRecord[];
  onPreview: (url: string) => void;
};

export default function VideoTable({ records, onPreview }: Props) {
  if (!records.length) {
    return (
      <div className="rounded-xl border border-dashed p-10 text-center">
        <p className="text-lg font-medium text-slate">No videos found matching these filters.</p>
        <p className="mt-1 text-sm text-slate/60">Try changing your filters or Analyze a new YouTube video.</p>
      </div>
    );
  }

  return (
    <div className="overflow-x-auto rounded-2xl border bg-white/80">
      <table className="min-w-full text-left text-sm">
        <thead className="bg-slate text-sand">
          <tr>
            {["ID", "Method", "Language", "Gender", "Age", "Region", "Emotion", "Description", "Preview"].map((h) => (
              <th className="px-3 py-2 font-medium" key={h}>{h}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {records.map((r) => (
            <tr key={r.video_id} className="border-t">
              <td className="px-3 py-2">{r.video_id}</td>
              <td className="px-3 py-2">{r.video_method}</td>
              <td className="px-3 py-2">{r.language}</td>
              <td className="px-3 py-2">{r.gender}</td>
              <td className="px-3 py-2">{r.age_group}</td>
              <td className="px-3 py-2">{r.region}</td>
              <td className="px-3 py-2">{r.emotion}</td>
              <td className="max-w-xs px-3 py-2">{r.description}</td>
              <td className="px-3 py-2">
                {r.file_path ? (
                  <button
                    className="rounded bg-accent px-3 py-1 text-white"
                    onClick={() => {
                      if (r.file_path) {
                        onPreview(`${process.env.NEXT_PUBLIC_API_BASE_URL ?? "/api"}/videos/file/${encodeURIComponent(r.file_path)}`);
                      }
                    }}
                  >
                    Open
                  </button>
                ) : (
                  "-"
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
