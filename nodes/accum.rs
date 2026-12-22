pub fn run(v: i64, limit: i64, total: i64) -> (bool, i64, i64) {
    let accepted = total + v <= limit;
    let next = if accepted { total + v } else { total };
    (accepted, next, next)
}
