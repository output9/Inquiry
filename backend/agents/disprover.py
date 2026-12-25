import time
from ddgs import DDGS
from backend.agents.generator import get_llm, extract_text, invoke_with_retry
from backend.rag.source_filter import is_citable_source


def search_counter_evidence(topic: str, max_results: int = 8):
    """Disprover's own research — hunts for counter-evidence, deduplicated and filtered."""
    queries = [
        f"{topic} criticism limitations",
        f"{topic} does not work ineffective",
    ]

    seen_urls = set()
    counter_sources = []
    topic_keywords = set(topic.lower().split())

    for q in queries:
        for attempt in range(3):
            try:
                with DDGS() as ddgs:
                    for r in ddgs.text(q, max_results=max_results):
                        url = r.get("href", "")
                        title = r.get("title", "Untitled")
                        snippet = r.get("body", "")

                        if url in seen_urls or not is_citable_source(url):
                            continue

                        combined_text = (title + " " + snippet).lower()
                        if not any(kw in combined_text for kw in topic_keywords if len(kw) > 3):
                            continue

                        seen_urls.add(url)
                        counter_sources.append({"title": title, "url": url, "snippet": snippet})
                break  # success, move to next query
            except Exception as e:
                print(f"[Disprover] Search attempt {attempt+1} failed for '{q}': {e}")
                time.sleep(2 * (attempt + 1))  # backoff: 2s, 4s, 6s
        if len(counter_sources) >= max_results:
            break

    return counter_sources


def query_existing_rag(vector_store, topic: str, k: int = 4):
    docs = vector_store.similarity_search(topic, k=k)
    return [f"[Existing source] {d.metadata.get('title','')}\n{d.page_content}" for d in docs]


def disprove_draft(draft: str, topic: str, vector_store) -> dict:
    counter_sources = search_counter_evidence(topic)
    existing_context = query_existing_rag(vector_store, topic)

    numbered_counter = "\n\n".join(
        f"[Counter-source {i+1}] {c['title']} ({c['url']})\n{c['snippet']}"
        for i, c in enumerate(counter_sources)
    )
    existing_context_text = "\n\n".join(existing_context)

    prompt = f"""You are an adversarial critic whose sole job is to attempt to disprove the central claim of the following research paper.

Do not comment on writing quality, structure, or citations. Focus exclusively on the core argument.

DRAFT:
{draft}

NUMBERED COUNTER-EVIDENCE (your only source for outside claims):
{numbered_counter}

PAPER'S OWN SOURCE POOL:
{existing_context_text}

STRICT RULES:
- You may only reference specific findings, statistics, or studies if they appear in the NUMBERED COUNTER-EVIDENCE or PAPER'S OWN SOURCE POOL above.
- Every external claim you make MUST end with a bracketed tag like [Counter-source 2] or [Existing source] pointing to exactly where it came from.
- Do NOT invent author names, years, or study findings from memory. If no numbered source supports a point, do not make that point.
- If the numbered counter-evidence is weak or irrelevant, say so honestly rather than inventing something better.

Look for:
- Counter-evidence that contradicts the central claim
- Logical gaps or unsupported leaps in the central argument
- Overgeneralization (e.g. animal results claimed as human results)
- Cherry-picking within the paper's own source pool

Respond in this exact format:
VERDICT: [DISPROVED or NOT_DISPROVED]
FINDINGS: [numbered findings, each ending in a bracketed source tag]
"""
    llm = get_llm()
    response = invoke_with_retry(llm, prompt)
    text = extract_text(response.content)

    verdict = "DISPROVED" if "VERDICT: DISPROVED" in text.upper() else "NOT_DISPROVED"

    return {
        "verdict": verdict,
        "findings": text,
        "counter_sources_used": counter_sources
    }