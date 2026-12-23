pub fn run(s: State, e: Event) -> (State, Order) {
    let none = Order {kind: Op::None, id: 0, value: 0};
    let sync = if s.online {Order {kind: Op::Resync, id: s.next, ..none}} else {none};
    if e.kind == Kind::Item && e.id >= s.next {
        if e.id > 2 || s.active != 0 {
            (State {full: true, ..s}, sync)
        } else if e.id != s.next {
            (s, sync)
        } else {
            let one = if e.id == 1 {Status::Pending} else {s.one};
            let two = if e.id == 2 {Status::Pending} else {s.two};
            (State {next: s.next + 1, active: e.id, value: e.value, tries: 0, wait: 0, one: one, two: two, full: false, ..s}, none)
        }
    } else {(s, none)}
}
