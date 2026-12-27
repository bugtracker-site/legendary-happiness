#!/usr/bin/env python3
"""Read-only Polygon RPC replay of 12 previously identified winning 2c fills."""
import requests, time, json, math, os, collections
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timezone
RPCS=["https://polygon-bor-rpc.publicnode.com","https://polygon.drpc.org","https://polygon.gateway.tenderly.co","https://polygon-rpc.com"]
W="0xc104638e24ea88e2feea22dd94d83f9948e0f768"
F="0xd543adfd945773f1a62f74f0ee55a5e3b9b1a28262980ba90b1a89f2ea84d8ee"
CASES=[
("btc",1798351200,"2db3e12b1a1226d886d62400bdf6f6bae658bcf84af8d7baac13b62ab77d7eff",2,5),
("btc",1798328700,"95a3f445c85710c5f70301f09fb9bb62effe4451b9972252fe2e210a1fc78e5a",2,5),
("btc",1798328700,"95a3f445c85710c5f70301f09fb9bb62effe4451b9972252fe2e210a1fc78e5a",1,15),
("sol",1797942600,"3c8d93d2cd21df9c1e16d3ff26ee431d3b668efe3f670584ad282e457327387a",2,5)]
def rpc(method,args):
    errs=[]
    for i in range(8):
        try:
            r=requests.post(RPCS[i%len(RPCS)],json={"jsonrpc":"2.0","id":1,"method":method,"params":args},timeout=35)
            r.raise_for_status();j=r.json()
            if j.get("result") is None:raise ValueError(str(j.get("error"))[:200])
            return j["result"]
        except (requests.RequestException,ValueError) as e:
            errs.append(str(e)[:150]);time.sleep(.3*(i+1))
    raise RuntimeError(method+" failed "+str(errs))
def logs_range(lo,hi,addr):
    try:return rpc("eth_getLogs",[{"address":addr,"fromBlock":hex(lo),"toBlock":hex(hi),"topics":[F]}])
    except RuntimeError:
        if lo==hi:raise
        mid=(lo+hi)//2;return logs_range(lo,mid,addr)+logs_range(mid+1,hi,addr)
def addr(t):return "0x"+t[-40:].lower()
def n(t):return int(t,16)
def event(l):
    if l["topics"][0]!=F:return None
    d=l["data"][2:];v=[int(d[i:i+64],16) for i in range(0,len(d),64)]
    if len(v)!=7 or v[0] not in (0,1):raise ValueError("unexpected OrderFilled ABI")
    buy=v[0]==0;sh=v[3] if buy else v[2];cash=v[2] if buy else v[3]
    return dict(block=n(l["blockNumber"]),idx=n(l["logIndex"]),tx=l["transactionHash"],exchange=l["address"].lower(),maker=addr(l["topics"][2]),taker=addr(l["topics"][3]),order=l["topics"][1],buy=buy,token=v[1],sh=sh,cash=cash,fee=v[4],ts=n(l["blockTimestamp"]) if l.get("blockTimestamp") else None)
def timeblock(b):return n(rpc("eth_getBlockByNumber",[hex(b),False])["timestamp"])
def groups(events):
    # Taker summary has exchange itself as taker. Each matching group ends there.
    group=[]
    for e in events:
        if e["taker"]==e["exchange"]:
            yield (e,group);group=[]
        else:group.append(e)
    if group:raise RuntimeError("Unterminated matchOrders group")
def compatible(e,token,price):
    return (e["buy"] and e["token"]==token and e["cash"]*100<=e["sh"]*price) or (not e["buy"] and e["token"]==(token^1) and e["cash"]*100>=e["sh"]*(100-price))
def taker_compatible(t,token):
    return (t["buy"] and t["token"]==(token^1)) or (not t["buy"] and t["token"]==token)
def serial(e):
    return dict(tx=e["tx"],idx=e["idx"],block=e["block"],maker=e["maker"],taker=e["taker"],order=e["order"],side="BUY" if e["buy"] else "SELL",token=str(e["token"]),shares=e["sh"]/1e6,price=e["cash"]/e["sh"] if e["sh"] else None,fee=e["fee"]/1e6,ts=e["ts"])
