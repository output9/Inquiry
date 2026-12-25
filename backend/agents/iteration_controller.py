from backend.agents.generator import get_llm, extract_text, invoke_with_retry
from backend.agents.reviewer import reviewer_satisfied

MAX_K_HARD_CAP = 6


def estimate_starting_k(topic: str, num_sources: int) -> dict:
    """Before the loop starts: estimate how many revision rounds this topic likely needs."""
    prompt = f"""You are an editorial planner deciding how many revision rounds a research paper needs before publication.

TOPIC / CLAIM: {topic}
NUMBER OF SOURCES FOUND BY INITIAL RESEARCH: {num_sources}

Consider:
- Broad, well-established topics with abundant evidence typically need fewer rounds (2-3) since there's less ambiguity to resolve.
- Narrow, contested, or under-evidenced topics typically need more rounds (4-6) since claims will need more careful scoping and hedging.
- Very few sources (under 5) suggests either a niche topic (needs more rounds to scope carefully) or a poorly-searchable topic (revision may not help much beyond a point).

Respond in this exact format:
K: [a single integer between 2 and 6]
REASONING: [1-3 sentences explaining why, in plain language]
"""
    llm = get_llm()
    response = invoke_with_retry(llm, prompt)
    text = extract_text(response.content)

    k = 3  # safe default
    reasoning = text
    for line in text.splitlines():
        if line.strip().upper().startswith("K:"):
            try:
                k = int("".join(ch for ch in line.split(":", 1)[1] if ch.isdigit()))
                k = max(2, min(k, 6))
            except ValueError:
                pass
        if line.strip().upper().startswith("REASONING:"):
            reasoning = line.split(":", 1)[1].strip()

    return {"k": k, "reasoning": reasoning}


def assess_round(reviewer_feedback: str, disprover_result: dict) -> dict:
    """After each round: decide if Reviewer and Disprover are both 'satisfied'."""
    rev_satisfied = reviewer_satisfied(reviewer_feedback)
    disp_satisfied = disprover_result["verdict"] == "NOT_DISPROVED"

    return {
        "reviewer_satisfied": rev_satisfied,
        "disprover_satisfied": disp_satisfied,
        "both_satisfied": rev_satisfied and disp_satisfied
    }


class IterationController:
    """Tracks state across the full revision loop and decides when to stop."""

    def __init__(self, topic: str, num_sources: int):
        self.topic = topic
        estimate = estimate_starting_k(topic, num_sources)
        self.k = estimate["k"]
        self.k_reasoning = estimate["reasoning"]
        self.consecutive_satisfied_rounds = 0
        self.round_number = 0
        self.history = []
        self.extended_once = False

    def record_round(self, reviewer_feedback: str, disprover_result: dict):
        self.round_number += 1
        assessment = assess_round(reviewer_feedback, disprover_result)

        if assessment["both_satisfied"]:
            self.consecutive_satisfied_rounds += 1
        else:
            self.consecutive_satisfied_rounds = 0

        self.history.append({
            "round": self.round_number,
            **assessment
        })

        return assessment

    def should_stop(self) -> dict:
        if self.consecutive_satisfied_rounds >= 2:
            return {
                "stop": True,
                "reason": "Reviewer found no major flaws and Disprover returned NOT_DISPROVED for two consecutive rounds."
            }

        if self.round_number >= self.k:
            # Before giving up, allow ONE extension if we've never been satisfied at all
            # and there's still room under the hard cap. This prevents prematurely
            # cutting off a paper that's clearly still improving but was under-estimated.
            never_satisfied = all(not h["both_satisfied"] for h in self.history)
            if never_satisfied and not self.extended_once and self.k < MAX_K_HARD_CAP:
                old_k = self.k
                self.k = min(self.k + 2, MAX_K_HARD_CAP)
                self.extended_once = True
                return {
                    "stop": False,
                    "reason": f"Reached original estimate (k={old_k}) with no fully-satisfied round yet. Extending k to {self.k} (one-time extension, hard cap {MAX_K_HARD_CAP}) to allow more revision."
                }

            return {
                "stop": True,
                "reason": f"Reached the iteration limit (k={self.k}). {self.k_reasoning}"
            }

        return {
            "stop": False,
            "reason": f"Round {self.round_number}/{self.k} complete. Continuing — not yet satisfied for two consecutive rounds."
        }

    def explain(self) -> str:
        return (
            f"Starting k was set to {self.k if not self.extended_once else 'extended'} because: {self.k_reasoning}\n"
            f"Completed {self.round_number} round(s) so far.\n"
            f"History: {self.history}"
        )