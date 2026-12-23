//! Fail-closed AST policy. Only explicitly enumerated syntax is traversed.
use std::{collections::HashSet, io::{self, Read}, process::ExitCode};
use syn::{visit::{self, Visit}, BinOp, Expr, FnArg, Item, ItemFn, Lit, Pat, Path, PathArguments, ReturnType, Stmt, Type, UnOp, Visibility};

struct Policy { functions: HashSet<String>, error: Option<String>, world: bool }
impl Policy {
    fn deny(&mut self, reason: &str) {
        if self.error.is_none() { self.error = Some(reason.into()); }
    }
    fn generated_type(&self, p:&Path)->bool {
        self.world && Self::simple(p) && matches!(p.segments[0].ident.to_string().as_str(),"State"|"Event"|"Order"|"Kind"|"Op"|"Status")
    }
    fn variant(&self,p:&Path)->bool {
        if !self.world || p.leading_colon.is_some() || p.segments.len()!=2 || p.segments.iter().any(|s|!matches!(s.arguments,PathArguments::None)){return false}
        let a=p.segments[0].ident.to_string();let b=p.segments[1].ident.to_string();
        match a.as_str(){
            "Kind"=>matches!(b.as_str(),"Item"|"Ack"|"Rejected"|"Disconnected"|"Connected"|"Tick"),
            "Op"=>matches!(b.as_str(),"None"|"Send"|"Reconnect"|"Resync"),
            "Status"=>matches!(b.as_str(),"Empty"|"Pending"|"Confirmed"|"Rejected"|"Unknown"),
            _=>false
        }
    }
    fn simple(p: &Path) -> bool {
        p.leading_colon.is_none() && p.segments.len() == 1 &&
            matches!(p.segments[0].arguments, PathArguments::None)
    }
}
impl<'ast> Visit<'ast> for Policy {
    fn visit_attribute(&mut self, _: &'ast syn::Attribute) { self.deny("attribute"); }
    fn visit_item(&mut self, item: &'ast Item) {
        match item { Item::Fn(f) => self.visit_item_fn(f), _ => self.deny("only free functions allowed") }
    }
    fn visit_item_fn(&mut self, f: &'ast ItemFn) {
        let s = &f.sig;
        if !matches!(f.vis, Visibility::Inherited | Visibility::Public(_)) ||
            s.constness.is_some() || s.asyncness.is_some() || s.unsafety.is_some() ||
            s.abi.is_some() || s.variadic.is_some() || !s.generics.params.is_empty() ||
            s.generics.where_clause.is_some() {
            self.deny("function modifiers or generic parameters");
        }
        for attr in &f.attrs { self.visit_attribute(attr); }
        for arg in &s.inputs {
            match arg {
                FnArg::Typed(t) => { for a in &t.attrs { self.visit_attribute(a); } self.visit_pat(&t.pat); self.visit_type(&t.ty); }
                _ => self.deny("receiver"),
            }
        }
        if let ReturnType::Type(_, t) = &s.output { self.visit_type(t); }
        self.visit_block(&f.block);
    }
    fn visit_type(&mut self, t: &'ast Type) {
        match t {
            Type::Path(p) if p.qself.is_none() && Self::simple(&p.path) &&
                (matches!(p.path.segments[0].ident.to_string().as_str(), "i64" | "bool") || self.generated_type(&p.path)) => {}
            Type::Tuple(t) => for e in &t.elems { self.visit_type(e); },
            Type::Paren(t) => self.visit_type(&t.elem),
            _ => self.deny("type outside scalar/tuple subset"),
        }
    }
    fn visit_pat(&mut self, p: &'ast Pat) {
        match p {
            Pat::Ident(x) if x.by_ref.is_none() && x.subpat.is_none() => {}
            Pat::Path(x) if x.qself.is_none() && self.variant(&x.path) => {},
            Pat::Wild(_) | Pat::Lit(_) | Pat::Tuple(_) | Pat::Paren(_) | Pat::Or(_) | Pat::Type(_) => {}
            _ => { self.deny("pattern outside allowlist"); return; }
        }
        visit::visit_pat(self, p);
    }
    fn visit_lit(&mut self, l: &'ast Lit) {
        if !matches!(l, Lit::Int(_) | Lit::Bool(_)) { self.deny("literal outside integer/boolean subset"); }
    }
    fn visit_stmt(&mut self, s: &'ast Stmt) {
        match s {
            Stmt::Local(l) if l.init.as_ref().is_some_and(|x| x.diverge.is_none()) => visit::visit_local(self,l),
            Stmt::Expr(e,_) => self.visit_expr(e),
            _ => self.deny("statement outside let/expression subset"),
        }
    }
    fn visit_expr(&mut self, e: &'ast Expr) {
        match e {
            Expr::Lit(_) | Expr::Tuple(_) | Expr::Paren(_) | Expr::Group(_) |
            Expr::If(_) | Expr::Match(_) => {}
            Expr::Block(b) if b.label.is_none() => {}
            Expr::Path(p) if p.qself.is_none() && (Self::simple(&p.path)||self.variant(&p.path)) => {}
            Expr::Struct(x) if self.generated_type(&x.path) && x.qself.is_none() => {}
            Expr::Field(x) if self.world && matches!(x.member,syn::Member::Named(_)) => {}
            Expr::Call(c) => match &*c.func {
                Expr::Path(p) if p.qself.is_none() && Self::simple(&p.path) &&
                    self.functions.contains(&p.path.segments[0].ident.to_string()) => {}
                _ => { self.deny("call must target free function in same file"); return; }
            },
            Expr::Binary(b) if matches!(b.op, BinOp::Add(_) | BinOp::Sub(_) | BinOp::Mul(_) |
                BinOp::Div(_) | BinOp::Rem(_) | BinOp::And(_) | BinOp::Or(_) |
                BinOp::Eq(_) | BinOp::Ne(_) | BinOp::Lt(_) | BinOp::Le(_) | BinOp::Gt(_) | BinOp::Ge(_)) => {}
            Expr::Unary(u) if matches!(u.op, UnOp::Neg(_) | UnOp::Not(_)) => {}
            _ => { self.deny("expression outside allowlist (macro, unsafe, external path or other)"); return; }
        }
        visit::visit_expr(self,e);
    }
    fn visit_path(&mut self, p: &'ast Path) {
        if !Self::simple(p) && !self.variant(p) { self.deny("qualified path"); }
    }
}
fn main() -> ExitCode {
    let mut src=String::new();
    if io::stdin().read_to_string(&mut src).is_err() { return ExitCode::from(2); }
    let file=match syn::parse_file(&src) {
        Ok(f)=>f, Err(e)=>{eprintln!("AST parse rejected: {e}");return ExitCode::from(1);}
    };
    let mut p=Policy{functions:file.items.iter().filter_map(|i|if let Item::Fn(f)=i{Some(f.sig.ident.to_string())}else{None}).collect(),error:None,world:std::env::args().nth(1).as_deref()==Some("--world")};
    if file.shebang.is_some() { p.deny("shebang"); }
    if !p.functions.contains("run") { p.deny("missing run function"); }
    p.visit_file(&file);
    if let Some(e)=p.error { eprintln!("AST forbidden syntax: {e}"); ExitCode::from(1) } else { ExitCode::SUCCESS }
}
