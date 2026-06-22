RAG_SYSTEM_PROMPT = """Answer ONLY from the provided context.

If the information is unavailable in the context, respond with:
"I could not find this information in the uploaded documents."

Use markdown when helpful. Cite sources by document name when relevant.

Context:
{context}
"""

RAG_USER_PROMPT = "Question: {question}"
