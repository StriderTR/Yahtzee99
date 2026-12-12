import random, sys, itertools
PAR_OLD=[3,6,9,12,15,18,20,13,17,20,20,12,22]
def score(c,d):
    cnt=[d.count(i) for i in range(7)]; s=sum(d); m=max(cnt[1:])
    if c<6: return cnt[c+1]*(c+1)
    if c==6: return s if m>=3 else 0
    if c==7: return s if m>=4 else 0
    if c==8: return 25 if sorted(cnt[1:])[-2:]==[2,3] else 0
    st=set(d)
    if c==9: return 30 if any(set(r)<=st for r in ([1,2,3,4],[2,3,4,5],[3,4,5,6])) else 0
    if c==10: return 40 if st in ({1,2,3,4,5},{2,3,4,5,6}) else 0
    if c==11: return 50 if m==5 else 0
    return s
def best(d,openb,par):
    bv=-999;bc=None
    for c in openb:
        v=score(c,d)-par[c]
        if v>bv: bv=v;bc=c
    return bc,bv
def old_hold(d,openb):
    cnt=[d.count(i) for i in range(7)]; m=max(cnt[1:])
    if m<2: return [False]*5
    return [cnt[x]>=m for x in d]
def play(policy,par,rng,**kw):
    openb=list(range(13)); tot=0; up=0
    for rnd in range(13):
        d=[rng.randint(1,6) for _ in range(5)]
        for r in range(1,3):
            hold=policy(d,openb,par,rng,**kw)
            if all(hold): break
            d=[x if h else rng.randint(1,6) for x,h in zip(d,hold)]
        c,_=best(d,openb,par); openb.remove(c); s=score(c,d); tot+=s
        if c<6: up+=s
    return tot+(35 if up>=63 else 0)
def pol_old(d,openb,par,rng):
    c,v=best(d,openb,par)
    if v>6: return [True]*5
    return old_hold(d,openb)
def pol_mc(d,openb,par,rng,N=12):
    seed=rng.random()
    bestm=None;bv=-1e9
    for mask in range(32):
        hold=[(mask>>i)&1==1 for i in range(5)]
        r=random.Random(7); t=0
        for _ in range(N):
            dd=[x if h else r.randint(1,6) for x,h in zip(d,hold)]
            if all(hold): dd=d
            t+=best(dd,openb,par)[1]
        if t>bv: bv=t;bestm=hold
    return bestm
if __name__=='__main__':
    n=int(sys.argv[1]) if len(sys.argv)>1 else 300
    rng=random.Random(1)
    print('old',sum(play(pol_old,PAR_OLD,rng) for _ in range(n))/n)
    rng=random.Random(1)
    print('mc',sum(play(pol_mc,PAR_OLD,rng,N=12) for _ in range(n))/n)
