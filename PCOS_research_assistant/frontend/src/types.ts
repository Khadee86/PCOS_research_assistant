export type Tab = "ask-database" | "upload-paper" | "stored-papers";

export type VectorStats = {
  collection_name: string;
  collection_count: number;
  paper_count: number;
  embedding_model: string;
  chroma_path: string;
};

export type Paper = {
  paper_id: string;
  filename?: string | null;
  title: string;
  author?: string;
  year: string;
};

export type PapersResponse = {
  paper_count: number;
  papers: Paper[];
};

export type Source = {
  title: string;
  year?: string;
  journal?: string;
  doi?: string;
  filename?: string;
  paper_id?: string;
  chunk_id?: number;
  similarity_score?: number;
  distance?: number;
};

export type AskResponse = {
  status: string;
  answer: string;
  question: string;
  scope: string;
  paper_id?: string | null;
  sources: Source[];
  retrieved_matches: number;
  relevant_matches: number;
};

export type UploadedPaper = Record<string, unknown>;

export type SavePaperPayload = {
  filename: string;
  metadata: Record<string, unknown>;
  chunks: unknown[];
  force_update: boolean;
};