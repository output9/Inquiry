from backend.agents.generator import get_llm, extract_text, invoke_with_retry


def gather_full_source_content(vector_store, topic: str, k: int = 15) -> str:
    """Pull a broad slice of the RAG store so Evaluator can cross-check claims against real content."""
    docs = vector_store.similarity_search(topic, k=k)
    chunks = []
    for doc in docs:
        title = doc.metadata.get("title", "Untitled")
        url = doc.metadata.get("url", "")
        chunks.append(f"[Source] {title} ({url})\n{doc.page_content}")
    return "\n\n".join(chunks)


def evaluate_paper(final_draft: str, topic: str, vector_store, sources: list) -> dict:
    source_content = gather_full_source_content(vector_store, topic)
    source_list = "\n".join(f"- {s['title']} ({s['url']})" for s in sources)

    prompt = f"""You are a rigorous, skeptical fact-checking evaluator. Your default assumption is that papers contain at least some imperfections — a perfect score is rare and must be earned, not assumed.

FINAL PAPER:
{final_draft}

AVAILABLE SOURCE CONTENT (what the paper's citations should actually be supported by):
{source_content}

FULL LIST OF SOURCES USED BY THE PAPER:
{source_list}

Your task:
1. CITATION ACCURACY: For each distinct citation or attributed claim in the paper, check whether the AVAILABLE SOURCE CONTENT actually supports that specific claim. Flag any claim that is unsupported, overstated, or attributed to the wrong source.
2. GROUNDEDNESS: Assess whether the paper's overall claims are consistent with what the source material actually shows.
3. BIBLIOGRAPHY HYGIENE CHECK (part of groundedness): Explicitly check whether every bibliography entry is cited at least once in the body text, and whether every in-text citation has a matching bibliography entry. Note any mismatch.

STRICT RULES:
- Before assigning any score above 90, you must explicitly state what you checked and why nothing disqualified a near-perfect score. A score of 100 requires you to state that you specifically looked for (a) unsupported claims, (b) overstated claims, (c) uncited bibliography entries, and (d) source misattribution, and found none of these in any of them.
- Only flag a claim as unsupported if you can point to a specific mismatch between the claim and the AVAILABLE SOURCE CONTENT provided above.
- Do NOT fabricate what a source "should" say from your own training knowledge — judge only against the source content given here.
- If the source content is insufficient to verify a specific claim either way, say so explicitly rather than guessing, and this should count against a perfect score.

Respond in this exact format:
CITATION_ACCURACY_SCORE: [0-100]
GROUNDEDNESS_SCORE: [0-100]
CHECKS_PERFORMED: [briefly list what you actually checked for this specific paper]
FLAGGED_CLAIMS: [numbered list of specific claims that are unsupported, overstated, unverifiable, or bibliography mismatches. Write "None found." only if you've completed the CHECKS_PERFORMED list above and are confident.]
SUMMARY: [2-3 sentence overall assessment]
"""
    llm = get_llm()
    response = invoke_with_retry(llm, prompt)
    text = extract_text(response.content)

    citation_score = _extract_score(text, "CITATION_ACCURACY_SCORE")
    groundedness_score = _extract_score(text, "GROUNDEDNESS_SCORE")

    return {
        "citation_accuracy_score": citation_score,
        "groundedness_score": groundedness_score,
        "full_report": text
    }


def _extract_score(text: str, label: str) -> int:
    for line in text.splitlines():
        if line.strip().upper().startswith(label):
            digits = "".join(ch for ch in line.split(":", 1)[1] if ch.isdigit())
            if digits:
                return min(100, int(digits))
    return -1  # couldn't parse