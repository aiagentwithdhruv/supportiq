'use client';

import { useCallback, useEffect, useRef, useState } from 'react';
import { PageHeader } from '@/components/layout/page-header';
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { api } from '@/lib/api';
import {
  FileText,
  Upload,
  Trash2,
  File,
  CheckCircle2,
  Loader2,
  AlertCircle,
  Clock,
  X,
  Image,
  Music,
  Video,
} from 'lucide-react';

// ---------------------------------------------------------------------------
// Types
// ---------------------------------------------------------------------------

interface KnowledgeDocument {
  id: string;
  title: string;
  source_type: string;
  mime_type?: string;
  status: 'pending' | 'processing' | 'ready' | 'failed';
  metadata: {
    file_type?: string;
    file_size?: number;
    chunk_count?: number;
    original_filename?: string;
    modality?: string;
  };
  created_at: string;
  updated_at: string;
}

// ---------------------------------------------------------------------------
// Helpers
// ---------------------------------------------------------------------------

const STATUS_CONFIG: Record<
  KnowledgeDocument['status'],
  { label: string; bg: string; text: string; icon: React.ElementType }
> = {
  pending: { label: 'Pending', bg: 'bg-warning/10', text: 'text-warning', icon: Clock },
  processing: { label: 'Processing', bg: 'bg-brand/10', text: 'text-brand', icon: Loader2 },
  ready: { label: 'Ready', bg: 'bg-success/10', text: 'text-success', icon: CheckCircle2 },
  failed: { label: 'Failed', bg: 'bg-error/10', text: 'text-error', icon: AlertCircle },
};

function formatBytes(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

function formatDate(iso: string): string {
  const d = new Date(iso);
  return d.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });
}

function fileTypeLabel(type?: string): string {
  if (!type) return 'File';
  if (type.includes('pdf')) return 'PDF';
  if (type.includes('text') || type.includes('txt')) return 'TXT';
  if (type.includes('image') || type.includes('png') || type.includes('jpg') || type.includes('jpeg')) return 'Image';
  if (type.includes('audio') || type.includes('mp3') || type.includes('wav')) return 'Audio';
  if (type.includes('video') || type.includes('mp4') || type.includes('mov')) return 'Video';
  return type.toUpperCase();
}

function fileTypeIcon(type?: string) {
  const label = fileTypeLabel(type);
  if (label === 'Image') return Image;
  if (label === 'Audio') return Music;
  if (label === 'Video') return Video;
  if (label === 'PDF') return FileText;
  return File;
}

// ---------------------------------------------------------------------------
// Component
// ---------------------------------------------------------------------------

