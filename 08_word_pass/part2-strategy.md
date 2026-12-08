# Strategy for part 2.

The algorithm for extending the seed is: on step N (N = 1, 2, 3, ...), take
N letters from seed S, starting at the Nth letter, reverse them, and stick
them to the end of seed string S.

## Let's not be naive

It's clear that the naive approach from part 1 won't work. The seed offset
is massive! And something like a sliding window would not work here
(ignoring the computation required for sliding the window). We would have to
omit the no longer needed letters in the seed from the left side. Since the
left boundary increments by 1, while the right boundary increments by N, the
seed length would quickly blow up our memory. Therefore I'm looking into a
computational route to solve the password.

## Explore the algorithm manually

> I'm a coder, and I rather have N start at zero. From here on, N will
> be seen as zero-based. Step 1 in the algorithm is N = 0.

**Work to perform at a given N**

Take the substring:
```text
  N = 0: S = "abcdefghijklm" -> take S[N .. N+1] -> "a"
  N = 1: S = "abcdefghijklm" -> take S[N .. N+2] -> "bc"
  N = 2: S = "abcdefghijklm" -> take S[N .. N+3] -> "cde"
  N = 3: S = "abcdefghijklm" -> take S[N .. N+4] -> "defg"
  ... etc ...

  Generic formula: substring(S, N) = S[N .. N+N+1] = S[N .. 2N+1]
```

