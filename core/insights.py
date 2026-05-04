def generate_insight(aeo_score: int, results: list[dict], product_name: str) -> str:
    """Generate a human-readable insight from the AEO analysis.

    Args:
        aeo_score: The final averaged AEO score (0-100).
        results: List of per-model result dicts from scorer.
        product_name: The target product name.

    Returns:
        A short insight string.
    """
    mentioned_count = sum(1 for r in results if r.get("mentioned"))
    total_models = len(results)

    # Collect all unique competitors across models
    all_competitors = []
    seen = set()
    for r in results:
        for c in r.get("competitors", []):
            key = c.lower()
            if key not in seen:
                seen.add(key)
                all_competitors.append(c)

    # Build insight
    if aeo_score >= 80:
        verdict = (
            f'"{product_name}" has strong AEO visibility. '
            f"It was mentioned by {mentioned_count}/{total_models} models "
            f"and ranked highly in AI-generated recommendations."
        )
    elif aeo_score >= 50:
        verdict = (
            f'"{product_name}" has moderate AEO visibility. '
            f"It appeared in {mentioned_count}/{total_models} model responses "
            f"but may not be the top recommendation. "
            f"Consider improving brand authority and structured content."
        )
    elif aeo_score > 0:
        verdict = (
            f'"{product_name}" has weak AEO visibility. '
            f"It was mentioned by {mentioned_count}/{total_models} models "
            f"but ranked low or was not in the top recommendations. "
            f"Focus on building more authoritative, AI-friendly content."
        )
    else:
        verdict = (
            f'"{product_name}" was not found in any AI-generated response. '
            f"This means answer engines are not recommending your product. "
            f"You need to significantly improve your digital presence, "
            f"structured data, and content strategy."
        )

    if all_competitors:
        top = all_competitors[:5]
        verdict += f"\n\nTop competitors appearing in AI responses: {', '.join(top)}."

    return verdict
