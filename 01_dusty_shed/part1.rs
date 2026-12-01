use std::collections::HashMap;
use std::error::Error;
use std::io::{self, BufRead};

fn main() -> Result<(), Box<dyn Error>> {
    let mut counts: HashMap<i64, usize> = HashMap::new();
    for line in io::stdin().lock().lines() {
        *counts.entry(line?.trim().parse()?).or_default() += 1;
    }

    let mut parts: Vec<_> = counts.into_iter().collect();
    parts.sort_unstable_by_key(|&(_, c)| std::cmp::Reverse(c));

    let result: i128 = parts.iter().take(3).map(|&(n, _)| n as i128).product();
    println!("{result}");
    Ok(())
}
