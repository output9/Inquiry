from backend.agents.crawler import crawl_topic
from backend.agents.generator import generate_draft
from backend.agents.reviewer import review_draft
from backend.agents.disprover import disprove_draft
from backend.agents.iteration_controller import IterationController
from backend.agents.evaluator import evaluate_paper
from backend.agents.notes_agent import generate_notes
from backend.job_store import update_job


def run_pipeline(job_id: str, topic: str):
    try:
        update_job(job_id, status="running", stage="crawling")
        crawl_result = crawl_topic(topic)
        vector_store = crawl_result["vector_store"]
        sources = crawl_result["sources"]

        controller = IterationController(topic, len(sources))

        update_job(job_id, stage="drafting", round=1)
        draft = generate_draft(topic, vector_store, sources)

        last_review = None
        last_disprove = None

        while True:
            update_job(job_id, stage="reviewing", round=controller.round_number + 1)
            review = review_draft(draft)

            update_job(job_id, stage="disproving", round=controller.round_number + 1)
            disprove_result = disprove_draft(draft, topic, vector_store)

            last_review = review
            last_disprove = disprove_result

            controller.record_round(review, disprove_result)
            decision = controller.should_stop()

            if decision["stop"]:
                break

            update_job(job_id, stage="revising", round=controller.round_number + 1)
            draft = generate_draft(
                topic, vector_store, sources,
                reviewer_feedback=review,
                disprover_findings=disprove_result["findings"]
            )

        update_job(job_id, stage="finalizing")
        draft = generate_draft(
            topic, vector_store, sources,
            reviewer_feedback=last_review,
            disprover_findings=last_disprove["findings"]
        )
        closing_review = review_draft(draft)
        draft = generate_draft(
            topic, vector_store, sources,
            reviewer_feedback=closing_review,
            disprover_findings=last_disprove["findings"]
        )

        update_job(job_id, stage="evaluating")
        eval_result = evaluate_paper(draft, topic, vector_store, sources)

        update_job(job_id, stage="generating_notes")
        notes = generate_notes(draft, sources)

        update_job(
            job_id,
            status="complete",
            stage="complete",
            paper=draft,
            vector_store=vector_store,
            sources=sources,
            result={
                "paper": draft,
                "evaluation": eval_result,
                "sources": sources,
                "iteration_summary": controller.explain(),
            },
            notes=notes,
        )

    except Exception as e:
        update_job(job_id, status="error", stage="error", error=str(e))