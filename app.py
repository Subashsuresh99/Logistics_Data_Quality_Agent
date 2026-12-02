import streamlit as st
import pandas as pd
import plotly.express as px
from quality import demo, load, profile, propose, apply
st.set_page_config(page_title='Logistics DataGuard',layout='wide')
st.title('Logistics DataGuard | Quality control')
source=st.sidebar.radio('Dataset',['Synthetic test fixture','NYC TLC January 2024'])
@st.cache_data
def real_data(): return load()
try: df=demo() if source.startswith('Synthetic') else real_data()
except Exception as exc: st.error(f'Data loading failed: {exc}'); st.stop()
st.caption(source+' • NYC source uses first 10,000 rows, not a random sample. Rules are illustrative business policies.')
report=profile(df)
a,b,c=st.columns(3); a.metric('Input records',report['rows']); b.metric('Flagged records',report['flagged_rows']); c.metric('Input pass rate',f"{report['pass_rate']:.1%}")
st.plotly_chart(px.bar(pd.DataFrame(list(report['issues'].items()),columns=['Rule','Count']),x='Rule',y='Count',title='Rule violations (may overlap)'),use_container_width=True)
live=st.checkbox('Use live LLM (aggregate counts sent to OpenAI; requires API key)')
key=(source,live,report)
if st.button('Generate remediation plan'):
    st.session_state.pop('result',None)
    try: st.session_state.plan=propose(report,live); st.session_state.key=key
    except Exception as exc: st.session_state.pop('plan',None); st.error(f'Plan failed: {exc}')
if st.session_state.get('key')==key and 'plan' in st.session_state:
    plan=st.session_state.plan; st.json(plan)
    if st.checkbox('Approve quarantine and deduplication') and st.button('Apply approved plan'):
        st.session_state.result=apply(df,plan,True)
    if 'result' in st.session_state:
        clean,q=st.session_state.result; after=profile(clean)
        st.metric('Retained records',len(clean)); st.metric('Quarantined records',len(q))
        st.plotly_chart(px.bar(pd.DataFrame({'Stage':['Before','After'],'Pass rate':[report['pass_rate'],after['pass_rate']]}),x='Stage',y='Pass rate',range_y=[0,1]),use_container_width=True)
        st.caption('After rate is for retained rows only; quarantine is not a correction of underlying source values.')
        st.dataframe(q); st.download_button('Download quarantined rows',q.to_csv(index=False),'quarantine.csv'); st.download_button('Download retained rows',clean.to_csv(index=False),'clean.csv')
