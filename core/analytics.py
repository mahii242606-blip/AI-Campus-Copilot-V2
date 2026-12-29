
import streamlit as st
import pandas as pd
import plotly.express as px

def render(run, key, model, lang):
    st.subheader('Learning analytics • current session')
    scores=st.session_state.scores
    a,b,c=st.columns(3); a.metric('AI responses',st.session_state.count); b.metric('Quiz attempts',len(scores)); c.metric('Average quiz score',f"{100*sum(x['Score'] for x in scores)/sum(x['Total'] for x in scores):.0f}%" if scores else '—')
    if scores:
        df=pd.DataFrame(scores); df['Accuracy (%)']=100*df.Score/df.Total
        st.plotly_chart(px.line(df,x='Attempt',y='Accuracy (%)',markers=True,range_y=[0,100],template='plotly_dark'),use_container_width=True)
        st.dataframe(df,use_container_width=True); st.download_button('Export quiz analytics',df.to_csv(index=False),'quiz-analytics.csv')
    if st.session_state.history:
        counts=pd.Series([x[0] for x in st.session_state.history]).value_counts().rename_axis('Module').reset_index(name='Responses')
        st.plotly_chart(px.bar(counts,x='Module',y='Responses',template='plotly_dark'),use_container_width=True)
    if not scores and not st.session_state.history: st.info('Complete a quiz or ask AI to populate analytics.')
