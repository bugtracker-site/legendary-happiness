fn smaller(n: i64) -> i64 { n / 2 }
pub fn run(n: i64) -> (i64, i64) {
    let b = smaller(n);
    match n { 0 => (0, 0), _ => (n - b, b) }
}

// Reejecución de la propuesta con backend Quint disponible.
