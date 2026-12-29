
import streamlit as st
from google.genai import types

def render(run, key, model, lang):
    f=st.file_uploader('Academic image',type=['png','jpg','jpeg','webp']); q=st.text_input('What should AI explain?',value='Explain this diagram.')
    if f: st.image(f,width=400)
    if st.button('Analyze image'):
        if not f or f.size>8_000_000: st.warning('Upload an image under 8 MB.')
        else: run(q,types.Part.from_bytes(data=f.getvalue(),mime_type=f.type))