The password starts at a gazillion characters in, so we can never build the
full seed string. Instead, we can probably do some backtracking to compute
for any position, where its character was copied from, and repeat until we
land inside the seed. Position computation (assuming a method can be found,
and I think that's possible, since this is Advent of Code :-) is likely a
lot friendlier.

## Exploring backtracking

Let's start with a small one. S = "abc", seed length L = 3.
When expanding the seed, we get:

```text
  block |   0   | 1  |  2  |   3   |     4      |       5        |
  index | 0 1 2 | 3  | 4 5 | 6 7 8 | 9 10 11 12 | 13 14 15 16 17 | ...
  char  | a b c | a  | c b | c a c | c  b  c  a |  c  a  c  b  c | ...

  step N=0: S[0..1] = "a"     reversed "a"     -> block 1 (3..3)
  step N=1: S[1..3] = "bc"    reversed "cb"    -> block 2 (4..5)
  step N=2: S[2..5] = "cac"   reversed "cac"   -> block 3 (6..8)
  step N=3: S[3..7] = "acbc"  reversed "cbca"  -> block 4 (9..12)
  step N=4: S[4..9] = "cbcac" reversed "cacbc" -> block 5 (13..17)
```

No shit sherlock observation: every new block of added seed data has exactly
one more letter than the block before it.

Each block `n` starts at some position. E.g. block n=3 starts at position 6,
while n=5 starts at position 13. Block 0 holds L = 3 letters. Blocks 1..n
together hold 1 + 2 + 3 + ... + n letters. In a diagram:

```text
        n  This is a triangle, so we can use a formula for this.
       .n  n = 1 -> area 1 * (1+1) / 2 = 1
      ..n  n = 2 -> area 2 * (2+1) / 2 = 3 
    3...n  n = 3 -> area 3 * (3+1) / 2 = 6 
   23...n 
  123...n  Formula: number_of_letters(n) = n * (n+1) / 2 
```

This formula is valid for any L, because the length of the seed has no
influence on the N+1 increment. What does differ is the length of the
block n = 0 (the seed), which has length L. So a full formula for the
total number of letters is:

```text
  total_letters(n) = L + n * (n+1) / 2

  Check:
  n = 1 -> letters = 3 + 1 * (1+1) / 2 = 3 + 1*2/2 = 4
  n = 2 -> letters = 3 + 2 * (2+1) / 2 = 3 + 2*3/2 = 6
  n = 3 -> letters = 3 + 3 * (3+1) / 2 = 3 + 3*4/2 = 9
  n = 4 -> letters = 3 + 4 * (4+1) / 2 = 3 + 4*5/2 = 13
  n = 5 -> letters = 3 + 5 * (5+1) / 2 = 3 + 5*6/2 = 18
```

These all match the blocks diagram from above, we've got a working formula.
We can use this to create a formula for finding the start and end positions
of a block.

```text
  start_of_block(n) = L + (n-1) * n / 2 
  end_of_block(n) = L + n * (n+1) / 2 - 1

  Check:
  n = 1 -> [3 .. 3]
  n = 2 -> [4 .. 5]
  n = 3 -> [6 .. 8]
  n = 4 -> [9 .. 12]
  n = 5 -> [13 .. 17]
```

What I would like to find though, is the reverse: given a position, what is
that start of the block that we are in? For example, given position 7, we
are in block 3 that starts at position 6.

Here some check cases to work with later on:

```text
  block |   0   | 1  |  2  |   3   |     4      |       5        |
  index | 0 1 2 | 3  | 4 5 | 6 7 8 | 9 10 11 12 | 13 14 15 16 17 | ...
                               ^     ^                         ^
                              pos1  pos2                      pos3
```

Given a position `x`, we want to find the block that contains that
position. Given the earlier start - end position formulas:

Position `x` is in block n when:

```text
  start_of_block(n) <= x <= end_of_block(n)

  Lower bound:
    x >= L + (n-1) * n / 2
    2x >= 2L + n^2 - n
    2L + n^2 - n - 2x <= 0

  Upper bound:
    x <= L + n * (n+1) / 2 - 1
```

The lower bound holds for block n and for every block before it, so the
block that contains x is the largest n that meets the lower bound. The upper
bound then holds automatically: if x were past the end of block n, it would
be at or past the start of block n+1, and n would not be the largest.

What we're looking for is the max n with:

```text
  2L + n^2 - n - 2x <= 0
  n^2 - n <= 2(x - L)
  4n^2 - 4n + 1 <= 8(x - L) + 1
  (2n - 1)^2 <= 8(x - L) + 1
  2n - 1 <= sqrt(8(x - L) + 1)
  2n <= sqrt(8(x - L) + 1) + 1
  n <= (sqrt(8(x - L) + 1) + 1) / 2
```

Let's test what we've got here with some check cases:

```text
  n <= (sqrt(8(x − L) + 1) + 1) / 2

  x = 3 => 1.0
  -----------------------------------
  x = 4 => 2.0
  x = 5 => 2.5615528128088303
  -----------------------------------
  x = 6 => 3.0
  x = 7 => 3.3722813232690143
  x = 8 => 3.7015621187164243
  -----------------------------------
  x = 9 => 4.0
  x = 10 => 4.274917217635375
  x = 11 => 4.531128874149275
  x = 12 => 4.772001872658765
  -----------------------------------
  x = 13 => 5.0
  x = 14 => 5.216990566028302
  x = 15 => 5.424428900898052
  x = 16 => 5.623475382979799
  x = 17 => 5.815072906367325
  -----------------------------------
  x = 18 => 6.0
  x = 19 => 6.178908345800274
  x = 20 => 6.352349955359813
  x = 21 => 6.520797289396148
  x = 22 => 6.68465843842649
  x = 23 => 6.84428877022476
  -----------------------------------
  x = 24 => 7.0
  ... etc
```

Wooh! That is a nice catch. With the upper bound, we already can find
the actual block by rounding the found value of `n` down. Written in
a Python function, we get:

```python
  from math import sqrt

  def find_block_for_position(x, seed_length) -> int:
    return int((sqrt(8 * (x-seed_length) + 1) + 1) / 2)
```

Check it:

```python3
  >>> L = 3
  >>> [find_block_for_position(x, seed_length=L) for x in range(L, 20)]
  [1, 2, 2, 3, 3, 3, 4, 4, 4, 4, 5, 5, 5, 5, 5, 6, 6]

  >>> L = 4
  >>> [find_block_for_position(x, L) for x in range(L, 20)]
  [1, 2, 2, 3, 3, 3, 4, 4, 4, 4, 5, 5, 5, 5, 5, 6]

```

Looks good! This is a nice building block. Time for the next chapter.

## Block found, find our position inside the block

We know the block. But at what pos `k` are we inside the block?

```text
  n |   0   | 1  |  2  |   3   |     4      |       5        |
  x | 0 1 2 | 3  | 4 5 | 6 7 8 | 9 10 11 12 | 13 14 15 16 17 | ...
  k | 0 1 2 | 0  | 0 1 | 0 1 2 | 0 1  2  3  | 0  1  2  3  4  |
```

We found `n` earlier, so we can find the start of the block using the
formula that was derived earlier for the start of a block `n`:

```text
  start_of_block = L + (n-1) * n / 2 
  k = x - start_of_block

  Example:
  x = 11
  n = 4 (based on earlier derived function)
  start_of_block = 3 + (4-1) * 4 / 2 = 3 + 12/2 = 9
  k = x - start_of_block = 11 - 9 = 2
```

Looking at the fragment for block n = 4:

```text
         x
  | n=4  |     |
  | 9 10 11 12 |
  | 0 1  2  3  |
         |
         k
```

The computations match the expectations :-) Combining formulas:

