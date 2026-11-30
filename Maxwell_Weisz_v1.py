import math
import random

def play(n, hist, lw, lc, y):
    total = sum(hist)

    # Early rounds: not enough data to estimate anything yet
    if total < 20 * n:
        return random.randint(0, 10)

    # Estimated probability that one other player picks each number (with smoothing)
    p = [(h + 0.5) / (total + 50.0) for h in hist]

    # Expected number of OTHER players choosing each number
    lam = [(n - 1) * pk for pk in p]

    # Probability that we win if we choose k
    win = []
    no_unique_below = 1.0      # P(no smaller number is unique among the others)
    for k in range(100):
        win.append(math.exp(-lam[k]) * no_unique_below)
        no_unique_below *= 1.0 - lam[k] * math.exp(-lam[k])

    # Choose randomly (weighted by win probability) among near-best numbers
    best = max(win)
    options = [k for k in range(100) if win[k] >= 0.8 * best]
    weights = [win[k] for k in options]
    return random.choices(options, weights)[0]
