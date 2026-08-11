import streamlit as st

from rag import process_pdf, ask_question


# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="MedReport AI",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =========================================================
# CUSTOM CSS
# =========================================================

st.markdown(
    """
<style>

    /* Main title */
    .main-title {
        font-size: 42px;
        font-weight: 700;
        margin-bottom: 5px;
    }

    /* Subtitle */
    .main-subtitle {
        font-size: 17px;
        opacity: 0.65;
        margin-bottom: 30px;
    }

    /* Section headings */
    .section-heading {
        font-size: 22px;
        font-weight: 650;
        margin-top: 25px;
        margin-bottom: 15px;
    }

    /* Source box */
    .source-box {
        padding: 10px 14px;
        margin-bottom: 8px;
        border-radius: 8px;
        border-left: 4px solid #7c83fd;
        background-color: rgba(128, 128, 128, 0.08);
    }

    /* Buttons */
    .stButton > button {
        border-radius: 10px;
        min-height: 44px;
    }

</style>
""",
    unsafe_allow_html=True
)


# =========================================================
# SESSION STATE
# =========================================================

if "retriever" not in st.session_state:
    st.session_state.retriever = None

if "file_name" not in st.session_state:
    st.session_state.file_name = None

if "page_count" not in st.session_state:
    st.session_state.page_count = 0

if "chunk_count" not in st.session_state:
    st.session_state.chunk_count = 0

if "messages" not in st.session_state:
    st.session_state.messages = []

if "selected_question" not in st.session_state:
    st.session_state.selected_question = None


# =========================================================
# SIDEBAR
# =========================================================

with st.sidebar:

    st.title("📄 Upload Report")

    st.caption(
        "Upload a medical report in PDF format."
    )

    uploaded_file = st.file_uploader(
        "Upload a medical report",
        type=["pdf"],
        label_visibility="collapsed"
    )

    st.divider()

    st.subheader("📋 Supported Documents")

    st.markdown(
        """
        🩸 **Blood test reports**

        🧪 **Laboratory reports**

        🫀 **Health checkup reports**

        🧬 **Diagnostic reports**

        📄 **Medical PDFs**
        """
    )

    # -----------------------------------------------------
    # Current Report
    # -----------------------------------------------------

    if st.session_state.retriever is not None:

        st.divider()

        st.subheader("📌 Current Report")

        st.caption(
            st.session_state.file_name
        )

        if st.button(
            "🗑️ Remove Report",
            use_container_width=True
        ):

            st.session_state.retriever = None
            st.session_state.file_name = None
            st.session_state.page_count = 0
            st.session_state.chunk_count = 0
            st.session_state.messages = []
            st.session_state.selected_question = None

            st.rerun()


# =========================================================
# HEADER
# =========================================================

st.title("🏥 MedReport AI")

st.markdown(
    """
    <div class="main-subtitle">
        Understand your medical reports using
        Retrieval-Augmented Generation (RAG).
        Ask questions and explore information from
        your uploaded report.
    </div>
    """,
    unsafe_allow_html=True
)


# =========================================================
# PROCESS PDF
# =========================================================

if uploaded_file is not None:

    # Only process a new file
    if st.session_state.file_name != uploaded_file.name:

        with st.spinner(
            "🔄 Processing your medical report..."
        ):

            try:

                retriever, page_count, chunk_count = (
                    process_pdf(uploaded_file)
                )

                st.session_state.retriever = retriever

                st.session_state.file_name = (
                    uploaded_file.name
                )

                st.session_state.page_count = (
                    page_count
                )

                st.session_state.chunk_count = (
                    chunk_count
                )

                st.session_state.messages = []

                st.session_state.selected_question = None

                st.success(
                    "✅ Report processed successfully!"
                )

            except Exception as e:

                st.error(
                    f"❌ Error processing report: {str(e)}"
                )


# =========================================================
# NO REPORT SCREEN
# =========================================================

