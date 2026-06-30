import { useState } from "react";
import { processUploadedPaper, saveProcessedPaper } from "../api/client";
import type { UploadedPaper } from "../types";
import {
  buildSavePaperPayload,
  getStringValue,
  getUploadedPaperChunkCount,
  getUploadedPaperFilename,
  getUploadedPaperPreview,
  getUploadedPaperStatus,
  getUploadedPaperTitle
} from "../utils/uploadHelpers";
import JsonToggle from "./JsonToggle";

type UploadPaperProps = {
  onPaperSaved: () => void;
  onError: (message: string) => void;
};

function UploadPaper({ onPaperSaved, onError }: UploadPaperProps) {
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [uploadedPaper, setUploadedPaper] = useState<UploadedPaper | null>(null);
  const [uploadMessage, setUploadMessage] = useState("");
  const [uploadInputKey, setUploadInputKey] = useState(0);
  const [processingUpload, setProcessingUpload] = useState(false);
  const [savingPaper, setSavingPaper] = useState(false);

  const uploadedPaperPreview = getUploadedPaperPreview(uploadedPaper);
  const uploadedPaperChunkCount = getUploadedPaperChunkCount(uploadedPaper);
  const uploadedPaperStatus = getUploadedPaperStatus(uploadedPaper);

  function handleFileChange(file: File | null) {
    setSelectedFile(file);
    setUploadedPaper(null);
    setUploadMessage("");
  }

  async function handleProcessPaper() {
    if (!selectedFile) {
      setUploadMessage("Choose a PDF first.");
      return;
    }

    try {
      setProcessingUpload(true);
      setUploadMessage("");
      setUploadedPaper(null);
      onError("");

      const data = await processUploadedPaper(selectedFile);

      setUploadedPaper(data);
      setUploadMessage(getStringValue(data, ["message"]) || "Paper processed successfully.");
    } catch (err) {
      const message =
        err instanceof Error
          ? err.message
          : "Could not process paper. Check that the backend is running.";

      setUploadMessage(message);
    } finally {
      setProcessingUpload(false);
    }
  }

  async function handleSavePaper() {
    const payload = buildSavePaperPayload(uploadedPaper, selectedFile?.name);

    if (!payload) {
      setUploadMessage("Process a paper before adding it to the database.");
      return;
    }

    if (!payload.chunks || payload.chunks.length === 0) {
      setUploadMessage("The processed paper JSON does not contain chunks, so it cannot be saved.");
      return;
    }

    try {
      setSavingPaper(true);
      setUploadMessage("");
      onError("");

      const data = await saveProcessedPaper(payload);

      setUploadMessage(
        getStringValue(data, ["message"]) ||
          "Paper added to database successfully. You can now ask about it from Stored Papers."
      );

      onPaperSaved();
    } catch (err) {
      const message =
        err instanceof Error
          ? err.message
          : "Could not save paper. Check that /save-paper is working.";

      setUploadMessage(message);
    } finally {
      setSavingPaper(false);
    }
  }

  function discardUploadedPaper() {
    setSelectedFile(null);
    setUploadedPaper(null);
    setUploadMessage("");
    setUploadInputKey((currentKey) => currentKey + 1);
  }

  return (
    <section className="workspace">
      <div className="workspace-header">
        <h2>Upload a new paper</h2>
        <p>Process a PDF, preview the extracted output, then add it to the database or discard it.</p>
      </div>

      <div className="upload-panel">
        <input
          key={uploadInputKey}
          type="file"
          accept="application/pdf"
          onChange={(event) => handleFileChange(event.target.files?.[0] || null)}
        />

        <button
          className="secondary-button"
          type="button"
          onClick={handleProcessPaper}
          disabled={!selectedFile || processingUpload}
        >
          {processingUpload ? "Processing..." : "Process Paper"}
        </button>
      </div>

      {selectedFile && !uploadedPaper && (
        <div className="paper-summary">
          <p className="question-label">Selected paper</p>
          <h3>{selectedFile.name}</h3>
          <p className="muted">
            Click Process Paper to extract metadata, create chunks, and return structured JSON.
          </p>
        </div>
      )}

      {uploadedPaper && (
        <div className="paper-summary">
          <p className="question-label">Processed paper</p>
          <h3>{getUploadedPaperTitle(uploadedPaper, selectedFile?.name)}</h3>

          <div className="upload-stats">
            <span>Filename: {getUploadedPaperFilename(uploadedPaper, selectedFile?.name)}</span>

            {uploadedPaperChunkCount !== null && (
              <span>Chunks created: {uploadedPaperChunkCount}</span>
            )}

            {uploadedPaperStatus && <span>Status: {uploadedPaperStatus}</span>}
          </div>

          {uploadedPaperPreview && (
            <>
              <p className="question-label preview-label">Preview</p>
              <p className="preview-text">{uploadedPaperPreview}</p>
            </>
          )}

          <JsonToggle data={uploadedPaper} />
        </div>
      )}

      <div className="decision-row">
        <button
          className="send-button"
          type="button"
          onClick={handleSavePaper}
          disabled={!uploadedPaper || savingPaper}
        >
          {savingPaper ? "Adding..." : "Add to Database"}
        </button>

        <button
          className="ghost-button"
          type="button"
          onClick={discardUploadedPaper}
          disabled={!selectedFile && !uploadedPaper}
        >
          Discard
        </button>
      </div>

      {uploadMessage && <p className="notice">{uploadMessage}</p>}
    </section>
  );
}

export default UploadPaper;