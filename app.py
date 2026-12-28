
import streamlit as st
import fitz
from deep_translator import GoogleTranslator

st.set_page_config(
    page_title="BookVerse AI",
    page_icon="📚",
    layout="wide"
)

st.title("📚 BookVerse AI")
st.caption("Your personal multilingual book reader")

uploaded_file = st.file_uploader(
    "Upload your PDF book",
    type=["pdf"]
)

languages = {
    "Urdu": "ur",
    "English": "en",
    "Arabic": "ar",
    "Hindi": "hi",
    "Turkish": "tr",
    "Chinese": "zh-CN"
}

if uploaded_file:
    try:
        document = fitz.open(
            stream=uploaded_file.getvalue(),
            filetype="pdf"
        )

        st.success(
            f"PDF loaded: {len(document)} pages"
        )

        page_number = st.number_input(
            "Select page",
            min_value=1,
            max_value=len(document),
            value=1
        )

        text = document[int(page_number) - 1].get_text()

        st.subheader("Extracted text")

        st.text_area(
            "Book content",
            text,
            height=300
        )

        st.download_button(
            "Download extracted text",
            text,
            file_name="book_text.txt"
        )

        language = st.selectbox(
            "Choose translation language",
            list(languages.keys())
        )

        if st.button("Translate page"):
            with st.spinner("Translating..."):
                translated = GoogleTranslator(
                    source="auto",
                    target=languages[language]
                ).translate(text[:4500])

            st.subheader("Translated content")

            st.text_area(
                "Translation",
                translated,
                height=300
            )

            st.download_button(
                "Download translation",
                translated,
                file_name="translated_page.txt"
            )

    except Exception as error:
        st.error(f"Could not read PDF: {error}")

