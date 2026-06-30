import type {
  AskResponse,
  Paper,
  PapersResponse,
  SavePaperPayload,
  UploadedPaper,
  VectorStats
} from "../types";

const API_BASE_URL = "http://127.0.0.1:8000";

async function getErrorMessage(response: Response, fallback: string): Promise<string> {
  const errorData: unknown = await response.json().catch(() => null);

  if (
    errorData &&
    typeof errorData === "object" &&
    "detail" in errorData &&
    typeof (errorData as { detail: unknown }).detail === "string"
  ) {
    return (errorData as { detail: string }).detail;
  }

  return fallback;
}

export async function getVectorStats(): Promise<VectorStats> {
  const response = await fetch(`${API_BASE_URL}/vector-stats`);

  if (!response.ok) {
    throw new Error("Failed to fetch vector database stats.");
  }

  return response.json();
}

export async function getStoredPapers(): Promise<Paper[]> {
  const response = await fetch(`${API_BASE_URL}/papers`);

  if (!response.ok) {
    throw new Error("Failed to fetch stored papers.");
  }

  const data: PapersResponse = await response.json();
  return data.papers || [];
}

export async function askQuestionFromDatabase(params: {
  question: string;
  n_results: number;
}): Promise<AskResponse> {
  const response = await fetch(`${API_BASE_URL}/ask`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json"
    },
    body: JSON.stringify({
      question: params.question,
      scope: "database",
      n_results: params.n_results
    })
  });

  if (!response.ok) {
    throw new Error("Failed to get database answer.");
  }

  return response.json();
}

export async function askQuestionFromPaper(params: {
  question: string;
  paper_id: string;
  n_results: number;
}): Promise<AskResponse> {
  const response = await fetch(`${API_BASE_URL}/ask`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json"
    },
    body: JSON.stringify({
      question: params.question,
      scope: "paper",
      paper_id: params.paper_id,
      n_results: params.n_results,
      min_similarity_score: 0.0
    })
  });

  if (!response.ok) {
    throw new Error("Failed to get paper-specific answer.");
  }

  return response.json();
}

export async function processUploadedPaper(file: File): Promise<UploadedPaper> {
  const formData = new FormData();
  formData.append("file", file);

  const response = await fetch(`${API_BASE_URL}/upload/`, {
    method: "POST",
    body: formData
  });

  if (!response.ok) {
    const message = await getErrorMessage(response, "Failed to process uploaded paper.");
    throw new Error(message);
  }

  return response.json();
}

export async function saveProcessedPaper(payload: SavePaperPayload): Promise<UploadedPaper> {
  const response = await fetch(`${API_BASE_URL}/save-paper`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json"
    },
    body: JSON.stringify(payload)
  });

  if (!response.ok) {
    const message = await getErrorMessage(response, "Failed to save paper.");
    throw new Error(message);
  }

  return response.json();
}