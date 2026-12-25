from backend.agents.generator import get_llm, extract_text, invoke_with_retry


def review_draft(draft: str) -> str:
    prompt = f"""You are a rigorous academic reviewer. Read the following research paper draft and identify concrete flaws.

For each flaw, classify it as either MAJOR or MINOR, then provide:
1. What the issue is (weak evidence, unclear writing, structural problem, missing citation, unsupported claim, etc.)
2. A specific fix — exactly what should change

Classification guide:
- MAJOR: factual inaccuracy, unsupported/overstated claims, missing evidence for a key argument, logical gaps, conflating distinct concepts (e.g. two different interventions), structural incoherence, orphaned or misattributed citations.
- MINOR: citation formatting style, informal in-text attribution, missing academic metadata (author/year/journal) on real sources, presence of a non-peer-reviewed source alongside peer-reviewed ones, truncated titles, prose style.

Be precise and actionable. Do not comment on the paper's core thesis or attempt to disprove its central claim — that is handled separately. Focus only on quality: clarity, evidence strength, structure, and citation accuracy.

CRITICAL RULE: You may only flag citation or formatting issues you can observe directly in the draft text (e.g. "this citation has no author," "this URL looks malformed," "this source appears twice"). Do NOT assert that a specific ID, DOI, PMC number, or URL is fake, broken, invalid, or "doesn't exist yet" based on your own assumptions about numbering ranges or indexing timelines — you cannot verify this and such claims are frequently wrong. Do NOT invent replacement citation IDs, DOIs, PMC numbers, or author names — you have no way to verify these and doing so risks introducing fabricated information into the paper. If you believe a citation needs stronger sourcing, say so and recommend seeking additional real sources, but do not supply a specific fabricated one or declare an existing one invalid without direct textual evidence (e.g. a URL that is visibly malformed, like missing a domain).

DRAFT:
{draft}

Respond with a numbered list of flaws (each labeled MAJOR or MINOR) and fixes. After the list, on its own final line, write exactly one of:
OVERALL: MAJOR_FLAWS_PRESENT
OVERALL: MINOR_ONLY
OVERALL: NO_FLAWS
"""
    llm = get_llm()
    response = invoke_with_retry(llm, prompt)
    return extract_text(response.content)


def reviewer_satisfied(review_text: str) -> bool:
    """Satisfied means no MAJOR flaws remain — minor formatting nitpicks don't block completion."""
    upper = review_text.upper()
    if "OVERALL: MAJOR_FLAWS_PRESENT" in upper:
        return False
    if "OVERALL: MINOR_ONLY" in upper or "OVERALL: NO_FLAWS" in upper:
        return True
    # Fallback if the model didn't follow the format: be conservative, assume not satisfied.
    return False