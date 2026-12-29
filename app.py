import streamlit as st
import fitz
import argostranslate.package
import argostranslate.translate

st.set_page_config(
    page_title="BookVerse AI 3.0",
    page_icon="📚",
    layout="wide"
)

st.title("📚 BookVerse AI 3.0")
st.subheader("Your Multilingual Digital Library")

uploaded_file = st.file_uploader(
    "Upload your PDF book",
    type=["pdf"]
)

BATCH_SIZE = 5


def split_text(text, limit=800):
    chunks = []

    while len(text) > limit:
        cut = text.rfind(" ", 0, limit)

        if cut == -1:
            cut = limit

        chunks.append(text[:cut])
        text = text[cut:].strip()

    if text:
        chunks.append(text)

    return chunks


@st.cache_resource(show_spinner=False)
def install_urdu_model():

    installed = argostranslate.package.get_installed_packages()

    for model in installed:
        if model.from_code == "en" and model.to_code == "ur":
            return True

    argostranslate.package.update_package_index()

    available = argostranslate.package.get_available_packages()

    matching = [
        model for model in available
        if model.from_code == "en"
        and model.to_code == "ur"
    ]

    if not matching:
        raise Exception(
            "English-to-Urdu model was not found."
        )

    model_path = matching[0].download()

    argostranslate.package.install_from_path(model_path)

    installed = argostranslate.package.get_installed_packages()

    for model in installed:
        if model.from_code == "en" and model.to_code == "ur":
            return True

    raise Exception("Urdu model installation could not be verified.")


def translate_pages(page_texts, start_page, end_page):

    selected_pages = []

    for page_number in range(start_page, end_page + 1):
        text = page_texts[page_number - 1]

        if text.strip():
            selected_pages.append((page_number, text))

    if not selected_pages:
        st.warning("No readable text found in these pages.")
        return

    # Prepare manageable page batches.
    batches = [
        selected_pages[i:i + BATCH_SIZE]
        for i in range(0, len(selected_pages), BATCH_SIZE)
    ]

    total_chunks = sum(
        len(split_text(text))
        for _, text in selected_pages
    )

    translated_parts = []
    completed_chunks = 0

    progress = st.progress(0)
    status = st.empty()

    try:
        with st.spinner("Checking English-to-Urdu translation model..."):
            install_urdu_model()

        for batch_number, batch in enumerate(batches, start=1):

            status.info(
                f"Processing batch {batch_number} of {len(batches)}..."
            )

            for page_number, page_text in batch:

                translated_parts.append(
                    f"\n\n--- PAGE {page_number} ---\n\n"
                )

                chunks = split_text(page_text)
                translated_page = []

                for chunk in chunks:

                    result = argostranslate.translate.translate(
                        chunk,
                        "en",
                        "ur"
                    )

                    translated_page.append(result)

                    completed_chunks += 1

                    progress.progress(
                        completed_chunks / total_chunks
                    )

                    status.write(
                        f"Batch {batch_number}/{len(batches)} | "
                        f"Page {page_number} | "
                        f"Section {completed_chunks}/{total_chunks}"
                    )

                translated_parts.append(
                    "\n\n".join(translated_page)
                )

        translated_text = "".join(translated_parts)

        st.session_state["translated_book"] = translated_text
        st.session_state["translated_filename"] = (
            f"urdu_translation_pages_{start_page}_to_{end_page}.txt"
        )

        progress.progress(1.0)

        status.success("Urdu translation completed successfully!")

    except Exception as error:
        st.error("Translation failed.")
        st.error(str(error))


if uploaded_file:

    try:
        document = fitz.open(
            stream=uploaded_file.getvalue(),
            filetype="pdf"
        )

        total_pages = len(document)

        st.success(
            f"PDF loaded successfully: {total_pages} pages"
        )

        page_texts = []

        for page in document:
            page_texts.append(page.get_text("text"))

        pages_with_text = sum(
            1 for page in page_texts if page.strip()
        )

        st.subheader("📊 Extraction Report")

        col1, col2 = st.columns(2)

        col1.metric("Total PDF pages", total_pages)
        col2.metric("Pages containing text", pages_with_text)

        complete_text = ""

        for number, content in enumerate(page_texts, start=1):
            complete_text += (
                f"\n\n--- PAGE {number} ---\n\n{content}"
            )

        st.subheader("📖 Read Your Book")

        selected_page = st.selectbox(
            "Choose a page to read",
            range(1, total_pages + 1)
        )

        st.text_area(
            f"Text from page {selected_page}",
            page_texts[selected_page - 1],
            height=350
        )

        st.download_button(
            "📥 Download Complete Extracted Book",
            complete_text,
            file_name="book_text.txt",
            mime="text/plain"
        )

    except Exception as error:
        st.error(f"PDF extraction error: {error}")
        st.stop()

    st.divider()

    st.subheader("🌍 BookVerse AI Translator 3.0")

    st.info("Translation language: English → Urdu")

    st.write(
        "Translate the entire book or choose specific pages."
    )

    col1, col2 = st.columns(2)

    with col1:
        start_page = st.number_input(
            "Starting page",
            min_value=1,
            max_value=total_pages,
            value=1,
            key="start_page"
        )

    with col2:
        end_page = st.number_input(
            "Ending page",
            min_value=1,
            max_value=total_pages,
            value=min(2, total_pages),
            key="end_page"
        )

    if end_page < start_page:
        st.warning(
            "Ending page must be greater than or equal to starting page."
        )

    else:

        if st.button(
            "📚 Translate Entire Book",
            use_container_width=True
        ):

            st.session_state.pop("translated_book", None)

            translate_pages(
                page_texts,
                1,
                total_pages
            )

        if st.button(
            "🌐 Translate Selected Pages",
            use_container_width=True
        ):

            st.session_state.pop("translated_book", None)

            translate_pages(
                page_texts,
                int(start_page),
                int(end_page)
            )

    if "translated_book" in st.session_state:

        st.divider()

        st.subheader("🌍 Urdu Translation")

        st.success("Your translation is ready!")

        st.text_area(
            "Translated content",
            st.session_state["translated_book"],
            height=400
        )

        st.download_button(
            "📥 Download Urdu Translation",
            st.session_state["translated_book"],
            file_name=st.session_state.get(
                "translated_filename",
                "urdu_translated_book.txt"
            ),
            mime="text/plain",
            use_container_width=True
        )