```text
  start_of_block = L + (n-1) * n / 2 
  k = x - start_of_block

  k = x - (L + (n-1) * n / 2)
  k = x - L - (n-1) * n / 2

  Check:
  k = 11 - 3 - (4-1) * 4 / 2 = 11 - 3 - 12/2 = 2 <- correct!
```

## Find a backtracking formula

Okay, a lot of typing so far, but we're getting to the interesting
part, where I want to see how backtracking back to the seed string
would work. Let's see if I can spot the pattern.

```text
    n |   0   | 1  |  2  |   3   |     4      |       5        |
    x | 0 1 2 | 3  | 4 5 | 6 7 8 | 9 10 11 12 | 13 14 15 16 17 | ...
    k | 0 1 2 | 0  | 0 1 | 0 1 2 | 0 1  2  3  | 0  1  2  3  4  |
 char | a b c | a  | c b | c a c | c b  c  a  | c  a  c  b  c  |

         block       rev from     from blocks
    n=1 S[3..3]   => S[0..0]      n 0 => n 0
    n=2 S[4..5]   => S[2..1]      n 0 => n 0
    n=3 S[6..8]   => S[4..2]      n 2 => n 0
    n=4 S[9..12]  => S[6..3]      n 3 => n 1
    n=5 S[13..17] => S[8..4]      n 3 => n 2
```

The most interesting pattern is the reverse from. Looking at it, I
bet the reader can predict what the source range would be for filling
the block [18..23] (i.e. [10..5]). And this makes perfect sense, and
could have been found by pure intuition, visualising what happens
(basically, what I did above).

Based on this finding, we can state the formula:

```text
  S[start_of(n) .. end_of(n)] = S[2n-2 .. n-1]

  Check:
  n = 1 => S[0 .. 0]
  n = 2 => S[2 .. 1]
  n = 3 => S[4 .. 2]
  n = 4 => S[6 .. 3]
  n = 5 => S[8 .. 4]

  We got a match, this formulat is useful.
```

The reversed source ranges from position `2n-2` to `n-1` inclusive.
These are copied into block n from positions `k=0` to `k=n-1` 
In an attempt at a clarifying diagram:

```text
    source:   S[n-1]  S[n]  ...  S[2n-3]  S[2n-2]
                 \      \          /        /
                  `------`--------'--------'
                          reversed
                  .------.--------.--------.
                 /      /          \        \
    block n:   k=0    k=1   ...   k=n-2    k=n-1
```

