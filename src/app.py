import sys
import streamlit as st
from loader import load_data
from agent import create_agent

st.set_page_config(page_title="Chat over tabular data", layout="centered")
st.title("Chat over tabular data")

# Check once whether groq is importable in this Python (Streamlit often uses a different one)
try:
    import groq
    _groq_available = True
except ModuleNotFoundError:
    _groq_available = False


@st.cache_resource
def get_agent():
    try:
        clients_df, invoices_df, line_items_df = load_data()
        return create_agent(clients_df, invoices_df, line_items_df)
    except Exception:
        return None

agent = get_agent()
if agent is None:
    st.info("Agent not created (e.g. missing GROQ_API_KEY). Questions will show a stub response.")

question = st.text_input("Ask a question about the data", placeholder="e.g. Who are the clients in France?")
if question:
    with st.spinner("Thinking..."):
        if agent is None:
            answer = (
                "[Stub: no LLM configured]\n\n"
                "Ask a question and the agent would answer using the loaded tables (Clients, Invoices, InvoiceLineItems). "
                "Set GROQ_API_KEY to use the real model."
            )
        else:
            try:
                result = agent.invoke({"input": question})
                answer = result.get("output", str(result))
            except Exception as e:
                import traceback
                traceback.print_exc()
                answer = (
                    "The agent could not complete the request. Set GROQ_API_KEY and check your connection.\n\n"
                    f"Error: {e}"
                )
    st.text_area("Response", value=answer, height=200, disabled=True)