def process(case):
    asset,start,h,price,size=case;h="0x"+h;end=start+900
    rec=rpc("eth_getTransactionReceipt",[h])
    ev=[event(l) for l in rec["logs"] if l["topics"] and l["topics"][0]==F]
    own=[e for e in ev if e["maker"]==W and e["buy"] and e["sh"]==size*1_000_000 and e["cash"]==price*size*10_000]
    if len(own)!=1:raise RuntimeError("Expected one exact own fill "+h+" "+str(own))
    o=own[0];token=o["token"];bn=o["block"];ex=o["exchange"]
    t0=o["ts"] or timeblock(bn)
    same=[];later=[];ownlater=[];mode=None;summary=None;located=False
    for taker,makers in groups([e for e in ev if e["exchange"]==ex]):
        if o in makers:
            located=True;summary=taker
            mode="mint" if taker["buy"] else "direct"
            if not taker_compatible(taker,token):raise RuntimeError("Unexpected taker token")
            for e in makers:
                if e["idx"]>o["idx"] and compatible(e,token,price):
                    (ownlater if e["maker"]==W else same).append(e)
        elif located and taker_compatible(taker,token) and taker["maker"]!=W:
            for e in makers:
                if compatible(e,token,price):
                    (ownlater if e["maker"]==W else later).append(e)
    if not located:raise RuntimeError("Own fill not matched to taker summary")
    print("SAME_TX "+json.dumps(dict(asset=asset,start=start,tx=h,mode=mode,own=serial(o),taker=serial(summary),external=sum(x["sh"] for x in same)/1e6,own_lower=sum(x["sh"] for x in ownlater)/1e6,legs=[serial(x) for x in same])),flush=True)
    # Scan all matching events through exact scheduled expiry; same block later tx included.
    # Keep post-expiry events separately: no assumption the order remained active.
    hi=bn+max(5,math.ceil((end+30-t0)/1.5)+20)
    while timeblock(hi)<end+30:hi+=50
    lo=bn
    while lo<hi:
        mid=(lo+hi)//2
        if timeblock(mid)<=end+30:lo=mid+1
        else:hi=mid
    last=lo-1
    if last<bn:last=bn
    events=[]
    for lo in range(bn,last+1,25):
        events.extend(event(l) for l in logs_range(lo,min(last,lo+24),ex))
    events.sort(key=lambda e:(e["block"],e["idx"]))
    txs=collections.defaultdict(list)
    for e in events:txs[e["tx"]].append(e)
    after=[];post=[];ownpost=[];seen=set()
    for th,es in txs.items():
        if th==h:continue
        # We have all OrderFilled logs of this exchange, so group by taker summary.
        for t,makers in groups(es):
            if (t["block"],t["idx"])<=(bn,o["idx"]) or not taker_compatible(t,token) or t["maker"]==W:continue
            for e in makers:
                if not compatible(e,token,price):continue
                k=(e["tx"],e["idx"])
                if k in seen:raise RuntimeError("Duplicate log")
                seen.add(k)
                ts=e["ts"] or timeblock(e["block"]);e["ts"]=ts
                if e["maker"]==W:ownpost.append(e)
                elif ts<=end:after.append(e)
                else:post.append(e)
    extra_same=sum(x["sh"] for x in same)/1e6
    extra_same_other=sum(x["sh"] for x in later)/1e6
    extra_after=sum(x["sh"] for x in after)/1e6
    out=dict(asset=asset,price=price,size=size,start=start,end=end,tx=h,block=bn,fill_time=t0,token=str(token),mode=mode,own=serial(o),taker=serial(summary),same=extra_same,same_other_groups=extra_same_other,later=extra_after,postclose=sum(x["sh"] for x in post)/1e6,own_lower_same=sum(x["sh"] for x in ownlater)/1e6,own_later=sum(x["sh"] for x in ownpost)/1e6,scan=[bn,last],scan_events=len(events),same_legs=[serial(x) for x in same],later_legs=[serial(x) for x in later+after],postclose_legs=[serial(x) for x in post],own_lower_legs=[serial(x) for x in ownlater+ownpost])
    print("RESULT "+json.dumps({k:v for k,v in out.items() if not k.endswith("_legs")}),flush=True)
    return out
def main():
    assert rpc("eth_chainId",[])=="0x89"
    print("POLYGON RPC preflight verified; processing 4 winning 15m fills",flush=True)
    # First case explicitly verifies live processing immediately.
    rows=[process(CASES[0])]
    with ThreadPoolExecutor(max_workers=3) as pool:rows+=list(pool.map(process,CASES[1:]))
    os.makedirs("research-results",exist_ok=True)
    with open("research-results/liquidity.json","w") as f:json.dump({"cases":rows},f,indent=2)
    print("COMPLETE "+json.dumps([{k:v for k,v in x.items() if not k.endswith("_legs")} for x in rows]),flush=True)
if __name__=="__main__":main()
