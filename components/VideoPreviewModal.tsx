"use client";

type Props = {
  url: string | null;
  onClose: () => void;
};

export default function VideoPreviewModal({ url, onClose }: Props) {
  if (!url) return null;
  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 p-4">
      <div className="w-full max-w-3xl rounded-xl bg-white p-4">
        <div className="mb-2 flex items-center justify-between">
          <h3 className="font-semibold">Video Preview</h3>
          <button className="rounded bg-slate px-3 py-1 text-white" onClick={onClose}>
            Close
          </button>
        </div>
        <video controls className="max-h-[70vh] w-full rounded-lg">
          <source src={url} />
        </video>
      </div>
    </div>
  );
}