This is nice. What we can see here, is that there is a clean mapping
between the two. Offset k in the block holds the character from:

```text
  x' = (2n-2) - k   (braces only for a clear pointer to S[2n-2])

  Check: block n = 4 => uses seed S[6 .. 3]
  k = 0 -> x' = (2*4-2) - 0 = 6
  k = 1 -> x' = (2*4-2) - 1 = 5
  k = 2 -> x' = (2*4-2) - 2 = 4
  k = 3 -> x' = (2*4-2) - 3 = 3
```

Nice, further progress. Given a position `x` using a seed of length `L`, we
can find in what block `n` it lives and at what position `k` inside that
block. And using the last formula from above, we can find the projected
position x' in the seed where we can find the character that was copied from
the source.

*pops open a beer*

## Keep jumping backward

Next step: keep jumping till we hit solid ground!

In the above code, we transformed x -> x', but x' might not yet be known.
Let's visualize what we're actually looking at here: we only really know the
base seed at the start, the rest is really unknown. But by applying the
above transformations, we can find the letter that would have been copied,
had we created the full seed:

```text
    n |   0   | 1  |  2  |   3   |     4      |       5        |
    x | 0 1 2 | 3  | 4 5 | 6 7 8 | 9 10 11 12 | 13 14 15 16 17 | ...
    k | 0 1 2 | 0  | 0 1 | 0 1 2 | 0 1  2  3  | 0  1  2  3  4  |
 char | a b c | ?  | ? ? | ? ? ? | ? ?  ?  ?  | ?  ?  ?  ?  ?  |
          |            |                                 |
        x''<-(2n-2-k)--x'<-----------(2n-2-k)------------x

 x = 16, k = 3, n = 5 => x' = 2*5 - 2 - 3 = 5
 x' = 5, k = 1, n = 2 => x'' = 2*2 - 2 - 1 = 1

 At this point, the position x'' = 1 falls inside group n = 0, in
 which we know the source letters from the seed. So here we can
 stop jumping around.
```

So in 2 jumps, we found that position 16 would have gotten its letter from
position 1, which is a `b`. And great relief: when you look at the earlier
gathered data, positions 5 (x') and 16 (x) both contain a letter `b` indeed
when actually building the seed.

**Grrreat success!** Based on the input data, we can now write the code that
resolves a random seed position into its corresponding letter, without
having to fully construct the seed.

In code, using all gathered formulas:

```python3
def backtrace_seed_letter(x: int, seed: str) -> str: 
    L = len(seed)
    while x >= L:

        # Note: in the final version, I switched to 
        #   n = (isqrt(8 * (x - L) + 1) + 1) // 2
        # This works up to higher numbers than sqrt() (which is only
        # correct up to 2**53).  

        n = floor((sqrt(8 * (x - L) + 1) + 1) / 2)
        k = int(x - L - (n - 1) * n / 2)
        x = 2*n - 2 - k
    return seed[x]
```

And a quick test using this function:

```python3
>>> " ".join((backtrace_seed_letter(x, "abc") for x in range(18)))
'a b c a c b c a c c b c a c a c b c'
```

## Looks like we've got a winner

This produces the expected first 18 seed characters. Time to put in
a real test, to see if the example password can be generated.

```python3
>>> seed = "abcde"
>>> start = 60 + 100_000_000_000_000
>>> end = start + 8
>>> for x in range(start, end):
...     print(end=backtrace_seed_letter(x, seed))
... print()
...
debcaacc
```

Not the expected `edebcaac`, but very close. An off-by-one error, which
lies in my comment at the very top of the document, about zero-indexed
positioning :-) Let's give this another try with the off-by-one fixed
(since the password start from the input is 1-indexed).

```python3
>>> for x in range(start-1, end-1):
...     print(end=backtrace_seed_letter(x, seed))
... print()
...
edebcaac
```

**Score!!**

Check out [part2.py](./part2.py) for the final result.

