
import streamlit as st
import fitz
import time
import argostranslate.package
import argostranslate.translate

st.set_page_config(page_title="BookVerse AI 2.1", page_icon="📚", layout="wide")

st.title("📚 BookVerse AI 2.1")
st.subheader("Your Multilingual Digital Library")

uploaded_file = st.file_uploader("Upload your PDF book", type=["pdf"])

languages = {
    "Urdu": "ur",
    "English": "en",
    "Arabic": "ar",
    "Hindi": "hi",
    "Turkish": "tr",
    "Chinese": "zh-CN"
}

def split_text(text, limit=1000):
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

if uploaded_file:
    try:
        document = fitz.open(
            stream=uploaded_file.getvalue(),
            filetype="pdf"
        )
        total_pages = len(document)
        st.success(f"PDF loaded successfully: {total_pages} pages")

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
    st.subheader("🌍 Book Translator")

    language = st.selectbox(
        "Select translation language",
        list(languages.keys())
    )

    
    start_page = st.number_input(
        "Starting page",
        min_value=1,
        max_value=total_pages,
        value=1,
        key="start_page"
    )

    end_page = st.number_input(
        "Ending page",
        min_value=int(start_page),
        max_value=total_pages,
        value=max(int(start_page), min(2, total_pages)),
        key="end_page"
    )


    if st.button("🌐 Translate Selected Pages"):
        st.session_state.pop("translated_book", None)

        selected_text = ""
        for number in range(int(start_page), int(end_page) + 1):
            selected_text += (
                f"\n\n--- PAGE {number} ---\n\n"
                + page_texts[number - 1]
            )

        if not selected_text.strip():
            st.warning("No extractable text in selected pages.")
        else:
            chunks = split_text(selected_text)
            translator = GoogleTranslator(
                source="auto",
                target=languages[language]
            )
            translated_parts = []
            progress = st.progress(0)
            status = st.empty()

            try:
                for index, chunk in enumerate(chunks):
                    status.write(
                        f"Translating section {index + 1} of {len(chunks)}..."
                    )
                    result = None

                    for attempt in range(3):
                        try:
                            result = translator.translate(chunk)
                            break
                        except Exception:
                            if attempt == 2:
                                raise
                            time.sleep(5 * (attempt + 1))

                    translated_parts.append(result)
                    progress.progress((index + 1) / len(chunks))
                    time.sleep(2)

                st.session_state["translated_book"] = (
                    "\n\n".join(translated_parts)
                )
                status.success("Translation completed!")

            except Exception as error:
                status.error("Translation failed.")
                st.warning(f"Translation service error: {error}")

    if "translated_book" in st.session_state:
        st.subheader("🌍 Translated Book")
        st.text_area(
            "Translated content",
            st.session_state["translated_book"],
            height=350
        )
        st.download_button(
            "📥 Download Translated Book",
            st.session_state["translated_book"],
            file_name="translated_book.txt",
            mime="text/plain"
        )
