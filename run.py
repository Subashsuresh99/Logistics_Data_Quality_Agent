import argparse,json
from quality import load,demo,profile,propose,apply,persist
p=argparse.ArgumentParser(); p.add_argument('--real',action='store_true'); p.add_argument('--live',action='store_true'); p.add_argument('--approve',action='store_true'); a=p.parse_args()
d=load() if a.real else demo(); r=profile(d); plan=propose(r,a.live); print(json.dumps({'before':r,'plan':plan},indent=2))
if a.approve:
    c,q=apply(d,plan,True); persist('quality.db',d,c,q,plan); print(json.dumps({'after':profile(c),'quarantined':len(q)},indent=2))
