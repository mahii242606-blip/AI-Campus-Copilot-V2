
import streamlit as st
from .pdf_generator import make_pdf

def render(run, key, model, lang):
    topic=st.text_input('Topic'); style=st.selectbox('Format',['Short notes','5-mark answer','10-mark answer','Summary','Flashcards'])
    if st.button('Generate notes') and topic.strip():
        result=run(f'Create {style} on {topic}, with definitions and examples.')
        if result: st.session_state.notes_result=result
    if st.session_state.notes_result:
        st.download_button('Download notes (Markdown)',st.session_state.notes_result,'study-notes.md')
        st.download_button('Download PDF notes',make_pdf(st.session_state.notes_result),'study-notes.pdf',mime='application/pdf')
