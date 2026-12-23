#[derive(Clone,Copy,Debug,PartialEq,Eq)]
pub enum Event {Item{seq:i64,value:i64},Ack{id:i64},Rejected{id:i64},Disconnected,Connected,Tick}
#[derive(Clone,Copy,Debug,PartialEq,Eq)]
pub enum Operation {Send{id:i64,value:i64},Reconnect,Resync{from_seq:i64}}
pub struct Service {rng:u64,pub online:bool,pub applied:[u32;2],pub outcomes:[u8;2],pub values:[i64;2],pub sends:Vec<(i64,i64,bool)>,pub operations:Vec<Operation>,pub queue:Vec<Event>,pub faults:[u32;5]}
impl Service {
 pub fn new(seed:u64)->Self{Self{rng:seed+1,online:true,applied:[0;2],outcomes:[0;2],values:[0;2],sends:vec![],operations:vec![],queue:vec![],faults:[0;5]}}
 pub fn random(&mut self,n:u64)->u64{self.rng^=self.rng<<13;self.rng^=self.rng>>7;self.rng^=self.rng<<17;self.rng%n}
 pub fn item(&self,seq:i64)->Event{Event::Item{seq,value:seq}}
 pub fn event(&mut self)->Event{
  match self.random(12) {
   0=>{self.online=false;self.faults[3]+=1;Event::Disconnected},
   1 if !self.queue.is_empty()=>{self.faults[2]+=1;{let e=self.queue.remove(0);if e==Event::Connected{self.online=true;}e}},
   2|3=>Event::Tick,
   4=>{self.faults[0]+=1;self.item(1)},
   5=>{self.faults[1]+=1;self.item(2)},
   6 if self.online=>Event::Connected,
   _=>if self.online{{let seq=1+self.random(2) as i64;self.item(seq)}}else{Event::Tick}
  }
 }
 pub fn execute(&mut self,op:Operation){
  self.operations.push(op);
  match op {
   Operation::Send{id,value}=>{
    self.sends.push((id,value,self.online));if !self.online||!(1..=2).contains(&id){return}
    let i=(id-1) as usize;
    if self.outcomes[i]==0 {if self.random(5)==0{self.outcomes[i]=2}else{self.outcomes[i]=1;self.applied[i]+=1;self.values[i]=value}}
    let response=if self.outcomes[i]==1{Event::Ack{id}}else{Event::Rejected{id}};
    match self.random(4){0=>self.faults[4]+=1,_=>self.queue.push(response)}
   }
   Operation::Reconnect=>{if self.random(3)!=0{self.queue.push(Event::Connected);self.queue.push(self.item(1));self.faults[0]+=1;}}
   Operation::Resync{from_seq}=>{if self.online&&(1..=2).contains(&from_seq){self.queue.push(self.item(from_seq));}}
  }
 }
}
