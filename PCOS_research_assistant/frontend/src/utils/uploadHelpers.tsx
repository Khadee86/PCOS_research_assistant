import type { SavePaperPayload, UploadedPaper } from "../types";

export function getNestedValue(source: UploadedPaper, path: string): unknown {
  return path.split(".").reduce<unknown>((currentValue, pathPart) => {
    if (
      currentValue &&
      typeof currentValue === "object" &&
      pathPart in currentValue
    ) {
      return (currentValue as Record<string, unknown>)[pathPart];
    }

    return undefined;
  }, source);
}

export function getStringValue(source: UploadedPaper | null, keys: string[]): string {
  if (!source) {
    return "";
  }

  for (const key of keys) {
    const value = getNestedValue(source, key);

    if (typeof value === "string" && value.trim()) {
      return value.trim();
    }

    if (typeof value === "number") {
      return String(value);
    }
  }

  return "";
}

export function getNumberValue(source: UploadedPaper | null, keys: string[]): number | null {
  if (!source) {
    return null;
  }

  for (const key of keys) {
    const value = getNestedValue(source, key);

    if (typeof value === "number") {
      return value;
    }

    if (typeof value === "string") {
      const parsed = Number(value);

      if (!Number.isNaN(parsed)) {
        return parsed;
      }
    }

    if (Array.isArray(value)) {
      return value.length;
    }
  }

  return null;
}

export function getObjectValue(
  source: UploadedPaper | null,
  keys: string[]
): Record<string, unknown> {
  if (!source) {
    return {};
  }

  for (const key of keys) {
    const value = getNestedValue(source, key);

    if (value && typeof value === "object" && !Array.isArray(value)) {
      return value as Record<string, unknown>;
    }
  }

  return {};
}

export function getArrayValue(source: UploadedPaper | null, keys: string[]): unknown[] {
  if (!source) {
    return [];
  }

  for (const key of keys) {
    const value = getNestedValue(source, key);

    if (Array.isArray(value)) {
      return value;
    }
  }

  return [];
}

export function getUploadedPaperTitle(
  uploadedPaper: UploadedPaper | null,
  selectedFileName?: string
): string {
  return (
    getStringValue(uploadedPaper, [
      "title",
      "paper.title",
      "metadata.title",
      "paper_metadata.title",
      "extracted_metadata.title"
    ]) ||
    selectedFileName ||
    "Uploaded paper"
  );
}

export function getUploadedPaperFilename(
  uploadedPaper: UploadedPaper | null,
  selectedFileName?: string
): string {
  return (
    getStringValue(uploadedPaper, [
      "filename",
      "file_name",
      "paper.filename",
      "metadata.filename"
    ]) ||
    selectedFileName ||
    "Unknown filename"
  );
}

export function getUploadedPaperPreview(uploadedPaper: UploadedPaper | null): string {
  return getStringValue(uploadedPaper, [
    "preview",
    "text_preview",
    "extracted_text_preview",
    "preview_text",
    "text_excerpt"
  ]);
}

export function getUploadedPaperStatus(uploadedPaper: UploadedPaper | null): string {
  return getStringValue(uploadedPaper, ["status"]);
}

export function getUploadedPaperChunkCount(uploadedPaper: UploadedPaper | null): number | null {
  return getNumberValue(uploadedPaper, [
    "chunks_created",
    "chunks_from_upload",
    "chunk_count",
    "total_chunks",
    "chunks"
  ]);
}

export function buildSavePaperPayload(
  uploadedPaper: UploadedPaper | null,
  selectedFileName?: string
): SavePaperPayload | null {
  if (!uploadedPaper) {
    return null;
  }

  const filename =
    getStringValue(uploadedPaper, [
      "filename",
      "file_name",
      "paper.filename",
      "metadata.filename"
    ]) ||
    selectedFileName ||
    "uploaded_paper.pdf";

  const metadata = getObjectValue(uploadedPaper, [
    "metadata",
    "paper.metadata",
    "paper_metadata",
    "extracted_metadata"
  ]);

  const chunks = getArrayValue(uploadedPaper, [
    "chunks",
    "paper.chunks",
    "text_chunks",
    "processed_chunks"
  ]);

  return {
    filename,
    metadata,
    chunks,
    force_update: false
  };
}