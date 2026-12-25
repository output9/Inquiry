import time
from langchain_google_genai import ChatGoogleGenerativeAI
from backend.config import GOOGLE_API_KEY


def extract_text(content) -> str:
    """Gemini returns content as a list of blocks sometimes; pull out just the text."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for block in content:
            if isinstance(block, dict) and block.get("type") == "text":
                parts.append(block.get("text", ""))
            elif isinstance(block, str):
                parts.append(block)
        return "\n".join(parts)
    return str(content)


def get_llm():
    return ChatGoogleGenerativeAI(
        model="gemini-3.5-flash-lite",
        google_api_key=GOOGLE_API_KEY
    )


def invoke_with_retry(llm, prompt, max_retries=3):
    """Shared retry helper — used by Generator, Reviewer, and Disprover."""
    for attempt in range(max_retries):
        try:
            return llm.invoke(prompt)
        except Exception as e:
            if "429" in str(e) or "RESOURCE_EXHAUSTED" in str(e):
                wait = 15 * (attempt + 1)
                print(f"[Rate limit] Waiting {wait}s before retry {attempt+1}/{max_retries}...")
                time.sleep(wait)
            else:
                raise
    raise RuntimeError("Max retries exceeded due to persistent rate limiting.")


def build_context_from_sources(vector_store, topic: str, k: int = 6) -> str:
    docs = vector_store.similarity_search(topic, k=k)
    context_chunks = []
    for i, doc in enumerate(docs, 1):
        title = doc.metadata.get("title", "Untitled")
        url = doc.metadata.get("url", "")
        context_chunks.append(f"[Source {i}] {title} ({url})\n{doc.page_content}")
    return "\n\n".join(context_chunks)


def generate_draft(topic: str, vector_store, sources: list, reviewer_feedback: str = None, disprover_findings: str = None) -> str:
    context = build_context_from_sources(vector_store, topic)

    source_list = "\n".join(
        f"- {s['title']} ({s['url']})" for s in sources
    )

    base_prompt = f"""You are an academic researcher writing a well-structured research paper.

TOPIC / CLAIM: {topic}

SOURCE MATERIAL (retrieved from research):
{context}

FULL SOURCE LIST (use for bibliography):
{source_list}

Write a complete, well-structured research paper investigating this topic. Include:
1. Abstract (short summary)
2. Introduction
3. Method/Argument (how you're approaching the claim)
4. Evidence (draw directly from the source material above, cite sources by title)
5. Discussion (nuance, limitations, counterpoints)
6. Conclusion
7. Bibliography (list all sources used)

Before writing the bibliography, check the FULL SOURCE LIST for entries that refer to the same underlying study or article (e.g. the same paper mirrored on PMC, Nature, and ScienceDirect, or the same title differing only in URL or subtitle). Merge these into a single bibliography entry, listing all its available URLs together, rather than creating duplicate numbered entries for the same work.

CRITICAL RULE: You may ONLY cite sources that appear in the SOURCE MATERIAL or FULL SOURCE LIST above. Do NOT cite any paper, author, journal, or DOI from your own training knowledge, even if you believe it is real and relevant.

The SOURCE MATERIAL and FULL SOURCE LIST only contain a title and URL for each source — no author names, publication years, journal volumes, or page numbers are provided. You MUST NOT invent these details. In the bibliography, format each entry using ONLY the title and URL exactly as given, like this: "[Title as given] — Available at: [URL]". Do not add author names, years, journal names, volumes, or page numbers unless they are explicitly written in the title or URL itself. If you don't know the exact author, do not guess. Fabricating any bibliographic detail, however small, is a critical failure.

When including a URL in the bibliography, copy it character-for-character exactly as it appears in the FULL SOURCE LIST above. Do not modify, merge, shorten, or add to any URL in any way, even to make it look cleaner or more consistent. A corrupted URL is as serious a failure as a fabricated one.

In the body text, when citing a source, refer to it by its title in quotes or a short recognizable form (e.g. "the Nature Aging review" or "the NEJM paper"), not by inventing an author name.

Be precise and evidence-grounded. Do not invent facts not supported by the source material. If evidence is mixed or inconclusive, say so honestly.
"""

    if reviewer_feedback:
        base_prompt += f"""

REVIEWER FEEDBACK FROM PREVIOUS DRAFT (apply these fixes directly, EXCEPT do not fabricate bibliographic metadata even if feedback requests formal citation style — the no-fabrication rule above overrides any such request):
{reviewer_feedback}
"""

    if disprover_findings:
        base_prompt += f"""

ADVERSARIAL CHALLENGE FROM PREVIOUS DRAFT (Disprover attacked your core claim — you must work out your own response):
{disprover_findings}

This is NOT a list of fixes to apply mechanically. You must independently decide how to respond: narrow or re-scope the claim if it's overstated, restructure the argument to address the gap, add appropriate hedging/caveats, or explain why the challenge doesn't actually undermine the core claim if you believe it doesn't. Do not ignore this challenge — the revised paper must visibly account for it.
"""

    llm = get_llm()
    response = invoke_with_retry(llm, base_prompt)
    return extract_text(response.content)