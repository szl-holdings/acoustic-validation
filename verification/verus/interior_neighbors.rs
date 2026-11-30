use vstd::prelude::*;

verus! {

/// Each interior point contributes its immediate left and right samples.
/// Lengths 0, 1, and 2 have no interior.
pub fn interior_neighbors(grid: &[i32]) -> (pairs: Vec<(i32, i32)>)
    ensures
        pairs.len() == if grid.len() >= 3 { grid.len() - 2 } else { 0 },
        forall|k: int| 0 <= k < pairs.len() ==>
            #[trigger] pairs[k] == (grid[k], grid[k + 2]),
{
    let mut pairs = Vec::new();
    let n = grid.len();
    if n < 3 {
        return pairs;
    }
    let mut i: usize = 1;
    while i < n - 1
        invariant
            3 <= n == grid.len(),
            1 <= i <= n - 1,
            pairs.len() == i - 1,
            forall|k: int| 0 <= k < pairs.len() ==>
                #[trigger] pairs[k] == (grid[k], grid[k + 2]),
        decreases n - 1 - i,
    {
        let left = grid[i - 1];
        let right = grid[i + 1];
        pairs.push((left, right));
        i += 1;
    }
    pairs
}

}

fn main() {
    assert_eq!(interior_neighbors(&[]), vec![]);
    assert_eq!(interior_neighbors(&[7]), vec![]);
    assert_eq!(interior_neighbors(&[7, 8]), vec![]);
    assert_eq!(interior_neighbors(&[7, 8, 9]), vec![(7, 9)]);
    assert_eq!(
        interior_neighbors(&[i32::MIN, 7, 0, i32::MAX, -2]),
        vec![(i32::MIN, 0), (7, i32::MAX), (0, -2)]
    );
    println!("5 runtime cases passed");
}
