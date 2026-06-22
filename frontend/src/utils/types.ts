export interface User {
  id: string;
  email: string;
  full_name: string | null;
  is_active: boolean;
  is_verified: boolean;
  created_at: string;
}

export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

export interface AuthResponse {
  user: User;
  tokens: TokenResponse;
}

export interface DocumentItem {
  id: string;
  filename: string;
  original_filename: string;
  file_size: number;
  status: "pending" | "processing" | "ready" | "failed";
  page_count: number | null;
  created_at: string;
  updated_at: string;
}

export interface ChatSession {
  id: string;
  title: string;
  created_at: string;
  updated_at: string;
}

export interface ChatSource {
  document_id: string;
  document_name: string;
  chunk_index: number;
  score: number;
}

export interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  sources: ChatSource[] | null;
  created_at: string;
}

export interface ChatQueryResponse {
  session_id: string;
  answer: string;
  sources: ChatSource[];
  message: ChatMessage;
}
