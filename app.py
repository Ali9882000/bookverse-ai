
import streamlit as st
import fitz
import time
import argostranslate.package
import argostranslate.translate

st.set_page_config(
    page_title="BookVerse AI 2.2",
    page_icon="📚",
    layout="wide"
)

st.title("📚 BookVerse AI 2.2")
st.subheader("Your Multilingual Digital Library")

uploaded_file = st.file_uploader(
    "Upload your PDF book",
    type=["pdf"]
)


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

    st.subheader("🌍 Argos Book Translator")

    st.info("Current test language: English → Urdu")

    start_page = st.number_input(
        "Starting page",
        min_value=1,
        max_value=total_pages,
        value=1
    )

    end_page = st.number_input(
        "Ending page",
        min_value=1,
        max_value=total_pages,
        value=min(2, total_pages)
    )

    if end_page < start_page:
        st.warning("Ending page must be greater than or equal to starting page.")

    elif st.button("🌐 Translate Selected Pages"):

        st.session_state.pop("translated_book", None)

        selected_text = ""

        for number in range(
            int(start_page),
            int(end_page) + 1
        ):
            selected_text += (
                f"\n\n--- PAGE {number} ---\n\n"
                + page_texts[number - 1]
            )

        if not selected_text.strip():

            st.warning("No text found in selected pages.")

        else:

            try:
                with st.spinner(
                    "Checking and installing English-to-Urdu model..."
                ):
                    install_urdu_model()

                chunks = split_text(selected_text)

                translated_parts = []

                progress = st.progress(0)
                status = st.empty()

                for index, chunk in enumerate(chunks):

                    status.write(
                        f"Translating section {index + 1} "
                        f"of {len(chunks)}..."
                    )

                    result = argostranslate.translate.translate(
                        chunk,
                        "en",
                        "ur"
                    )

                    translated_parts.append(result)

                    progress.progress(
                        (index + 1) / len(chunks)
                    )

                translated_text = "\n\n".join(
                    translated_parts
                )

                st.session_state["translated_book"] = translated_text

                status.success("Urdu translation completed!")

            except Exception as error:

                st.error("Argos translation failed.")

                st.exception(error)

    if "translated_book" in st.session_state:

        st.subheader("🌍 Urdu Translation")

        st.text_area(
            "Translated content",
            st.session_state["translated_book"],
            height=350
        )

        st.download_button(
            "📥 Download Urdu Translation",
            st.session_state["translated_book"],
            file_name="urdu_translated_book.txt",
            mime="text/plain"
        )


