from backend.agents.generator import get_llm, extract_text, invoke_with_retry


def generate_notes(final_paper: str, sources: list) -> dict:
    source_list = "\n".join(f"- {s['title']} ({s['url']})" for s in sources)

    prompt = f"""You are producing a structured study-notes summary of a finished research paper for a reader who wants the key points without reading the full paper.

FINAL PAPER:
{final_paper}

Your task: produce a numbered list of points (aim for 6-10) that captures:
- What the paper argues (the core claim/thesis)
- How it argues it (key evidence, mechanisms, or structure of the argument)
- Key findings and their strength (note explicitly where evidence is strong vs. limited/preliminary)
- Major caveats, limitations, or hedges the paper itself raises

Each point should be a clear, standalone sentence or two — someone should be able to understand the paper's substance from these points alone, without needing to read the paper.

CRITICAL RULE: Only summarize what is actually stated in the paper above. Do not add outside facts, context, or opinions not present in the paper itself.

Respond with ONLY the numbered list of points, nothing else — no heading, no preamble.
"""
    llm = get_llm()
    response = invoke_with_retry(llm, prompt)
    summary_points = extract_text(response.content)

    return {
        "summary_points": summary_points,
        "bibliography": source_list
    }