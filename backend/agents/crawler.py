import time
from ddgs import DDGS
from langchain_core.documents import Document
from backend.rag.vector_store import create_vector_store
from backend.rag.source_filter import is_citable_source
import re


def slugify(topic: str) -> str:
    return re.sub(r'[^a-z0-9]+', '_', topic.lower()).strip('_')


def search_with_retry(query: str, max_results: int, max_retries: int = 3):
    """DuckDuckGo's free backend intermittently fails under repeated use. Retry with backoff."""
    for attempt in range(max_retries):
        try:
            with DDGS() as ddgs:
                return list(ddgs.text(query, max_results=max_results))
        except Exception as e:
            wait = 5 * (attempt + 1)
            print(f"[Crawler] Search attempt {attempt+1} failed: {e}. Waiting {wait}s before retry...")
            time.sleep(wait)
    raise ValueError(f"Search failed after {max_retries} attempts. DuckDuckGo may be temporarily rate-limiting this environment — wait a few minutes and try again.")


def crawl_topic(topic: str, max_results: int = 8):
    print(f"[Crawler] Searching for: {topic}")

    results = search_with_retry(topic, max_results)

    if not results:
        raise ValueError("No search results found for this topic.")

    documents = []
    sources = []

    for r in results:
        title = r.get("title", "Untitled")
        # Defensive cleanup: DDG sometimes returns garbled/concatenated titles
        if len(title) > 120 or title.count(" - ") > 3:
            title = title.split(" - ")[0].strip() or "Untitled"

        url = r.get("href", "")
        snippet = r.get("body", "")

        if not is_citable_source(url, strict=True):
            continue

        doc = Document(
            page_content=f"{title}\n\n{snippet}",
            metadata={"title": title, "url": url}
        )
        documents.append(doc)
        sources.append({"title": title, "url": url})

    if not documents:
        raise ValueError("No citable sources remained after filtering.")

    topic_id = slugify(topic)
    print(f"[Crawler] Building vector store: {topic_id}")
    vector_store = create_vector_store(topic_id, documents)

    print(f"[Crawler] Done. {len(documents)} sources indexed.")
    return {
        "topic_id": topic_id,
        "vector_store": vector_store,
        "sources": sources
    }