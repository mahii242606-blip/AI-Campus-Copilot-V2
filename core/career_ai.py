
import streamlit as st

def render(run, key, model, lang):
    st.subheader('Career and placement preparation')
    role=st.text_input('Target role',value='AI / ML Engineer')
    mode=st.selectbox('Preparation mode',['Technical interview','HR interview','Skill gap roadmap','Mock interview questions','Resume guidance'])
    level=st.selectbox('Level',['Beginner','Intermediate','Advanced'])
    skills=st.text_area('Skills or topics (optional; no personal information)')
    if st.button('Generate career guidance') and role.strip():
        run(f'Provide {mode} for a {level} student targeting {role}. Topics: {skills}. Include practical examples and actionable next steps. Do not invent job openings.')
