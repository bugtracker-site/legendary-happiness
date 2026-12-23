pub fn run(s: State, e: Event) -> (State, Order) {
    let none = Order {kind: Op::None, id: 0, value: 0};
    if s.active != 0 && e.id == s.active && (e.kind == Kind::Ack || e.kind == Kind::Rejected) {
        let terminal = if e.kind == Kind::Ack {Status::Confirmed} else {Status::Rejected};
        let one = if s.active == 1 {terminal} else {s.one};
        let two = if s.active == 2 {terminal} else {s.two};
        (State {active: 0, tries: 0, wait: 0, one: one, two: two, ..s}, none)
    } else {(s, none)}
}
