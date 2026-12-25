from backend.agents.crawler import crawl_topic
from backend.agents.generator import generate_draft
from backend.agents.chat_agent import ChatSession

topic = "intermittent fasting longevity research"

result = crawl_topic(topic)
paper = generate_draft(topic, result["vector_store"], result["sources"])

print("\n=== PAPER GENERATED, STARTING CHAT ===\n")

session = ChatSession(paper, result["vector_store"], result["sources"])

questions = [
    "What's the main claim of this paper?",
    "Does it say fasting definitely extends human lifespan?",
    "What did you just say about human lifespan — can you say it more simply?",
    "Does the paper mention anything about time-restricted eating specifically?",
]

for q in questions:
    print(f"USER: {q}")
    answer = session.ask(q)
    print(f"ASSISTANT: {answer}\n")