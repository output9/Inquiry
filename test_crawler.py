# from backend.agents.crawler import crawl_topic

# result = crawl_topic("does intermittent fasting improve longevity")

# print("\n--- SOURCES FOUND ---")
# for s in result["sources"]:
#     print(f"- {s['title']} ({s['url']})")

from backend.agents.crawler import crawl_topic
from backend.agents.generator import generate_draft

result = crawl_topic("intermittent fasting longevity research")

print("\n--- SOURCES FOUND ---")
for s in result["sources"]:
    print(f"- {s['title']} ({s['url']})")

print("\n--- GENERATING DRAFT ---")
draft = generate_draft(
    topic="intermittent fasting longevity research",
    vector_store=result["vector_store"],
    sources=result["sources"]
)

print("\n--- DRAFT 1 ---\n")
print(draft)