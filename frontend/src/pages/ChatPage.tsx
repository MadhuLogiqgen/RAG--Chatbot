import { useMutation } from "@tanstack/react-query";
import { FormEvent, useEffect, useRef, useState } from "react";
import { chatService } from "@/services/authService";
import type { ChatMessage, ChatSource } from "@/utils/types";

let localId = 0;
function nextId() {
  localId += 1;
  return `local-${localId}`;
}

export default function ChatPage() {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [question, setQuestion] = useState("");
  const [sessionId, setSessionId] = useState<string | undefined>(undefined);
  const scrollRef = useRef<HTMLDivElement>(null);

  const queryMutation = useMutation({
    mutationFn: chatService.query,
    onSuccess: (data) => {
      setSessionId(data.session_id);
      setMessages((prev) => [...prev, data.message]);
    },
  });

  useEffect(() => {
    scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: "smooth" });
  }, [messages, queryMutation.isPending]);

  const handleSubmit = (event: FormEvent) => {
    event.preventDefault();
    const trimmed = question.trim();
    if (!trimmed || queryMutation.isPending) return;

    setMessages((prev) => [
      ...prev,
      {
        id: nextId(),
        role: "user",
        content: trimmed,
        sources: null,
        created_at: new Date().toISOString(),
      },
    ]);
    queryMutation.mutate({ question: trimmed, session_id: sessionId });
    setQuestion("");
  };

  return (
    <div className="flex h-[calc(100vh-9rem)] flex-col rounded-2xl border border-slate-800 bg-slate-900">
      <div className="border-b border-slate-800 px-6 py-4">
        <h1 className="text-xl font-semibold text-white">Chat with your documents</h1>
        <p className="mt-1 text-sm text-slate-400">
          Ask questions about the PDFs you uploaded. Answers cite the source chunks.
        </p>
      </div>

      <div ref={scrollRef} className="flex-1 space-y-4 overflow-y-auto px-6 py-6">
        {messages.length === 0 && !queryMutation.isPending && (
          <p className="text-sm text-slate-500">
            No messages yet. Try asking something about your uploaded documents.
          </p>
        )}

        {messages.map((message) => (
          <MessageBubble key={message.id} message={message} />
        ))}

        {queryMutation.isPending && (
          <div className="flex justify-start">
            <div className="rounded-2xl bg-slate-800 px-4 py-2 text-sm text-slate-400">Thinking…</div>
          </div>
        )}

        {queryMutation.isError && (
          <p className="text-sm text-red-400">Something went wrong. Please try again.</p>
        )}
      </div>

      <form onSubmit={handleSubmit} className="border-t border-slate-800 p-4">
        <div className="flex gap-3">
          <input
            value={question}
            onChange={(event) => setQuestion(event.target.value)}
            placeholder="Ask a question…"
            className="flex-1 rounded-lg border border-slate-700 bg-slate-950 px-4 py-2 text-sm text-white placeholder-slate-500 focus:border-brand-600 focus:outline-none"
          />
          <button
            type="submit"
            disabled={queryMutation.isPending || !question.trim()}
            className="rounded-lg bg-brand-600 px-4 py-2 text-sm font-medium text-white hover:bg-brand-700 disabled:opacity-60"
          >
            Send
          </button>
        </div>
      </form>
    </div>
  );
}

function MessageBubble({ message }: { message: ChatMessage }) {
  const isUser = message.role === "user";
  return (
    <div className={isUser ? "flex justify-end" : "flex justify-start"}>
      <div
        className={
          isUser
            ? "max-w-[80%] rounded-2xl bg-brand-600 px-4 py-2 text-sm text-white"
            : "max-w-[80%] rounded-2xl bg-slate-800 px-4 py-2 text-sm text-slate-100"
        }
      >
        <p className="whitespace-pre-wrap">{message.content}</p>
        {!isUser && message.sources && message.sources.length > 0 && (
          <Sources sources={message.sources} />
        )}
      </div>
    </div>
  );
}

function Sources({ sources }: { sources: ChatSource[] }) {
  return (
    <div className="mt-3 border-t border-slate-700 pt-2">
      <p className="text-xs font-medium text-slate-400">Sources</p>
      <ul className="mt-1 space-y-1">
        {sources.map((source, index) => (
          <li key={`${source.document_id}-${source.chunk_index}-${index}`} className="text-xs text-slate-400">
            {source.document_name} · chunk {source.chunk_index} · score {source.score.toFixed(3)}
          </li>
        ))}
      </ul>
    </div>
  );
}
