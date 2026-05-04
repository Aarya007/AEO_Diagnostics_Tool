import streamlit as st
import pandas as pd
from concurrent.futures import ThreadPoolExecutor, as_completed

from agents.groq_agent import query_groq_llama, query_groq_mixtral
from core.scorer import score_response
from core.insights import generate_insight

# --- Page config ---
st.set_page_config(
    page_title="AEO Diagnostic Tool",
    page_icon="🔍",
    layout="centered",
)

# --- Header ---
st.title("AEO Diagnostic Tool")
st.caption("Analyze how your product appears in AI-generated answers across multiple LLMs.")

st.divider()

# --- Inputs ---
query = st.text_input("Search Query", placeholder="e.g. best magnesium supplement for seniors")
product = st.text_input("Your Product Name", placeholder="e.g. Nature Made Magnesium")

analyze = st.button("Analyze", type="primary", disabled=not (query and product))

# --- Analysis ---
if analyze:
    with st.spinner("Querying AI models..."):

        # Define agent tasks
        agents = {
            "LLaMA 3.3 70B": query_groq_llama,
            "Mixtral 8x7B": query_groq_mixtral,
        }

        # Run agents in parallel
        raw_responses = {}
        with ThreadPoolExecutor(max_workers=len(agents)) as pool:
            futures = {
                pool.submit(fn, query): name
                for name, fn in agents.items()
            }
            for future in as_completed(futures):
                model_name = futures[future]
                try:
                    raw_responses[model_name] = future.result()
                except Exception as e:
                    raw_responses[model_name] = f"ERROR: {str(e)}"

        # Score each response
        results = {}
        for model_name, response_text in raw_responses.items():
            results[model_name] = score_response(response_text, product)

        # Calculate final AEO score (average)
        scores = [r["score"] for r in results.values()]
        aeo_score = round(sum(scores) / len(scores)) if scores else 0

    st.divider()

    # --- AEO Score ---
    st.metric(label="AEO Score", value=f"{aeo_score} / 100")

    # --- Breakdown Table ---
    st.subheader("Model Breakdown")

    rows = []
    for model_name, r in results.items():
        error = r.get("error")
        rows.append({
            "Model": model_name,
            "Mentioned": "Yes" if r["mentioned"] else ("Error" if error else "No"),
            "Rank": r["rank"] if r["rank"] is not None else ("Error" if error else "—"),
            "Score": r["score"],
        })

    df = pd.DataFrame(rows)
    st.dataframe(df, use_container_width=True, hide_index=True)

    # --- Competitors ---
    all_competitors = []
    seen = set()
    for r in results.values():
        for c in r.get("competitors", []):
            key = c.lower()
            if key not in seen:
                seen.add(key)
                all_competitors.append(c)

    if all_competitors:
        st.subheader("Competitors Found")
        st.write(", ".join(all_competitors))

    # --- Insight ---
    insight = generate_insight(aeo_score, list(results.values()), product)
    st.subheader("Insight")
    st.info(insight)

    # --- Improvement Suggestions ---
    with st.expander("💡 How to Improve Your AEO Score"):
        mentioned_count = sum(1 for r in results.values() if r.get("mentioned"))
        ranks = [r["rank"] for r in results.values() if r["rank"] is not None]
        top3_count = sum(1 for rk in ranks if rk <= 3)

        priority = []

        if mentioned_count == 0:
            priority = [
                "Create dedicated product pages with clear, descriptive titles that match how users search",
                "Get your product listed and reviewed on authoritative sites like Forbes, Healthline, Wirecutter",
                "Build structured FAQ content around the exact queries your customers use",
            ]
        elif not ranks or all(rk > 3 for rk in ranks):
            priority = [
                "Your product appears but isn't dominant — push for top-3 rankings on review sites",
                "Add more specific product attributes to your content (ingredients, certifications, use cases)",
                "Increase brand mentions across blogs, Reddit threads, and Q&A sites like Quora",
            ]
        elif 0 < top3_count < len(results):
            priority = [
                "Inconsistent across models — standardize your product description and key claims everywhere",
                "Focus on the weakest model: create content that matches that model's recommendation style",
                "Build more backlinks from health/wellness/niche-specific authoritative domains",
            ]

        if priority:
            st.markdown("**Priority Actions**")
            for tip in priority:
                st.markdown(f"- {tip}")
            st.markdown("")

        st.markdown("**Universal Best Practices**")
        st.markdown("- Keep your product name consistent across all platforms — variations confuse AI models")
        st.markdown("- Encourage verified customer reviews on Amazon, Google, and niche marketplaces")
        st.markdown("- Update your content regularly — AI models favor recently cited and updated sources")

    # --- Raw Responses (collapsed) ---
    with st.expander("Raw LLM Responses"):
        for model_name, response_text in raw_responses.items():
            st.markdown(f"**{model_name}**")
            st.text(response_text[:2000])
            st.divider()
