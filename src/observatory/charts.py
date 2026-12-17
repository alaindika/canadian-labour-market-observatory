"""Shared Plotly figures for Streamlit and standalone HTML."""
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

TEAL='#087f8c';NAVY='#15334e'
CENTROIDS={'Alberta':(54.0,-115.0),'British Columbia':(54.0,-125.0),'Manitoba':(55.0,-98.0),'New Brunswick':(46.5,-66.5),'Newfoundland and Labrador':(53.0,-58.0),'Northwest Territories':(64.0,-120.0),'Nova Scotia':(45.0,-63.0),'Nunavut':(68.0,-95.0),'Ontario':(50.0,-85.0),'Prince Edward Island':(46.3,-63.3),'Quebec':(53.0,-71.0),'Saskatchewan':(54.0,-106.0),'Yukon':(64.0,-135.0)}

def style(fig,title):
    fig.update_layout(title=dict(text=title,font=dict(size=18,color=NAVY)),template='plotly_white',font=dict(family='Arial',size=12,color=NAVY),margin=dict(l=30,r=20,t=65,b=40),paper_bgcolor='white',colorway=[TEAL,'#c66b30','#5476a1'])
    return fig

def activity_map(counts,month):
    # A schematic province tile map works offline; tile positions are design coordinates.
    tiles={'Yukon':(0,3,'YT'),'Northwest Territories':(1,3,'NT'),'Nunavut':(2,3,'NU'),
           'British Columbia':(0,2,'BC'),'Alberta':(1,2,'AB'),'Saskatchewan':(2,2,'SK'),
           'Manitoba':(3,2,'MB'),'Ontario':(4,2,'ON'),'Quebec':(5,2,'QC'),
           'Newfoundland and Labrador':(6,3,'NL'),'New Brunswick':(5,1,'NB'),
           'Prince Edward Island':(6,1,'PE'),'Nova Scotia':(7,1,'NS')}
    sums=counts[counts.source_month.eq(month)].groupby('province').records.sum()
    d=pd.DataFrame([dict(province=p,x=v[0],y=v[1],abbr=v[2],records=int(sums.get(p,0))) for p,v in tiles.items()])
    fig=go.Figure(go.Scatter(x=d.x,y=d.y,mode='markers+text',text=[f'{a}<br>{n:,}' for a,n in zip(d.abbr,d.records)],
         textfont=dict(color='#102d40',size=12),customdata=d[['province','records']],hovertemplate='%{customdata[0]}<br>%{customdata[1]:,} records<extra></extra>',
         marker=dict(symbol='square',size=64,color=d.records,colorscale=['#edf7f7','#24b0ab'],showscale=True,colorbar=dict(title='Records'),line=dict(color='white',width=3))))
    fig.update_xaxes(visible=False,range=[-0.7,7.7]);fig.update_yaxes(visible=False,range=[0.4,3.7]);fig.update_layout(height=340)
    return style(fig,f'Province tile map | {month} | English-edition records')

def activity_trend(coverage):
    d=coverage[coverage.source_language.eq('en')].sort_values('source_month').copy()
    d=d.melt(id_vars='source_month',value_vars=['direct_records','external_records'],var_name='source',value_name='records')
    f=px.bar(d,x='source_month',y='records',color='source',barmode='stack',labels={'source_month':'Source month','records':'Location-snapshot records','source':'Source'})
    f.update_xaxes(type='category')
    return style(f,'Source mix, not a national vacancy estimate')

def lfs_chart(lfs,indicator='Unemployment rate'):
    d=lfs[lfs.indicator.eq(indicator)].copy()
    fig=px.line(d,x='month',y='value',color='geography',labels={'value':'Percent','month':'Reference month','geography':'Geography'})
    fig.update_layout(hovermode='x unified')
    return style(fig,f'{indicator} | seasonally adjusted | age 15+')

def skill_heatmap(ratings,language='en'):
    r=ratings.copy();r['occupation']=r['occupation_'+language];r['skill']=r['label_'+language]
    d=r.pivot(index='occupation',columns='skill',values='rating')
    # Keep the concepts most useful for digital work; these are taxonomy ratings.
    ids=['F.01.c.02','F.01.c.01','F.02.a.01','F.02.b.01','F.02.b.03','F.02.b.05','F.03.a.10','F.04.b.05']
    selected=r[r.concept_id.isin(ids)].drop_duplicates('concept_id')['skill'].tolist()
    d=d.reindex(columns=selected)
    f=px.imshow(d,zmin=0,zmax=5,color_continuous_scale=['#eff8f8','#087f8c'],aspect='auto',labels={'color':'Level (0-5)'})
    f.update_layout(height=max(600,len(d)*30),coloraxis_colorbar=dict(title='Level'))
    style(f,'OaSIS occupational skill levels | not employer demand')
    f.update_xaxes(automargin=True,tickangle=-35)
    f.update_yaxes(automargin=True)
    f.update_layout(margin=dict(l=260,r=30,t=70,b=150))
    return f


def replication_chart(monthly):
    d=monthly[monthly.source_language.eq('en')].sort_values('source_month')
    d=d.melt(id_vars='source_month',value_vars=['records','distinct_signatures'],var_name='measure',value_name='count')
    d['measure']=d.measure.replace({'records':'Location-snapshot records','distinct_signatures':'Distinct defined signatures'})
    fig=px.bar(d,x='source_month',y='count',color='measure',barmode='group',labels={'source_month':'Source month','count':'Count (different measurement units)','measure':''})
    fig.update_xaxes(type='category')
    return style(fig,'Record counts versus defined signatures | English edition')
