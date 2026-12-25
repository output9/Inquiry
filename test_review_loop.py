from backend.agents.crawler import crawl_topic
from backend.agents.generator import generate_draft
from backend.agents.reviewer import review_draft
from backend.agents.disprover import disprove_draft
from backend.agents.iteration_controller import IterationController
from backend.agents.evaluator import evaluate_paper
from backend.agents.notes_agent import generate_notes

topic = "intermittent fasting longevity research"

result = crawl_topic(topic)

controller = IterationController(topic, len(result["sources"]))
print(f"\n[Iteration Controller] {controller.explain()}\n")

draft = generate_draft(topic, result["vector_store"], result["sources"])
last_review = None
last_disprove = None

while True:
    print(f"\n=== DRAFT (round {controller.round_number + 1}) ===")
    print(draft)

    review = review_draft(draft)
    print(f"\n=== REVIEWER ===\n{review}")

    disprove_result = disprove_draft(draft, topic, result["vector_store"])
    print(f"\n=== DISPROVER === Verdict: {disprove_result['verdict']}\n{disprove_result['findings']}")

    last_review = review
    last_disprove = disprove_result

    controller.record_round(review, disprove_result)
    decision = controller.should_stop()
    print(f"\n[Iteration Controller] {decision['reason']}")

    if decision["stop"]:
        break

    draft = generate_draft(
        topic, result["vector_store"], result["sources"],
        reviewer_feedback=review,
        disprover_findings=disprove_result["findings"]
    )

print("\n\n=== APPLYING FINAL ROUND'S FEEDBACK (closing pass) ===")

# Two guaranteed passes: keyword-based "is it fixed?" checks are too
# unreliable to trust, so instead we always run a second pass using fresh
# review feedback on the first pass's output. Cheap (2 extra calls total)
# and doesn't depend on fragile text matching.
draft = generate_draft(
    topic, result["vector_store"], result["sources"],
    reviewer_feedback=last_review,
    disprover_findings=last_disprove["findings"]
)

closing_review = review_draft(draft)
print(f"\n[Closing pass 1] Review of result:\n{closing_review}\n")

draft = generate_draft(
    topic, result["vector_store"], result["sources"],
    reviewer_feedback=closing_review,
    disprover_findings=last_disprove["findings"]
)
print("[Closing pass 2] Applied fresh feedback from closing pass 1's review.")

print("\n\n=== FINAL DRAFT ===")
print(draft)
print(f"\n[Iteration Controller] Final summary: {controller.explain()}")

print("\n\n=== EVALUATOR ===")
eval_result = evaluate_paper(draft, topic, result["vector_store"], result["sources"])
print(f"Citation Accuracy Score: {eval_result['citation_accuracy_score']}/100")
print(f"Groundedness Score: {eval_result['groundedness_score']}/100")
print(eval_result['full_report'])

print("\n\n=== NOTES AGENT ===")
notes = generate_notes(draft, result["sources"])
print("--- Summary Points ---")
print(notes["summary_points"])
print("\n--- Bibliography ---")
print(notes["bibliography"])