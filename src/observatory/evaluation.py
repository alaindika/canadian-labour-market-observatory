"""Diagnostic retrieval benchmark using official definition-to-concept pairs.
Not a human-labelled employer-skills test or an independent semantic benchmark.
Candidate text is labels only: definitions never enter the search index.
"""
import hashlib,json
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from .core import normalize_text

SETTINGS={'word_labels':dict(analyzer='word',ngram_range=(1,2)),
          'character_labels':dict(analyzer='char_wb',ngram_range=(3,5))}

class ConceptSearch:
    def __init__(self,concepts,method='character_labels'):
        self.concepts=concepts.reset_index(drop=True)
        self.vectorizer=TfidfVectorizer(strip_accents='unicode',lowercase=True,**SETTINGS[method])
        labels=self.concepts.label_en.fillna('')+' '+self.concepts.label_fr.fillna('')
        self.matrix=self.vectorizer.fit_transform(labels)
    def search(self,text,k=3,min_score=0.10):
        if not str(text).strip():return []
        scores=cosine_similarity(self.vectorizer.transform([text]),self.matrix)[0]
        ranked=scores.argsort()[::-1][:k]
        return [dict(concept_id=self.concepts.iloc[i].concept_id,label_en=self.concepts.iloc[i].label_en,
                     label_fr=self.concepts.iloc[i].label_fr,score=float(scores[i])) for i in ranked if scores[i]>0 and scores[i]>=min_score]

def run_benchmark(concepts,output):
    skills=concepts[concepts.concept_id.str.startswith('F.')].reset_index(drop=True)
    rows=[]
    for method in SETTINGS:
        search=ConceptSearch(skills,method)
        for _,r in skills.iterrows():
            for lang in ('en','fr'):
                query=r['description_'+lang]
                ranked=search.search(query,k=len(skills),min_score=0.0)
                rank=next((i+1 for i,x in enumerate(ranked) if x['concept_id']==r.concept_id),None)
                rows.append({'method':method,'language':lang,'concept_id':r.concept_id,'query':query,
                             'top1_id':ranked[0]['concept_id'] if ranked else None,'rank':rank,'top_score':ranked[0]['score'] if ranked else 0.,
                             'input_sha256':hashlib.sha256(query.encode()).hexdigest()})
    d=pd.DataFrame(rows);d.to_csv(output/'retrieval_cases.csv',index=False)
    scores=[]
    for (method,lang),g in d.groupby(['method','language']):
        scores.append({'method':method,'language':lang,'n':len(g),'hit_at_1':float(g['rank'].le(1).mean()),
                       'hit_at_3':float(g['rank'].le(3).mean()),'mrr':float((1/g['rank']).fillna(0).mean())})
    result={'reference':'Official OaSIS 2025 definition-to-concept pairs; agent-prepared, not human-labelled',
            'candidate_text':'English + French labels only, 33 skill concepts',
            'limitations':['Not employer-text extraction accuracy','Not an independently human-adjudicated gold set',
                          'Single official pairing can penalize semantically similar alternatives',
                          'No tuned thresholds, no held-out generalization claim, no model inference'],
            'scores':scores}
    (output/'retrieval_metrics.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
    return result


def run_title_benchmark(postings,ratings,output):
    """Compare title-only retrieval with publisher NOC coding (silver labels).
    Stratify by provided NOC. No model training, no tuned test-set thresholds.
    All same-title duplicates kept out of the diagnostic sample.
    """
    import numpy as np
    profiles=ratings[['noc','occupation_en','occupation_fr']].drop_duplicates()
    labels=profiles.occupation_en+' '+profiles.occupation_fr
    en=postings[postings.source_language.eq('en') & postings.source_month.eq(postings.source_month.max())].drop_duplicates(['original_title','noc'])
    sample=pd.concat([g.sample(min(20,len(g)),random_state=42) for _,g in en.groupby('noc')]).sort_values(['noc','record_id'])
    records=[]
    for method,settings in SETTINGS.items():
        v=TfidfVectorizer(strip_accents='unicode',**settings)
        matrix=v.fit_transform(labels)
        sims=cosine_similarity(v.transform(sample.original_title.fillna('')),matrix)
        for idx,(_,row) in enumerate(sample.iterrows()):
            scores=pd.DataFrame({'noc':profiles.noc.to_numpy(),'score':sims[idx]}).groupby('noc').score.max().sort_values(ascending=False,kind='stable')
            rank=list(scores.index).index(row.noc)+1
            records.append({'method':method,'source_month':row.source_month,'record_id':row.record_id,'title':row.original_title,
                            'source_noc':row.noc,'predicted_noc':scores.index[0] if scores.iloc[0]>0 else None,
                            'reference_rank':rank,'top_score':float(scores.iloc[0]),'has_lexical_evidence':bool(scores.iloc[0]>0),
                            'split':'fixed diagnostic sample; not a held-out training benchmark'})
    d=pd.DataFrame(records);d.to_csv(output/'title_classification_cases.csv',index=False)
    scores=[]
    for (method,noc),g in d.groupby(['method','source_noc']):
        scores.append({'method':method,'source_noc':noc,'n':len(g),'agreement_at_1':float(g.predicted_noc.eq(g.source_noc).mean()),
                       'coverage':float(g.has_lexical_evidence.mean())})
    metrics={'sample_size':len(sample),'seed':42,'sampling':'up to 20 unique original-title/NOC pairs per selected NOC from latest English edition',
             'reference':'Publisher-provided NOC21 codes, silver labels; not independently verified',
             'candidate_text':'Official OaSIS occupational labels EN+FR only',
             'limitations':['Title-only retrieval misses duties','Publisher coding may be noisy','Not human gold accuracy','No generalization, deployment or extraction claim'],
             'scores':scores,'macro_agreement':{m:float(pd.DataFrame(scores).query('method==@m').agreement_at_1.mean()) for m in SETTINGS}}
    (output/'title_classification_metrics.json').write_text(json.dumps(metrics,ensure_ascii=False,indent=2))
    return metrics