export default function KnowledgePage() {
  const [documents, setDocuments] = useState<KnowledgeDocument[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Upload state
  const [uploading, setUploading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState<string | null>(null);
  const [uploadError, setUploadError] = useState<string | null>(null);
  const [dragOver, setDragOver] = useState(false);

  const fileInputRef = useRef<HTMLInputElement>(null);
  const pollRef = useRef<ReturnType<typeof setInterval> | null>(null);

  // ---- Fetch documents ----
  const fetchDocuments = useCallback(async () => {
    try {
      const res = await api.get<{ data: KnowledgeDocument[] }>('/knowledge/documents');
      setDocuments(res.data);
      setError(null);
    } catch {
      setError('Failed to load documents');
    } finally {
      setLoading(false);
    }
  }, []);

  // ---- Initial load ----
  useEffect(() => {
    fetchDocuments();
  }, [fetchDocuments]);

  // ---- Polling while any doc is processing ----
  useEffect(() => {
    const hasProcessing = documents.some(
      (d) => d.status === 'processing' || d.status === 'pending'
    );

    if (hasProcessing && !pollRef.current) {
      pollRef.current = setInterval(() => {
        fetchDocuments();
      }, 5000);
    } else if (!hasProcessing && pollRef.current) {
      clearInterval(pollRef.current);
      pollRef.current = null;
    }

    return () => {
      if (pollRef.current) {
        clearInterval(pollRef.current);
        pollRef.current = null;
      }
    };
  }, [documents, fetchDocuments]);

  // ---- Upload handler ----
  const handleUpload = async (file: File) => {
    const validExtensions = [
      '.pdf', '.txt',
      '.png', '.jpg', '.jpeg', '.gif', '.webp',
      '.mp3', '.wav', '.m4a', '.webm', '.ogg',
      '.mp4', '.mov', '.avi', '.mkv',
    ];
    const ext = file.name.slice(file.name.lastIndexOf('.')).toLowerCase();

    if (!validExtensions.includes(ext)) {
      setUploadError(`Unsupported file type "${ext}". Supported: PDF, TXT, Images, Audio, Video.`);
      return;
    }

    setUploading(true);
    setUploadProgress(`Uploading "${file.name}"...`);
    setUploadError(null);

    try {
      const formData = new FormData();
      formData.append('file', file);

      await api.upload('/knowledge/documents', formData);

      setUploadProgress(null);
      await fetchDocuments();
    } catch (err) {
      setUploadError(err instanceof Error ? err.message : 'Upload failed');
    } finally {
      setUploading(false);
      if (fileInputRef.current) {
        fileInputRef.current.value = '';
      }
    }
  };

  // ---- Delete handler ----
  const handleDelete = async (id: string) => {
    try {
      await api.delete(`/knowledge/documents/${id}`);
      setDocuments((prev) => prev.filter((d) => d.id !== id));
    } catch {
      setError('Failed to delete document');
    }
  };

  // ---- Drag & drop ----
  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
    setDragOver(true);
  };

  const handleDragLeave = (e: React.DragEvent) => {
    e.preventDefault();
    setDragOver(false);
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setDragOver(false);
    const file = e.dataTransfer.files?.[0];
    if (file) handleUpload(file);
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) handleUpload(file);
  };

  const openFilePicker = () => fileInputRef.current?.click();

  // ---- Loading state ----
  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-brand" />
      </div>
    );
  }

  // ---- Error state (full page) ----
  if (error && documents.length === 0) {
    return (
      <div>
        <PageHeader
          title="Knowledge Base"
          description="Manage documents that power AI responses"
        />
        <Card className="mt-4">
          <div className="py-16 flex flex-col items-center justify-center text-center">
            <AlertCircle className="text-error mb-3" size={40} strokeWidth={1.5} />
            <p className="text-sm font-medium text-text-primary">{error}</p>
            <Button variant="secondary" size="sm" className="mt-4" onClick={fetchDocuments}>
              Try again
            </Button>
          </div>
        </Card>
      </div>
    );
  }

  return (
    <div>
      <PageHeader
        title="Knowledge Base"
        description="Manage documents that power AI responses"
        action={
          <Button size="sm" onClick={openFilePicker} disabled={uploading}>
            <Upload size={16} className="mr-1.5" />
            Upload Document
          </Button>
        }
      />

      {/* Hidden file input */}
      <input
        ref={fileInputRef}
        type="file"
        accept=".pdf,.txt,.png,.jpg,.jpeg,.gif,.webp,.mp3,.wav,.m4a,.webm,.ogg,.mp4,.mov,.avi,.mkv"
        className="hidden"
        onChange={handleFileChange}
      />

      {/* Upload drop zone */}
      <div
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
        onDrop={handleDrop}
        onClick={openFilePicker}
        className={`mt-4 border-2 border-dashed rounded-lg cursor-pointer transition-colors duration-150 ${
          dragOver
            ? 'border-brand bg-brand/5'
            : 'border-border hover:border-brand/40 bg-surface'
        }`}
      >
        <div className="py-8 flex flex-col items-center justify-center text-center">
          {uploading ? (
            <>
              <Loader2 className="text-brand mb-2 animate-spin" size={28} />
              <p className="text-sm font-medium text-text-primary">
                {uploadProgress ?? 'Uploading...'}
              </p>
            </>
          ) : (
            <>
              <Upload className="text-text-muted mb-2" size={28} strokeWidth={1.5} />
              <p className="text-sm font-medium text-text-primary">
                Drag & drop a file here, or click to browse
              </p>
              <p className="text-xs text-text-muted mt-1">Supports PDF, TXT, Images, Audio, and Video files</p>
            </>
          )}
        </div>
      </div>

      {/* Upload error */}
      {uploadError && (
        <div className="mt-3 flex items-center gap-2 bg-error/10 text-error text-sm px-3 py-2 rounded-lg">
          <AlertCircle size={14} className="flex-shrink-0" />
          <span className="flex-1">{uploadError}</span>
          <button onClick={() => setUploadError(null)} className="flex-shrink-0">
            <X size={14} />
          </button>
        </div>
      )}

      {/* Inline error banner (when docs exist but refresh failed) */}
      {error && documents.length > 0 && (
        <div className="mt-3 flex items-center gap-2 bg-error/10 text-error text-sm px-3 py-2 rounded-lg">
          <AlertCircle size={14} className="flex-shrink-0" />
          <span className="flex-1">{error}</span>
          <button onClick={() => setError(null)} className="flex-shrink-0">
            <X size={14} />
          </button>
        </div>
      )}

      {/* Document list or empty state */}
      {documents.length === 0 ? (
        <Card className="mt-4">
          <div className="py-16 flex flex-col items-center justify-center text-center">
            <FileText className="text-text-muted mb-3" size={40} strokeWidth={1.5} />
            <p className="text-sm font-medium text-text-primary">No documents yet</p>
            <p className="text-sm text-text-muted mt-1 max-w-xs">
              Upload PDFs, text, images, audio, or video to build your knowledge base. The AI
              will use them to answer customer questions.
            </p>
            <Button variant="secondary" size="sm" className="mt-4" onClick={openFilePicker}>
              <Upload size={14} className="mr-1.5" />
              Upload your first document
            </Button>
          </div>
        </Card>
      ) : (
        <Card className="mt-4">
          {/* Table header */}
          <div className="hidden sm:grid grid-cols-[1fr_100px_80px_80px_100px_48px] gap-3 items-center pb-3 border-b border-border text-[11px] font-semibold tracking-wider text-text-muted uppercase">
            <span>Document</span>
            <span>Status</span>
            <span>Type</span>
            <span>Chunks</span>
            <span>Uploaded</span>
            <span />
          </div>

          {/* Rows */}
          <div className="divide-y divide-border">
            {documents.map((doc) => {
              const statusCfg = STATUS_CONFIG[doc.status];
              const StatusIcon = statusCfg.icon;

              return (
                <div
                  key={doc.id}
                  className="grid grid-cols-1 sm:grid-cols-[1fr_100px_80px_80px_100px_48px] gap-2 sm:gap-3 items-center py-3"
                >
                  {/* Title + file info */}
                  <div className="flex items-center gap-3 min-w-0">
                    {(() => {
                      const FileIcon = fileTypeIcon(doc.mime_type || doc.source_type);
                      return (
                        <div className="w-8 h-8 rounded-lg bg-brand/10 flex items-center justify-center flex-shrink-0">
                          <FileIcon size={16} className="text-brand" />
                        </div>
                      );
                    })()}
                    <div className="min-w-0">
                      <p className="text-sm font-medium text-text-primary truncate">
                        {doc.title}
                      </p>
                      {doc.metadata.file_size != null && (
                        <p className="text-xs text-text-muted">
                          {formatBytes(doc.metadata.file_size)}
                        </p>
                      )}
                    </div>
                  </div>

                  {/* Status badge */}
                  <div>
                    <span
                      className={`inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-xs font-medium ${statusCfg.bg} ${statusCfg.text}`}
                    >
                      <StatusIcon
                        size={12}
                        className={doc.status === 'processing' ? 'animate-spin' : ''}
                      />
                      {statusCfg.label}
                    </span>
                  </div>

                  {/* File type */}
                  <span className="text-xs text-text-muted">
                    {fileTypeLabel(doc.mime_type || doc.source_type || doc.metadata.file_type)}
                  </span>

                  {/* Chunk count */}
                  <span className="text-xs text-text-muted">
                    {doc.metadata.chunk_count ?? '-'}
                  </span>

                  {/* Date */}
                  <span className="text-xs text-text-muted">{formatDate(doc.created_at)}</span>

                  {/* Delete */}
                  <button
                    onClick={() => handleDelete(doc.id)}
                    className="w-8 h-8 flex items-center justify-center rounded-lg text-text-muted hover:text-error hover:bg-error/10 transition-colors duration-150"
                    title="Delete document"
                  >
                    <Trash2 size={15} />
                  </button>
                </div>
              );
            })}
          </div>
        </Card>
      )}
    </div>
  );
}
