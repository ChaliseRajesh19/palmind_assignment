from openai import OpenAI
from app.core.config import get_settings
from app.services.retrieval import RetrievedChunk

class RAGAnswerer:
    def __init__(self) -> None:
        settings = get_settings()
        self.client = OpenAI(api_key=settings.openai_api_key)
        self.model = settings.llm_model

    def answer(self, question: str, history: list[dict[str, str]], chunks: list[RetrievedChunk]) -> str:
        if not chunks:
            return "I couldn't find that information in the available knowledge base. Could you ask about a topic covered by the documents?"
        context = "\n\n".join(f"[Source: {chunk.filename}]\n{chunk.text}" for chunk in chunks)
        system = (
            "You are a helpful assistant answering questions using the supplied knowledge base context. "
            "Ground factual claims in context. If context does not answer the question, say you don't know "
            "based on the available documents. Do not fabricate citations or facts."
        )
        messages = [{"role": "system", "content": system}]
        messages.extend(history)
        messages.append({"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"})
        response = self.client.chat.completions.create(model=self.model, temperature=0.1, messages=messages)
        return response.choices[0].message.content or "I couldn't generate an answer from the provided context."
