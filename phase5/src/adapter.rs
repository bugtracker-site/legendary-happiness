//! Translation, atomic checkpoint, and dispatch only.
use crate::{step,types::*};
use fake_service::{Event as External,Operation,Service};
use std::{fs,io::{self,Write},path::Path};
pub fn translate(e:External)->Event{
 let (kind,id,value)=match e{
 External::Item{seq,value}=>(Kind::Item,seq,value),External::Ack{id}=>(Kind::Ack,id,0),
 External::Rejected{id}=>(Kind::Rejected,id,0),External::Disconnected=>(Kind::Disconnected,0,0),
 External::Connected=>(Kind::Connected,0,0),External::Tick=>(Kind::Tick,0,0)};
 Event{kind,id,value}
}
pub fn execute(service:&mut Service,o:Order){
 match o.kind{Op::None=>(),Op::Send=>service.execute(Operation::Send{id:o.id,value:o.value}),
 Op::Reconnect=>service.execute(Operation::Reconnect),Op::Resync=>service.execute(Operation::Resync{from_seq:o.id})}
}
pub fn load(path:&Path)->io::Result<State>{
 match fs::read_to_string(path){
 Ok(v)=>Ok(State::decode(&v.split_whitespace().map(|s|s.parse().unwrap()).collect::<Vec<_>>())),
 Err(e) if e.kind()==io::ErrorKind::NotFound=>Ok(initial()),Err(e)=>Err(e)}
}
pub fn save(path:&Path,s:State)->io::Result<()>{
 let tmp=path.with_extension("tmp");let mut file=fs::File::create(&tmp)?;
 writeln!(file,"{}",s.encode().iter().map(ToString::to_string).collect::<Vec<_>>().join(" "))?;
 file.sync_all()?;fs::rename(tmp,path)?;fs::File::open(path.parent().unwrap())?.sync_all()
}
pub fn transition(path:&Path,e:External)->io::Result<(State,Orders)>{
 Ok(step(load(path)?,translate(e)))
}
pub fn commit(path:&Path,s:State)->io::Result<()>{save(path,s)}
pub fn dispatch(service:&mut Service,orders:Orders){for o in orders{execute(service,o)}}
pub fn handle(path:&Path,e:External,service:&mut Service)->io::Result<State>{
 let(s,o)=transition(path,e)?;commit(path,s)?;dispatch(service,o);Ok(s)
}
