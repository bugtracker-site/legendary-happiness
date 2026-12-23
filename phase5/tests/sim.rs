use world_bridge::{adapter,types::*};
use fake_service::{Service,Event,Operation};
use std::{fs,path::Path};
fn assert_transition(old:State,new:State,e:Event,orders:Orders){
 assert!(new.next>=old.next&&new.next<=old.next+1);
 if new.next>old.next{assert!(matches!(e,Event::Item{seq,..} if seq==old.next));assert_eq!(old.active,0);}
 if old.one!=Status::Empty{assert_ne!(new.one,Status::Empty);}
 if old.two!=Status::Empty{assert_ne!(new.two,Status::Empty);}
 assert_eq!(new.active==1,new.one==Status::Pending);assert_eq!(new.active==2,new.two==Status::Pending);
 assert!(new.tries<=4);
 if let Event::Item{seq,..}=e{if seq>old.next&&old.online{assert!(orders.iter().any(|o|o.kind==Op::Resync&&o.id==old.next));}}
 for o in orders{if o.kind==Op::Send{assert!(new.online);assert_eq!(o.id,new.active);assert_eq!(o.value,new.value);}}
}
fn seed(seed:u64,path:&Path)->[u32;5]{
 let mut service=Service::new(seed);let _=fs::remove_file(path);
 let mut accepted=[false;2];let mut counts=[0;2];let mut interruptions=0;
 for step_index in 0..100{
  let e=service.event();
  let old=adapter::load(path).unwrap();let(s,orders)=adapter::transition(path,e).unwrap();
  assert_transition(old,s,e,orders);
  let crash=service.random(12);
  if seed==7{println!("SEED7 step {} event {:?} physical {} before {:?} candidate {:?} orders {:?} crash {}",step_index,e,service.online,old,s,orders,crash); }
  if crash==0{interruptions+=1;continue;}
  adapter::commit(path,s).unwrap();
  if s.next>old.next{accepted[(old.next-1) as usize]=true;}
  let persisted=adapter::load(path).unwrap();assert_eq!(persisted,s,"durable state mismatch");
  if crash==1{interruptions+=1;continue;}
  for (i,o) in orders.into_iter().enumerate(){
   if o.kind==Op::Send{assert_eq!(o.id,s.active,"adapter corrupted id");counts[(o.id-1)as usize]+=1;assert!(counts[(o.id-1)as usize]<=4);}
   adapter::execute(&mut service,o);
   if crash==2&&i==1{interruptions+=1;break;}
  }
  let restored=adapter::load(path).unwrap();
  assert_eq!(restored,s);
  for (i,status) in [restored.one,restored.two].into_iter().enumerate(){
   if accepted[i]{assert_ne!(status,Status::Empty);}
   if status==Status::Confirmed{assert_eq!(service.outcomes[i],1);}
   if status==Status::Rejected{assert_eq!(service.outcomes[i],2);}
  }
  assert!(service.applied.iter().all(|v|*v<=1));
  assert!(service.sends.iter().all(|(id,value,online)|*online&&*id==*value),"bad send");
 }
 assert!(interruptions>0);
 service.faults
}
#[test]fn thousand(){
 let dir=std::env::temp_dir().join(format!("world-test-{}",std::process::id()));fs::create_dir_all(&dir).unwrap();let path=dir.join("state");
 let mut faults=[0;5];let mut failures=vec![];
 for n in 0..1000{let r=std::panic::catch_unwind(||seed(n,&path));match r{Ok(a)=>for i in 0..5{faults[i]+=a[i]},Err(e)=>{
  let message=e.downcast_ref::<String>().map(String::as_str).or_else(||e.downcast_ref::<&str>().copied()).unwrap_or("panic");
  failures.push(format!("seed {}: {}",n,message));
 }}}
 fs::write("evidence/d4-failed-seeds.txt",failures.join("\n")).unwrap();
 println!("D4 1000 SEEDS completed={} failed={} faults in completed seeds {:?}",1000-failures.len(),failures.len(),faults);
 for message in failures.iter().take(10){println!("D4 FAILURE {}",message);}
 fs::remove_dir_all(dir).unwrap();
 assert!(failures.is_empty(),"D4 safety violation; complete seeds saved");assert!(faults.iter().all(|x|*x>0));
}
#[test]fn adapter_checks(){
 let dir=std::env::temp_dir().join(format!("adapter-test-{}",std::process::id()));fs::create_dir_all(&dir).unwrap();let path=dir.join("state");
 let mut service=Service::new(20);
 let(s,o)=adapter::transition(&path,Event::Item{seq:1,value:1}).unwrap();
 adapter::commit(&path,s).unwrap();
 assert_eq!(adapter::load(&path).unwrap(),s,"adapter lost checkpoint");
 adapter::dispatch(&mut service,o);
 assert_eq!(service.sends,vec![(1,1,true)],"adapter corrupted id");
 fs::remove_dir_all(dir).unwrap();
}
