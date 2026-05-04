import re


def extract_products(response_text: str) -> list[str]:
    """Extract product names from an LLM response.

    Looks for bold markdown patterns (**Product Name**) first,
    then falls back to numbered list items.
    Returns a deduplicated list preserving order.
    """
    if not response_text or response_text.startswith("ERROR"):
        return []

    products = []

    # Pattern 1: bold markdown — **Product Name** or **Product Name:**
    bold_matches = re.findall(r"\*\*([^*]+?)\*\*", response_text)
    for match in bold_matches:
        name = match.strip().rstrip(":")
        # Skip generic headings
        if len(name) > 3 and not name.startswith("Tip") and not name.startswith("Note"):
            products.append(name)

    # Pattern 2: numbered list — 1. Product Name or 1) Product Name
    if not products:
        numbered = re.findall(r"^\d+[\.\)]\s*(.+)", response_text, re.MULTILINE)
        for item in numbered:
            name = item.strip().rstrip(":")
            name = re.sub(r"\*\*", "", name)  # strip leftover bold markers
            if len(name) > 3:
                products.append(name)

    # Deduplicate while preserving order
    seen = set()
    unique = []
    for p in products:
        key = p.lower()
        if key not in seen:
            seen.add(key)
            unique.append(p)

    return unique
