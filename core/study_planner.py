
import streamlit as st

def render(run, key, model, lang):
    subjects=st.text_area('Subjects and priorities'); days=st.slider('Days',1,14,7); hours=st.slider('Hours per day',1,8,2)
    if st.button('Create plan') and subjects.strip():
        result=run(f'Create a {days}-day study timetable for {subjects}, maximum {hours} hours daily, including revision and practice. Use a Markdown table.')
        if result: st.download_button('Download plan',result,'study-plan.md')
