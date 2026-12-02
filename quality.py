import pandas as pd
import sqlite3
import json
import os
from urllib.request import Request, urlopen

SOURCE = 'https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2024-01.parquet'
COLS = ['tpep_pickup_datetime','tpep_dropoff_datetime','trip_distance','PULocationID','DOLocationID','total_amount']
RULES = {'missing_required':'quarantine','invalid_distance':'quarantine','invalid_duration':'quarantine','invalid_zone':'quarantine','exact_duplicate':'deduplicate'}

def load(limit=10000):
    import pyarrow.parquet as pq
    import tempfile
    from urllib.request import urlretrieve
    with tempfile.TemporaryDirectory() as tmp:
        path = tmp+'/trips.parquet'
        urlretrieve(SOURCE,path)
        batches = pq.ParquetFile(path).iter_batches(batch_size=limit, columns=COLS)
        return next(batches).to_pandas().reset_index(drop=True)

def demo():
    # Synthetic fixture, explicitly not source data.
    return pd.DataFrame([['2024-01-01 10:00','2024-01-01 10:20',3,161,162,20],['2024-01-01 10:00','2024-01-01 10:20',3,161,162,20],['2024-01-01 11:00','2024-01-01 11:10',-2,161,162,15],['2024-01-01 12:00','2024-01-01 11:50',5,161,162,25],['2024-01-01 13:00','2024-01-01 13:15',4,999,162,18],['2024-01-01 14:00','2024-01-01 14:15',None,161,162,18],['2024-01-01 15:00','2024-01-01 15:10',2,161,162,12]],columns=COLS)

def inspect(df):
    if not set(COLS).issubset(df.columns): raise ValueError('Missing required columns')
    if not df.index.is_unique: raise ValueError('Index must be unique')
    start,end=[pd.to_datetime(df[c],errors='coerce') for c in COLS[:2]]
    distance=pd.to_numeric(df.trip_distance,errors='coerce')
    zones=[pd.to_numeric(df[c],errors='coerce') for c in COLS[3:5]]
    masks={'missing_required':df[COLS].isna().any(axis=1),'invalid_distance':~distance.between(0.001,500),'invalid_duration':~((end-start).dt.total_seconds()/60).between(0.001,1440),'invalid_zone':~(zones[0].isin(range(1,266)) & zones[1].isin(range(1,266))),'exact_duplicate':df[COLS].duplicated()}
    return pd.DataFrame(masks,index=df.index)

def profile(df):
    flags=inspect(df)
    return {'rows':len(df),'flagged_rows':int(flags.any(axis=1).sum()),'pass_rate':float((~flags.any(axis=1)).mean()) if len(df) else 0,'issues':{k:int(v) for k,v in flags.sum().items()}}

def propose(report, live=False):
    expected={k:v for k,v in RULES.items() if report['issues'][k]}
    if not live: return {'mode':'rule-based demo','actions':expected}
    payload={'model':os.environ.get('LLM_MODEL','gpt-4.1-mini'),'messages':[{'role':'system','content':'Return JSON object with an actions object mapping each reported nonzero issue to exactly one allowed action. Allowed: '+json.dumps(RULES)+'. No code or SQL.'},{'role':'user','content':json.dumps(report)}],'response_format':{'type':'json_object'}}
    req=Request('https://api.openai.com/v1/chat/completions',data=json.dumps(payload).encode(),headers={'Authorization':'Bearer '+os.environ['OPENAI_API_KEY'],'Content-Type':'application/json'})
    with urlopen(req,timeout=45) as res: result=json.load(res)
    actions=json.loads(result['choices'][0]['message']['content'])['actions']
    validate(report,actions)
    return {'mode':'live LLM','actions':actions}

def validate(report,actions):
    expected={k:v for k,v in RULES.items() if report['issues'][k]}
    if actions!=expected: raise ValueError('Rejected: plan differs from approved policy')

def apply(df, plan, approved=False):
    if not approved: raise PermissionError('Human approval required')
    validate(profile(df),plan['actions'])
    flags=inspect(df); bad=flags.any(axis=1)
    clean=df.loc[~bad].copy(); quarantine=df.loc[bad].join(flags.add_prefix('flag_'))
    return clean,quarantine

def persist(path,raw,clean,quarantine,plan):
    with sqlite3.connect(path) as con:
        for name,frame in [('raw_trips',raw),('clean_trips',clean),('quarantine',quarantine)]: frame.to_sql(name,con,if_exists='replace',index=False)
        pd.DataFrame([{'plan':json.dumps(plan),'before':json.dumps(profile(raw)),'after':json.dumps(profile(clean))}]).to_sql('audit',con,if_exists='append',index=False)
