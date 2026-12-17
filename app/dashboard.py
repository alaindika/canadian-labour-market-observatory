"""Run: python -m streamlit run app/dashboard.py"""
from pathlib import Path
import json,sqlite3
import pandas as pd
import streamlit as st
from observatory.charts import activity_map,activity_trend,lfs_chart,skill_heatmap,replication_chart
from observatory.evaluation import ConceptSearch

ROOT=Path(__file__).resolve().parents[1]
st.set_page_config(page_title='Canadian Labour Market Evidence Observatory',page_icon='🍁',layout='wide')
st.markdown('<style>.block-container{padding-top:2rem}h1,h2,h3{color:#15334e}.stMetric{background:#f1f7f8;padding:12px;border-radius:8px}</style>',unsafe_allow_html=True)
st.caption('ALAIN DIKA · INDEPENDENT PORTFOLIO PROJECT · OFFICIAL OPEN DATA')
st.title('Canadian Labour Market Evidence Observatory')
st.write('Trace the source. Check the coverage. Separate observed postings from occupational profiles.')
lang=st.sidebar.selectbox('Skill labels / Libellés des compétences',['English','Français'])
code='fr' if lang=='Français' else 'en'
@st.cache_data
def load(name):
    with sqlite3.connect(ROOT/'data/processed/observatory.sqlite') as c:return pd.read_sql_query('SELECT * FROM '+name,c)
counts=pd.read_csv(ROOT/'data/processed/record_counts.csv',dtype={'noc':str})
coverage=load('coverage');lfs=load('lfs');ratings=load('ratings');concepts=load('concepts')
summary=json.loads((ROOT/'reports/build_summary.json').read_text())
a,b,c,d=st.columns(4)
a.metric('English-edition records',f'{summary["selected_english_records"]:,}')
b.metric('Source months',len(summary['months']))
c.metric('Bilingual concepts',summary['bilingual_concepts'])
d.metric('LFS latest month',summary['lfs_latest_month'])
st.info('Records are location snapshots, not unique vacancies. English/French editions are never added together. Skills below are official occupational ratings, not requirements extracted from job ads.')
tabs=st.tabs(['Observed activity / Activité','LFS context / Contexte EPA','Skills / Compétences','Quality & provenance / Qualité'])
with tabs[0]:
    month=st.select_slider('Source month',options=sorted(counts.source_month.unique()),value=max(counts.source_month))
    noc=st.multiselect('NOC 2021 scope',options=sorted(counts.noc.unique()),default=sorted(counts.noc.unique()))
    filtered=counts[counts.noc.isin(noc)]
    st.plotly_chart(activity_map(filtered,month),width='stretch')
    st.caption('Schematic tile positions, not geographic boundaries. Counts are not adjusted for provincial population. Unmatched locations remain in the underlying tables.')
    st.plotly_chart(activity_trend(coverage),width='stretch')
    st.caption('Source-mix chart uses the full selected occupation scope, independent of the map filter.')
    st.dataframe(filtered[filtered.source_month.eq(month)],hide_index=True)
    replication=pd.read_csv(ROOT/'reports/replication_monthly.csv')
    st.plotly_chart(replication_chart(replication),width='stretch')
    st.dataframe(replication[replication.source_language.eq('en')],hide_index=True)
    st.caption('Distinct signatures omit city; they are not unique job or vacancy counts. No advertiser identity is available.')
with tabs[1]:
    indicator=st.selectbox('Indicator',['Unemployment rate','Employment rate','Participation rate'])
    st.plotly_chart(lfs_chart(lfs,indicator),width='stretch')
    st.caption('Population fixed: age 15+, total gender, seasonally adjusted estimates. These are general labour-market indicators, not ICT employment statistics.')
    latest=lfs[lfs.indicator.eq(indicator)].sort_values('month').groupby('geography').tail(1)
    st.dataframe(latest[['month','geography','indicator','value','unit']],hide_index=True)
with tabs[2]:
    st.plotly_chart(skill_heatmap(ratings,code),width='stretch')
    query=st.text_input('Search skill labels / Chercher une compétence','critical thinking' if code=='en' else 'pensée critique')
    skills=concepts[concepts.concept_id.str.startswith('F.')]
    result=ConceptSearch(skills).search(query)
    if result:st.dataframe(pd.DataFrame(result),hide_index=True)
    else:st.warning('No lexical match above the fixed similarity threshold. Review manually.')
    st.caption('Character TF-IDF label search. Scores are lexical similarity, not calibrated confidence. No LLM or embeddings are used.')
    st.download_button('Download bilingual reference / Télécharger',concepts.to_csv(index=False).encode(),file_name='bilingual_concepts.csv')
with tabs[3]:
    st.dataframe(coverage,hide_index=True)
    metrics=json.loads((ROOT/'reports/retrieval_metrics.json').read_text())
    st.subheader('Title-to-occupation diagnostic: source-code agreement')
    title_metrics=json.loads((ROOT/'reports/title_classification_metrics.json').read_text())
    st.json(title_metrics['macro_agreement'])
    st.caption('Fixed stratified sample of real Job Bank titles; provided NOC codes are silver references, not independently human-verified labels.')
    st.subheader('Definition-to-label diagnostic')
    st.dataframe(pd.DataFrame(metrics['scores']),hide_index=True)
    st.warning('Official definitions supply reference concept IDs. This is not a human-labelled employer-text benchmark and does not measure extraction accuracy.')
    with st.expander('Source receipts and limitations'):
        st.json(json.loads((ROOT/'data/source_manifest.json').read_text()))
        st.write(metrics['limitations'])
    st.write('Source licences: Open Government Licence – Canada (Job Bank/OaSIS); Statistics Canada Open Licence (LFS). No endorsement implied.')
