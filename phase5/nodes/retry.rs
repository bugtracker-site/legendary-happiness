pub fn run(s: State, e: Event) -> (State, Order) {
    let none = Order {kind: Op::None, id: 0, value: 0};
    if s.active == 0 || !s.online {(s, none)}
    else if s.tries == 0 || (e.kind == Kind::Tick && s.wait <= 1) {
        if s.tries >= 4 {
            let one = if s.active == 1 {Status::Unknown} else {s.one};
            let two = if s.active == 2 {Status::Unknown} else {s.two};
            (State {active: 0, tries: 0, wait: 0, one: one, two: two, ..s}, none)
        } else {
            (State {tries: s.tries + 1, wait: 1, ..s}, Order {kind: Op::Send, id: s.active, value: s.value})
        }
    } else if e.kind == Kind::Tick {(State {wait: s.wait - 1, ..s}, none)}
    else {(s, none)}
}
