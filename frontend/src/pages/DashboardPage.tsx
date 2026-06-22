import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { ChangeEvent, useRef } from "react";
import { documentService } from "@/services/authService";
import type { DocumentItem } from "@/utils/types";

function formatBytes(bytes: number) {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

export default function DashboardPage() {
  const fileInputRef = useRef<HTMLInputElement>(null);
  const queryClient = useQueryClient();

  const documentsQuery = useQuery({
    queryKey: ["documents"],
    queryFn: documentService.list,
  });

  const uploadMutation = useMutation({
    mutationFn: documentService.upload,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["documents"] }),
  });

  const deleteMutation = useMutation({
    mutationFn: documentService.delete,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["documents"] }),
  });

  const handleUpload = (event: ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (file) {
      uploadMutation.mutate(file);
      event.target.value = "";
    }
  };

  const documents = (documentsQuery.data ?? []) as DocumentItem[];

  return (
    <div className="space-y-8">
      <section className="rounded-2xl border border-slate-800 bg-slate-900 p-6">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <h1 className="text-2xl font-semibold text-white">Dashboard</h1>
            <p className="mt-1 text-sm text-slate-400">
              Upload PDFs to build your knowledge base. Chat and quizzes come next.
            </p>
          </div>
          <div>
            <input
              ref={fileInputRef}
              type="file"
              accept="application/pdf"
              className="hidden"
              onChange={handleUpload}
            />
            <button
              onClick={() => fileInputRef.current?.click()}
              disabled={uploadMutation.isPending}
              className="rounded-lg bg-brand-600 px-4 py-2 text-sm font-medium text-white hover:bg-brand-700 disabled:opacity-60"
            >
              {uploadMutation.isPending ? "Uploading..." : "Upload PDF"}
            </button>
          </div>
        </div>
      </section>

      <section className="rounded-2xl border border-slate-800 bg-slate-900 p-6">
        <h2 className="text-lg font-medium text-white">Your documents</h2>
        {documentsQuery.isLoading && <p className="mt-4 text-sm text-slate-400">Loading documents...</p>}
        {documentsQuery.isError && (
          <p className="mt-4 text-sm text-red-400">Could not load documents. Is the backend running?</p>
        )}
        {!documentsQuery.isLoading && documents.length === 0 && (
          <p className="mt-4 text-sm text-slate-400">No PDFs uploaded yet.</p>
        )}
        <ul className="mt-4 divide-y divide-slate-800">
          {documents.map((document) => (
            <li key={document.id} className="flex items-center justify-between gap-4 py-4">
              <div>
                <p className="font-medium text-white">{document.original_filename}</p>
                <p className="text-sm text-slate-400">
                  {formatBytes(document.file_size)} · {document.status}
                  {document.page_count ? ` · ${document.page_count} pages` : ""}
                </p>
              </div>
              <button
                onClick={() => deleteMutation.mutate(document.id)}
                disabled={deleteMutation.isPending}
                className="rounded-lg border border-slate-700 px-3 py-1.5 text-sm text-red-300 hover:bg-slate-800"
              >
                Delete
              </button>
            </li>
          ))}
        </ul>
      </section>
    </div>
  );
}
