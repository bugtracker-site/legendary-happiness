pub fn run(s: State, e: Event) -> (State, Order) {
    let none = Order {kind: Op::None, id: 0, value: 0};
    match e.kind {
        Kind::Disconnected => (State {online: false, ..s}, Order {kind: Op::Reconnect, ..none}),
        Kind::Connected => (State {online: true, ..s}, Order {kind: Op::Resync, id: s.next, ..none}),
        Kind::Tick => if !s.online { (s, Order {kind: Op::Reconnect, ..none}) } else { (s, none) },
        _ => (s, none)
    }
}
