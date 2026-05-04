from core.parser import extract_products


def score_response(response_text: str, product_name: str) -> dict:
    """Score a single LLM response for AEO visibility.

    Returns:
        {
            "mentioned": bool,
            "rank": int or None,
            "score": int (0-100),
            "competitors": list[str],
        }
    """
    if not response_text or response_text.startswith("ERROR"):
        return {
            "mentioned": False,
            "rank": None,
            "score": 0,
            "competitors": [],
            "error": response_text or "No response",
        }

    products = extract_products(response_text)
    product_lower = product_name.lower()

    # Check mention anywhere in the full text
    mentioned = product_lower in response_text.lower()

    # Find rank in extracted product list
    rank = None
    for i, p in enumerate(products, start=1):
        if product_lower in p.lower():
            rank = i
            break

    # Build competitor list (all products except the target)
    competitors = [p for p in products if product_lower not in p.lower()]

    # --- Scoring logic (0-100) ---
    score = 0

    if mentioned:
        score += 30  # base points for being mentioned at all

        if rank is not None:
            if rank == 1:
                score += 70  # top recommendation
            elif rank == 2:
                score += 55
            elif rank == 3:
                score += 40
            elif rank <= 5:
                score += 25
            else:
                score += 10
        else:
            # Mentioned in text but not in the ranked list
            score += 5

    # Cap at 100
    score = min(score, 100)

    return {
        "mentioned": mentioned,
        "rank": rank,
        "score": score,
        "competitors": competitors,
    }
