import os
import tempfile

import streamlit as st
from dotenv import load_dotenv
from streamlit.errors import StreamlitSecretNotFoundError

load_dotenv()
try:
    cloud_api_key = st.secrets.get("GROQ_API_KEY")
    cloud_model = st.secrets.get("GROQ_MODEL")
except StreamlitSecretNotFoundError:
    cloud_api_key = None
    cloud_model = None

if cloud_api_key:
    os.environ.setdefault("GROQ_API_KEY", cloud_api_key)
if cloud_model:
    os.environ.setdefault("GROQ_MODEL", cloud_model)

agent = None
if os.getenv("GROQ_API_KEY"):
    from shopping_agent import agent

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------
st.set_page_config(page_title="AI Shopping Assistant", page_icon="🛒", layout="wide")

st.title("🛒 AI Shopping Assistant")
st.caption("Tell me what you want — I'll search, rate, and order the best match for you.")

if agent is None:
    st.warning("The app is running, but GROQ_API_KEY is missing.")
    st.markdown(
        "For local use, add your key to `.env`. For Streamlit Community Cloud, add "
        "`GROQ_API_KEY` under your app's Settings → Secrets. Never commit or share the key."
    )
    st.stop()

if "messages" not in st.session_state:
    st.session_state.messages = []


def get_agent_response(messages):
    try:
        result = agent.invoke({"messages": messages})
        return result["messages"][-1].content.replace("`", ""), None
    except Exception as exc:
        error_detail = str(exc)
        if "rate_limit_exceeded" in error_detail or "Error code: 429" in error_detail:
            return (
                "Groq's output-token rate limit was reached. The app now caps each response; "
                "please retry after the current quota window resets.",
                "Groq HTTP 429: output-token rate limit",
            )
        return (
            "I couldn't complete that request. Check that the configured Groq model is available "
            "and your API key has access, then try again.",
            error_detail,
        )

# ---------------------------------------------------------------------------
# Sidebar — shop by image
# ---------------------------------------------------------------------------
with st.sidebar:
    st.header("Shop by Image")
    st.caption("Upload a photo of a product and I'll find similar items in our store.")

    uploaded_file = st.file_uploader(
        "Upload product image", type=["jpg", "jpeg", "png", "webp"]
    )

    if uploaded_file:
        st.image(uploaded_file, width="stretch")

    if uploaded_file and st.button("Find similar products", width="stretch"):
        suffix = os.path.splitext(uploaded_file.name)[1] or ".jpg"
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(uploaded_file.getvalue())
            image_path = tmp.name

        prompt = f"I uploaded a product image. Please analyze it and find similar products in the store. Image path: {image_path}"
        st.session_state.messages.append({"role": "user", "content": prompt})
        st.session_state.pending_image = uploaded_file.name
        st.rerun()

# ---------------------------------------------------------------------------
# Render history — show a friendlier label for image-search messages
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        if msg.get("error_detail"):
            st.error(msg["content"])
            st.caption(msg["error_detail"])
        elif msg["role"] == "user" and msg["content"].startswith("I uploaded a product image"):
            filename = msg["content"].split("Image path:")[-1].strip()
            st.markdown(f"Searching by image: **{os.path.basename(filename)}**")
        else:
            st.markdown(msg["content"].replace("$", r"\$"))

# ---------------------------------------------------------------------------
# Run agent if there's an unprocessed message (image upload triggers this)
# ---------------------------------------------------------------------------
if (
    st.session_state.messages
    and st.session_state.messages[-1]["role"] == "user"
    and "pending_image" in st.session_state
):
    with st.chat_message("assistant"):
        with st.spinner("Analyzing image and searching…"):
            response, error_detail = get_agent_response(st.session_state.messages)
        if error_detail:
            st.error(response)
            st.caption(error_detail[:500])
        else:
            st.markdown(response.replace("$", r"\$"))

    assistant_message = {"role": "assistant", "content": response}
    if error_detail:
        assistant_message["error_detail"] = error_detail[:500]
    st.session_state.messages.append(assistant_message)
    del st.session_state.pending_image
    st.rerun()

# ---------------------------------------------------------------------------
# Text input
# ---------------------------------------------------------------------------
if prompt := st.chat_input("e.g. I want organic honey under $15 with 4+ rating"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Thinking…"):
            response, error_detail = get_agent_response(st.session_state.messages)
        if error_detail:
            st.error(response)
            st.caption(error_detail[:500])
        else:
            st.markdown(response.replace("$", r"\$"))

    assistant_message = {"role": "assistant", "content": response}
    if error_detail:
        assistant_message["error_detail"] = error_detail[:500]
    st.session_state.messages.append(assistant_message)
    st.rerun()
