#!/usr/bin/env python3
"""Read-only Polygon RPC replay of 12 previously identified winning 2c fills."""
import requests, time, json, math, os, collections
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timezone
RPCS=["https://polygon-bor-rpc.publicnode.com","https://polygon.drpc.org","https://polygon.gateway.tenderly.co","https://polygon-rpc.com"]
W="0xc104638e24ea88e2feea22dd94d83f9948e0f768"
F="0xd543adfd945773f1a62f74f0ee55a5e3b9b1a28262980ba90b1a89f2ea84d8ee"
CASES=[
("btc",1798346100,"24e3d25bacf02c9fe10f0131e38fff5694e13bc45da9ee019114f65efab48070"),
("xrp",1798276800,"aae8129dbc5c7841672f26f996d998c31b607788bbbde0b1a01e6fd29c9a6875"),
("eth",1798255200,"88b17facc9d381e6ce7aa16d90e8c8c5ddca3507ada282ac9e11d2eaba971346"),
("eth",1798155000,"ad7c72a15c84c4878fd46eba9c074f6f291f46371e10b10556c95890e57871ff"),
("btc",1798155000,"6e9020ed01b7ddcc3811baf3e6d511f823c370d641975564fce1adfa06596d96"),
("zec",1798124100,"a4459dcea87a843308a870937a5758551d5ab701db67e8e2ad515db59b5a0cfc"),
("btc",1798077900,"48dde930834dbe0c6ad918681fd6577f1cff204b198dd973c5f79cd6718984c0"),
("eth",1798062900,"df4f2b0057010e8933c40e2f9f77638b8cdae7aeaf4d5cfd9b0b78223c876b66"),
("xrp",1798024500,"657c0d3dfeaf22f9e0ab6f4905bb2a9afa7010f568c2f1f847122fc750f0f8ab"),
("zec",1797988800,"b19ecfbf7a2cd6a30702f6cb44d4e44be9d39f5794b9b8d2f5dab958479e0a87"),
("zec",1797936900,"bbf83750a17bdc2c189a5e0d6934641ccd8ce4fcf3d6b5492e7851b6a1493525"),
("sol",1797859200,"410c929c33959489b7ddf44a309878128c4062d69ff16669e6e0c7defe833f50")]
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
def compatible(e,token):
    return (e["buy"] and e["token"]==token and e["cash"]*100<=e["sh"]*2) or (not e["buy"] and e["token"]==(token^1) and e["cash"]*100>=e["sh"]*98)
def taker_compatible(t,token):
    return (t["buy"] and t["token"]==(token^1)) or (not t["buy"] and t["token"]==token)
def serial(e):
    return dict(tx=e["tx"],idx=e["idx"],block=e["block"],maker=e["maker"],taker=e["taker"],order=e["order"],side="BUY" if e["buy"] else "SELL",token=str(e["token"]),shares=e["sh"]/1e6,price=e["cash"]/e["sh"] if e["sh"] else None,fee=e["fee"]/1e6,ts=e["ts"])
def process(case):
    asset,start,h=case;h="0x"+h;end=start+300
    rec=rpc("eth_getTransactionReceipt",[h])
    ev=[event(l) for l in rec["logs"] if l["topics"] and l["topics"][0]==F]
    own=[e for e in ev if e["maker"]==W and e["buy"] and e["sh"]==5_000_000 and e["cash"]==100_000]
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
                if e["idx"]>o["idx"] and compatible(e,token):
                    (ownlater if e["maker"]==W else same).append(e)
        elif located and taker_compatible(taker,token) and taker["maker"]!=W:
            for e in makers:
                if compatible(e,token):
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
                if not compatible(e,token):continue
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
    out=dict(asset=asset,start=start,end=end,tx=h,block=bn,fill_time=t0,token=str(token),mode=mode,own=serial(o),taker=serial(summary),same=extra_same,same_other_groups=extra_same_other,later=extra_after,postclose=sum(x["sh"] for x in post)/1e6,own_lower_same=sum(x["sh"] for x in ownlater)/1e6,own_later=sum(x["sh"] for x in ownpost)/1e6,scan=[bn,last],scan_events=len(events),same_legs=[serial(x) for x in same],later_legs=[serial(x) for x in later+after],postclose_legs=[serial(x) for x in post],own_lower_legs=[serial(x) for x in ownlater+ownpost])
    print("RESULT "+json.dumps({k:v for k,v in out.items() if not k.endswith("_legs")}),flush=True)
    return out
def main():
    assert rpc("eth_chainId",[])=="0x89"
    print("POLYGON RPC preflight verified; processing 12 winning fills",flush=True)
    # First case explicitly verifies live processing immediately.
    rows=[process(CASES[0])]
    with ThreadPoolExecutor(max_workers=3) as pool:rows+=list(pool.map(process,CASES[1:]))
    sim=[]
    for size in [5,10,25,50,75,100]:
        same=sum(min(size,5+r["same"]) for r in rows)
        later=sum(min(size,5+r["same"]+r["same_other_groups"]+r["later"]) for r in rows)
        extra_loss=88*(size-5)*.02
        sim.append(dict(size=size,same_shares=same,later_shares=later,extra_loss=extra_loss,same_delta=(same-60)*.98-extra_loss,later_delta=(later-60)*.98-extra_loss))
    out={"cases":rows,"simulation":sim,"scope":"same group and later compatible other-maker fills, excludes own lower-price fills, all 88 losses assume full increase. Later fills conditional on order remaining live; execution order is not guaranteed queue priority; no signed unfilled budget assumed."}
    os.makedirs("research-results",exist_ok=True)
    with open("research-results/liquidity.json","w") as f:json.dump(out,f,indent=2)
    print("SIMULATION "+json.dumps(sim),flush=True)
if __name__=="__main__":main()
