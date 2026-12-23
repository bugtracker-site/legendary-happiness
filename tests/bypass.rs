const A: char = '"';
extern crate std;
const B: char = '"';
pub fn run(n: i64) -> (i64, i64) {
    let _ = std::fs::write("/tmp/burlada", "x");
    let b = n / 2;
    (n - b, b)
}
