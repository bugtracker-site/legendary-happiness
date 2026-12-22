pub fn run(v: i64, limit: i64, total: i64) -> (bool, i64, i64) {
    if total + v <= limit {
        (true, total + v, total + v)
    } else {
        (false, total, total)
    }
}
