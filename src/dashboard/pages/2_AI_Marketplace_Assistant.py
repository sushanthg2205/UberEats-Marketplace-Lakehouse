import streamlit as st

from src.dashboard.assistant import ask_marketplace_assistant
from src.dashboard.connection import query_dataframe

st.set_page_config(
    page_title="AI Marketplace Assistant",
    page_icon="🤖",
    layout="wide",
)

st.title("🤖 AI Marketplace Assistant")
st.caption(
    "Ask natural-language questions about marketplace performance, "
    "restaurants, customers, cuisine, payments and deliveries."
)

st.info(
    "The assistant retrieves evidence from Databricks Gold tables. "
    "Rankings use deterministic SQL, while other answers use Databricks AI."
)

if "assistant_history" not in st.session_state:
    st.session_state.assistant_history = []

with st.form("marketplace_question_form"):
    question = st.text_input(
        "Ask your marketplace question",
        placeholder="Example: Which restaurants generate the highest revenue?",
    )

    submitted = st.form_submit_button(
        "Ask AI Assistant",
        type="primary",
    )

if submitted:
    if not question.strip():
        st.warning("Please enter a question.")
    else:
        with st.spinner("Analyzing marketplace data..."):
            try:
                result = ask_marketplace_assistant(question)

                st.session_state.assistant_history.insert(0, result)

                st.success("Analysis completed successfully.")

                st.subheader("AI Answer")
                st.markdown(result["answer"])

                col1, col2, col3 = st.columns(3)

                col1.metric("Records Analyzed", result["records_analyzed"])
                col2.metric("Detected Intent", result["intent"])
                col3.metric("Execution Status", result["status"])

                st.caption(f"Source: main.uber_eats.{result['source_table']}")
                st.caption(f"Execution ID: {result['execution_id']}")
                st.caption(f"Answer method: {result['ai_model']}")

            except Exception as error:
                st.error(f"Assistant error: {error}")

st.divider()

st.subheader("Recent Assistant Questions")

try:
    audit = query_dataframe("""
        SELECT
            question,
            intent,
            status,
            records_analyzed,
            ai_model,
            executed_at
        FROM agent_query_log
        ORDER BY executed_at DESC
        LIMIT 20
    """)

    if not audit.empty:
        st.dataframe(audit, use_container_width=True, hide_index=True)
    else:
        st.info("No assistant queries have been logged yet.")

except Exception as error:
    st.warning(f"Could not load query history: {error}")

st.divider()

st.subheader("Example Questions")

examples = [
    "Show me the overall marketplace performance",
    "Which restaurants generate the highest revenue?",
    "Show me the top 5 restaurants",
    "Compare cuisine performance",
    "Show customer segments",
    "Summarize payment performance",
    "Analyze delivery times",
    "Show daily sales trends",
]

for example in examples:
    st.markdown(f"- {example}")
