"""Per-symbol autopsy: futures pump-follow specialist research.
Datasets:
 A: 5m candles (data/), 5m window >=4% (and >=3% context), TP3/SL2/30m, unfiltered, 4h cooldown (round4 method)
 C: 1m candles (data1m/), 5m window >=4% AND >=3%, round-3 filters, TP3 + trailing(arm3,trail1.5), SL2/30m (round7 method)
 D: live_trades_enriched.csv
Behaviour per event (dataset A, thr3+4 pooled events at 4% primary): MFE/MAE in 30m, dip-before-TP, hour.
"""
import io, zipfile, json
from pathlib import Path
import numpy as np, pandas as pd

BASE = Path.home()/"workspace/futures-move-research"
OUT = Path.home()/"workspace/specialist-research"
OCT_END = int(pd.Timestamp("2026-11-01", tz="UTC").timestamp()*1000)
DRAG=0.20; CD_MS=4*3600*1000

def load(folder, sym, tf):
    frames=[]
    for z in sorted((BASE/folder).glob(f"{sym}-{tf}-*.zip")):
        with zipfile.ZipFile(z) as f:
            for n in f.namelist():
                if n.endswith(".csv"):
                    frames.append(pd.read_csv(io.BytesIO(f.read(n)), usecols=["open_time","open","high","low","close","quote_volume"]))
    if not frames: return None
    return pd.concat(frames).drop_duplicates("open_time").sort_values("open_time").reset_index(drop=True)

def sim_tp(df,i,tp=3.0,sl=2.0,hold=6):
    # hold in candles; for 1m hold=30, 5m hold=6
    c,h,l=df["close"].values,df["high"].values,df["low"].values
    e=c[i]; end=min(i+hold,len(df)-1)
    for j in range(i+1,end+1):
        if l[j]<=e*(1-sl/100): return -sl-DRAG, j
        if h[j]>=e*(1+tp/100): return tp-DRAG, j
        if j==end: return (c[j]-e)/e*100-DRAG, j
    return None,None

def sim_trail(df,i,sl=2.0,hold=30,arm=3.0,trail=1.5):
    c,h,l=df["close"].values,df["high"].values,df["low"].values
    e=c[i]; end=min(i+hold,len(df)-1); peak=e
    for j in range(i+1,end+1):
        if l[j]<=e*(1-sl/100): return -sl-DRAG
        peak=max(peak,c[j])
        if peak>=e*(1+arm/100) and c[j]<=peak*(1-trail/100):
            return (c[j]-e)/e*100-DRAG
        if j==end: return (c[j]-e)/e*100-DRAG
    return None

symbols5 = sorted({p.name.split("-5m-")[0] for p in (BASE/"data").glob("*-5m-*.zip")})
rowsA=[]; beh=[]
for sym in symbols5:
    df=load("data",sym,"5m")
    if df is None or len(df)<1000: continue
    c=df["close"].values; times=df["open_time"].values.astype(np.int64)
    ret=np.full(len(df),np.nan); ret[1:]=(c[1:]-c[:-1])/c[:-1]*100
    for thr in (4.0,3.0):
        last=None
        for i in range(len(df)):
            if np.isnan(ret[i]) or ret[i]<thr: continue
            if last is not None and times[i]-last<CD_MS: continue
            last=times[i]
            net,exitj=sim_tp(df,i,hold=6)
            if net is None: continue
            month="Oct" if times[i]<OCT_END else "Nov"
            rowsA.append(dict(sym=sym,thr=thr,net=net,month=month,hour=int(times[i]//3600000%24),move=ret[i]))
            if thr==4.0:
                e=c[i]; end=min(i+6,len(df)-1)
                seg_h=df["high"].values[i+1:end+1]; seg_l=df["low"].values[i+1:end+1]
                mfe=(seg_h.max()-e)/e*100 if len(seg_h) else np.nan
                mae=(seg_l.min()-e)/e*100 if len(seg_l) else np.nan
                dip=np.nan
                if net==3.0-DRAG and exitj is not None and exitj>i+1:
                    dip=(df["low"].values[i+1:exitj].min()-e)/e*100
                beh.append(dict(sym=sym,net=net,mfe=mfe,mae=mae,dip_before_tp=dip,hour=int(times[i]//3600000%24),month=month,move=ret[i]))
A=pd.DataFrame(rowsA); B=pd.DataFrame(beh)
A.to_csv(OUT/"futures_A_5m_trades.csv",index=False); B.to_csv(OUT/"futures_A_behaviour.csv",index=False)
for thr in (4.0,3.0):
    s=A[A.thr==thr]; print(f"A thr{thr}: n={len(s)} net/trade={s.net.mean():+.3f} win={(s.net>0).mean()*100:.0f}% Oct n={(s.month=='Oct').sum()} {(s[s.month=='Oct'].net.mean() if (s.month=='Oct').any() else float('nan')):+.3f} Nov n={(s.month=='Nov').sum()} {s[s.month=='Nov'].net.mean():+.3f}")

# Dataset C: 1m filtered
symbols1 = sorted({p.name.split("-1m-")[0] for p in (BASE/"data1m").glob("*-1m-*.zip")})
rowsC=[]
for sym in symbols1:
    df=load("data1m",sym,"1m")
    if df is None or len(df)<3000: continue
    c,h=df["close"].values,df["high"].values; times=df["open_time"].values.astype(np.int64)
    ret5=np.full(len(df),np.nan); ret5[5:]=(c[5:]-c[:-5])/c[:-5]*100
    for thr in (4.0,3.0):
        last=None
        for i in range(1500,len(df)-31):
            if np.isnan(ret5[i]) or ret5[i]<thr: continue
            if last is not None and times[i]-last<CD_MS: continue
            last=times[i]
            pullback=(h[i-4:i+1].max()-c[i])/c[i]*100
            runup=(c[i-5]-c[i-65])/c[i-65]*100
            gain24=(c[i]-c[i-1440])/c[i-1440]*100
            if pullback>0.7 or runup>2.0 or gain24>10.0: continue
            net,_=sim_tp(df,i,hold=30)
            tr=sim_trail(df,i)
            if net is None: continue
            rowsC.append(dict(sym=sym,thr=thr,net=net,trail=tr,month="Oct" if times[i]<OCT_END else "Nov",hour=int(times[i]//3600000%24),move=ret5[i]))
C=pd.DataFrame(rowsC); C.to_csv(OUT/"futures_C_1m_filtered_trades.csv",index=False)
for thr in (4.0,3.0):
    s=C[C.thr==thr]; print(f"C thr{thr}: n={len(s)} TP3 net={s.net.mean():+.3f} win={(s.net>0).mean()*100:.0f}% trail net={s.trail.mean():+.3f} Oct n={(s.month=='Oct').sum()} {s[s.month=='Oct'].net.mean() if (s.month=='Oct').any() else float('nan'):+.3f} Nov {s[s.month=='Nov'].net.mean():+.3f}")

# Live
L=pd.read_csv(BASE/"live_trades_enriched.csv")
print("LIVE total",len(L),"net sum",L.pnl.sum())
print(L.groupby("era").agg(n=("pnl","size"),net=("pnl","sum"),avg=("pnl","mean"),win=("pnl",lambda x:(x>0).mean()*100)))
L.to_csv(OUT/"futures_live_copy.csv",index=False)
json.dump({"A_n4":int((A.thr==4).sum()),"A_n3":int((A.thr==3).sum()),"C_n4":int((C.thr==4).sum()),"C_n3":int((C.thr==3).sum())},open(OUT/"futures_counts.json","w"))
print("done")
