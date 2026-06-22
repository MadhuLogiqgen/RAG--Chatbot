import api from "@/services/api";
import type { ChatQueryResponse, TokenResponse, User } from "@/utils/types";
import { tokenStorage } from "@/utils/tokenStorage";

export const authService = {
  register: async (payload: { email: string; password: string; full_name?: string }) => {
    const response = await api.post<User>("/auth/register", payload);
    return response.data;
  },

  login: async (payload: { email: string; password: string }) => {
    const response = await api.post<TokenResponse>("/auth/login", payload);
    tokenStorage.setTokens(response.data.access_token, response.data.refresh_token);
    return response.data;
  },

  logout: async () => {
    const refreshToken = tokenStorage.getRefreshToken();
    if (refreshToken) {
      await api.post("/auth/logout", { refresh_token: refreshToken });
    }
    tokenStorage.clear();
  },

  me: async () => {
    const response = await api.get<User>("/auth/me");
    return response.data;
  },
};

export const documentService = {
  list: async () => {
    const response = await api.get("/documents");
    return response.data;
  },

  upload: async (file: File) => {
    const formData = new FormData();
    formData.append("file", file);
    const response = await api.post("/documents/upload", formData, {
      headers: { "Content-Type": "multipart/form-data" },
    });
    return response.data;
  },

  delete: async (documentId: string) => {
    await api.delete(`/documents/${documentId}`);
  },
};

export const chatService = {
  history: async (sessionId?: string) => {
    const response = await api.get("/chat/history", {
      params: sessionId ? { session_id: sessionId } : undefined,
    });
    return response.data;
  },

  query: async (payload: { question: string; session_id?: string }) => {
    const response = await api.post<ChatQueryResponse>("/chat/query", payload);
    return response.data;
  },
};
