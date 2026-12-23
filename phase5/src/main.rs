use std::io::{self,BufRead};
use world_bridge::{types::*,step,isolated};
fn main(){
 for line in io::stdin().lock().lines(){
  let v:Vec<i64>=line.unwrap().split_whitespace().map(|x|x.parse().unwrap()).collect();
  let s=State::decode(&v[1..10]);let e=Event::decode(&v[10..13]);
  let mut out=Vec::new();
  if v[0]==-1{let(s,o)=step(s,e);out.extend(s.encode());for x in o{out.extend(x.encode());}}
  else{let(s,o)=isolated(v[0],s,e);out.extend(s.encode());out.extend(o.encode());}
  println!("{}",out.iter().map(ToString::to_string).collect::<Vec<_>>().join(" "));
 }
}
