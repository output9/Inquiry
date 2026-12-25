from backend.agents.generator import get_llm, extract_text, invoke_with_retry


class ChatSession:
    """Holds conversation history for one user's chat session on one specific paper."""

    def __init__(self, paper: str, vector_store, sources: list):
        self.paper = paper
        self.vector_store = vector_store
        self.sources = sources
        self.history = []  # list of {"role": "user"/"assistant", "content": str}

    def _build_context(self, question: str, k: int = 5) -> str:
        docs = self.vector_store.similarity_search(question, k=k)
        chunks = []
        for doc in docs:
            title = doc.metadata.get("title", "Untitled")
            url = doc.metadata.get("url", "")
            chunks.append(f"[Source] {title} ({url})\n{doc.page_content}")
        return "\n\n".join(chunks)

    def _build_history_text(self, max_turns: int = 6) -> str:
        recent = self.history[-max_turns:]
        lines = []
        for turn in recent:
            role = "User" if turn["role"] == "user" else "Assistant"
            lines.append(f"{role}: {turn['content']}")
        return "\n".join(lines)

    def ask(self, question: str) -> str:
        retrieved_context = self._build_context(question)
        history_text = self._build_history_text()

        prompt = f"""You are answering questions about a specific research paper. Ground every answer strictly in the paper text and the retrieved source material below — never use outside knowledge.

THE PAPER:
{self.paper}

RETRIEVED SOURCE MATERIAL (for deeper grounding on the current question):
{retrieved_context}

CONVERSATION SO FAR:
{history_text if history_text else "(this is the first question)"}

NEW QUESTION: {question}

RULES:
- Answer only using the paper above and the retrieved source material. Do not introduce facts, studies, or claims not present in either.
- If the paper doesn't address the question, say so directly rather than guessing or filling the gap with outside knowledge.
- Keep the answer focused and conversational — this is a chat, not another essay. A few sentences is usually enough unless the question genuinely requires more.
- If the user's question refers back to something earlier in the conversation (e.g. "what about that study you mentioned"), use the CONVERSATION SO FAR to resolve what they mean.

Answer:
"""
        llm = get_llm()
        response = invoke_with_retry(llm, prompt)
        answer = extract_text(response.content)

        self.history.append({"role": "user", "content": question})
        self.history.append({"role": "assistant", "content": answer})

        return answer