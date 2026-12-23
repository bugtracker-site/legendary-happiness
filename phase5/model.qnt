module World {
  type State = { next: int, active: int, value: int, tries: int, wait: int, online: bool, one: int, two: int, full: bool }
  type Event = { kind: int, id: int, value: int }
  type Order = { kind: int, id: int, value: int }
  type Result = (State, Order)
  pure val initial: State = {next: 1, active: 0, value: 0, tries: 0, wait: 0, online: true, one: 0, two: 0, full: false}
  pure val none: Order = {kind: 0, id: 0, value: 0}
  pure def event(k: int, i: int, v: int): Event = {kind: k, id: i, value: v}
  pure def order(k: int, i: int, v: int): Order = {kind: k, id: i, value: v}
  pure def link(s: State, e: Event): Result =
    if (e.kind == 3) (s.with("online", false), order(2,0,0))
    else if (e.kind == 4) (s.with("online", true), order(3,s.next,0))
    else if (e.kind == 5 and not(s.online)) (s, order(2,0,0))
    else (s,none)
  pure def ingress(s: State, e: Event): Result =
    if (e.kind != 0 or e.id < s.next) (s,none)
    else {
      val sync = if (s.online) order(3,s.next,0) else none
      if (e.id > 2 or s.active != 0) (s.with("full",true),sync)
      else if (e.id > s.next) (s,sync)
      else (s.with("next",s.next+1).with("active",e.id).with("value",e.value).with("tries",0).with("wait",0).with("one",if (e.id==1) 1 else s.one).with("two",if (e.id==2) 1 else s.two).with("full",false),none)
    }
  pure def finish(s: State, status: int): State =
    s.with("one",if (s.active==1) status else s.one).with("two",if (s.active==2) status else s.two).with("active",0).with("tries",0).with("wait",0)
  pure def settle(s: State, e: Event): Result =
    if (s.active > 0 and e.id == s.active and (e.kind == 1 or e.kind == 2))
    (finish(s,if (e.kind == 1) 2 else 3),none) else (s,none)
  pure def retry(s: State,e: Event): Result =
    if (s.active == 0 or not(s.online)) (s,none)
    else if (s.tries == 0 or (e.kind == 5 and s.wait <= 1)) {
      if (s.tries >= 4) (finish(s,4),none)
      else (s.with("tries",s.tries+1).with("wait",1),order(1,s.active,s.value))
    } else if (e.kind == 5) (s.with("wait",s.wait-1),none)
    else (s,none)
  pure def stage1(s: State,e: Event): Result = link(s,e)
  pure def stage2(s: State,e: Event): Result = ingress(stage1(s,e)._1,e)
  pure def stage3(s: State,e: Event): Result = settle(stage2(s,e)._1,e)
  pure def stage4(s: State,e: Event): Result = retry(stage3(s,e)._1,e)
  pure def outcome(s: State,e: Event): (State,List[Order]) =
    (stage4(s,e)._1,[stage1(s,e)._2,stage2(s,e)._2,stage3(s,e)._2,stage4(s,e)._2])
  var app: State
  var previous: State
  var candidate: State
  var mid1: State
  var mid2: State
  var mid3: State
  var connected: bool
  var last: Event
  var orders: List[Order]
  var a: int
  var b: int
  var crash: int
  var bad: bool
  // External outcomes 0=not processed, 1=applied once, 2=rejected.
  // Ack/reject may arrive arbitrarily late or never; item delivery may duplicate,
  // skip or reorder; a crash may discard a transition or only its dispatch.
  val events = Set(event(0,1,1),event(0,2,2),event(0,3,1),event(3,0,0),event(4,0,0),event(5,0,0))
    .union(if (a==1) Set(event(1,1,0)) else if (a==2) Set(event(2,1,0)) else Set())
    .union(if (b==1) Set(event(1,2,0)) else if (b==2) Set(event(2,2,0)) else Set())
  action init = all {
    app' = initial, previous' = initial, candidate' = initial, mid1' = initial, mid2' = initial, mid3' = initial, connected' = true, last' = event(5,0,0), orders' = [none,none,none,none],
    a' = 0,b' = 0,crash' = 0,bad' = false
  }
  action step = {
    nondet e = events.oneOf()
    nondet c = Set(0,1,2).oneOf()
    nondet reply = Set(1,2).oneOf()
    val r = outcome(app,e)
    val s = r._1
    val send = r._2[3]
    val physical = if (e.kind==3) false else if (e.kind==4) true else connected
    all {
      previous' = app, candidate' = s, mid1' = stage1(app,e)._1, mid2' = stage2(app,e)._1, mid3' = stage3(app,e)._1, connected' = physical, last' = e, orders' = r._2, crash' = c,
      app' = if (c==1) app else s,
      a' = if (c==0 and physical and send.kind==1 and send.id==1 and a==0) reply else a,
      b' = if (c==0 and physical and send.kind==1 and send.id==2 and b==0) reply else b,
      bad' = (bad or (send.kind==1 and (not(s.online) or send.id!=s.active or send.value!=s.value or s.tries>4))
        or (c==0 and send.kind==1 and not(physical))
        or (s.next < app.next) or (s.next > app.next+1)
        or (app.one!=0 and s.one==0) or (app.two!=0 and s.two==0))
    }
  }
  val inv = and {
    not(bad), app.next>=1, app.next<=3,
    (app.next>=2)==(app.one!=0), (app.next==3)==(app.two!=0),
    (app.active==1)==(app.one==1), (app.active==2)==(app.two==1),
    app.active>=0, app.active<=2, app.tries>=0, app.tries<=4,
    app.wait>=0, app.wait<=1,
    app.one.in(0.to(4)), app.two.in(0.to(4)),
    app.one!=2 or a==1, app.two!=2 or b==1,
    app.one!=3 or a==2, app.two!=3 or b==2
  }
}
