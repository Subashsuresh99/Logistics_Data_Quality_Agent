import pytest
from quality import demo,profile,propose,apply,validate,persist
import sqlite3

def test_fixture():
    d=demo(); r=profile(d); assert r['rows']==7 and r['flagged_rows']==5
    c,q=apply(d,propose(r),True); assert len(c)==2 and len(q)==5 and profile(c)['flagged_rows']==0

def test_approval():
    d=demo()
    with pytest.raises(PermissionError): apply(d,propose(profile(d)))

def test_reject():
    with pytest.raises(ValueError): validate(profile(demo()),{'invalid_distance':'invent_value'})

def test_sql(tmp_path):
    d=demo(); p=propose(profile(d)); c,q=apply(d,p,True); path=tmp_path/'audit.db'; persist(path,d,c,q,p)
    with sqlite3.connect(path) as con: assert con.execute('select count(*) from quarantine').fetchone()[0]==5