if st.session_state.retriever is None:

    st.markdown("")

    st.markdown(
        "<br>",
        unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns([1, 2, 1])

    with col2:

        st.markdown(
            """
            <div style="text-align:center;">
                <div style="font-size:55px;">
                    📄
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.subheader(
            "Upload a medical report",
            anchor=False
        )

        st.caption(
            "Upload a PDF from the sidebar to start "
            "asking questions."
        )


# =========================================================
# REPORT INFORMATION
# =========================================================

if st.session_state.retriever is not None:

    st.markdown(
        '<div class="section-heading">📄 Report Information</div>',
        unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            label="Document",
            value=st.session_state.file_name
        )

    with col2:

        st.metric(
            label="Pages",
            value=st.session_state.page_count
        )

    with col3:

        st.metric(
            label="Text Chunks",
            value=st.session_state.chunk_count
        )


# =========================================================
# SUGGESTED QUESTIONS
# =========================================================

if st.session_state.retriever is not None:

    st.markdown(
        '<div class="section-heading">💡 Try asking</div>',
        unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns(3)

    with col1:

        if st.button(
            "📋 Summarize Report",
            use_container_width=True
        ):

            st.session_state.selected_question = (
                "Summarize this report"
            )

            st.rerun()

    with col2:

        if st.button(
            "📊 Important Results",
            use_container_width=True
        ):

            st.session_state.selected_question = (
                "What are the important test results?"
            )

            st.rerun()

    with col3:

        if st.button(
            "🚦 Check Reference Ranges",
            use_container_width=True
        ):

            st.session_state.selected_question = (
                "Which values are outside the reported reference range?"
            )

            st.rerun()


# =========================================================
# CHAT HISTORY
# =========================================================

for message in st.session_state.messages:

    with st.chat_message(
        message["role"]
    ):

        st.markdown(
            message["content"]
        )

        # -------------------------------------------------
        # SOURCES
        # -------------------------------------------------

        if (
            message["role"] == "assistant"
            and "sources" in message
        ):

            sources = message["sources"]

            if sources:

                with st.expander(
                    "📚 View Sources"
                ):

                    displayed_sources = set()

                    for document in sources:

                        page = document.metadata.get(
                            "page",
                            "Unknown"
                        )

                        if isinstance(page, int):
                            page += 1

                        source = document.metadata.get(
                            "source",
                            "Uploaded report"
                        )

                        source_key = (
                            source,
                            page
                        )

                        if source_key in displayed_sources:
                            continue

                        displayed_sources.add(
                            source_key
                        )

                        st.markdown(
                            f"""
                            <div class="source-box">
                                📄 <b>Page {page}</b>
                                <br>
                                <small>{source}</small>
                            </div>
                            """,
                            unsafe_allow_html=True
                        )


# =========================================================
# CHAT INPUT
# =========================================================

question = st.chat_input(
    "Ask something about your medical report..."
)


# =========================================================
# HANDLE SUGGESTED QUESTION
# =========================================================

if st.session_state.selected_question:

    question = st.session_state.selected_question

    st.session_state.selected_question = None


# =========================================================
# ASK QUESTION
# =========================================================

if question:

    # -----------------------------------------------------
    # No report
    # -----------------------------------------------------

    if st.session_state.retriever is None:

        st.warning(
            "⚠️ Please upload a medical report first."
        )

    # -----------------------------------------------------
    # Report available
    # -----------------------------------------------------

    else:

        # User message
        with st.chat_message("user"):

            st.markdown(question)

        st.session_state.messages.append(
            {
                "role": "user",
                "content": question
            }
        )

        # Assistant message
        with st.chat_message("assistant"):

            with st.spinner(
                "🔎 Searching your report..."
            ):

                try:

                    answer, sources = ask_question(
                        question,
                        st.session_state.retriever
                    )

                    # Display answer
                    st.markdown(answer)

                    # -------------------------------------
                    # Sources
                    # -------------------------------------

                    if sources:

                        with st.expander(
                            "📚 View Sources"
                        ):

                            displayed_sources = set()

                            for document in sources:

                                page = document.metadata.get(
                                    "page",
                                    "Unknown"
                                )

                                if isinstance(page, int):
                                    page += 1

                                source = document.metadata.get(
                                    "source",
                                    "Uploaded report"
                                )

                                source_key = (
                                    source,
                                    page
                                )

                                if source_key in displayed_sources:
                                    continue

                                displayed_sources.add(
                                    source_key
                                )

                                st.markdown(
                                    f"""
                                    <div class="source-box">
                                        📄 <b>Page {page}</b>
                                        <br>
                                        <small>{source}</small>
                                    </div>
                                    """,
                                    unsafe_allow_html=True
                                )

                    # Save response
                    st.session_state.messages.append(
                        {
                            "role": "assistant",
                            "content": answer,
                            "sources": sources
                        }
                    )

                except Exception as e:

                    error_message = (
                        f"❌ Something went wrong: {str(e)}"
                    )

                    st.error(
                        error_message
                    )

                    st.session_state.messages.append(
                        {
                            "role": "assistant",
                            "content": error_message,
                            "sources": []
                        }
                    )