"""Unique number game strategy (version 2).

Idea: model every opponent separately from its recent choices, work out the
probability that each number would win for us, and pick randomly among the
numbers that are (almost) the best.  Pure Python: only math and random.
"""
import math
import random

DECAY = 0.995 # memory: an observation loses 0.5% of its weight every round
PRIOR = 3.0 # strength of the prior that pulls each player toward the crowd
SMOOTH = 0.05 # tiny pseudo-count so no number ever has probability exactly 0
RATIO = 0.95 # randomise among numbers within 95% of the best win probability
WARMUP = 3 # rounds of observation before we trust the model


def make_play(decay=DECAY, prior_strength=PRIOR, ratio=RATIO):
    # The keyword arguments only matter for experiments; the submitted `play` uses the defaults.
    # All state lives inside this function, so each call to make_play() gives
    # an independent strategy (useful for testing several copies against each other).
    st = {"n": None}

    def reset(n):
        st.update(
            n=n, rounds=0, last_total=0,
            w=1.0,                                # weight given to the newest round
            c=[[0.0] * 100 for _ in range(n)],    # c[j][k]: weighted count of player j choosing k
            C=[0.0] * n,                          # C[j]: total weight for player j
            P=[0.0] * 100,                        # P[k]: same counts pooled over all players
            Ptot=0.0,
        )

    def learn(n, lc, y):
        # Record last round's choices. Instead of shrinking all old counts every
        # round, we give each NEW observation a slightly larger weight: the
        # probabilities come out identical but the work is much smaller.
        w = st["w"]
        for j in range(n):
            if j != y:                            # our own choices are not "opponent behaviour"
                x = min(99, max(0, int(lc[j])))
                st["c"][j][x] += w
                st["C"][j] += w
                st["P"][x] += w
                st["Ptot"] += w
        w /= decay
        if w > 1e100:                             # rescale occasionally to avoid overflow
            f = 1.0 / w
            for j in range(n):
                st["c"][j] = [v * f for v in st["c"][j]]
                st["C"][j] *= f
            st["P"] = [v * f for v in st["P"]]
            st["Ptot"] *= f
            w = 1.0
        st["w"] = w
        st["rounds"] += 1

    def choose(n, y):
        w = st["w"]
        prior = prior_strength * w
        Ptot, P, c, C = st["Ptot"], st["P"], st["c"], st["C"]
        denom_pop = Ptot + 100 * SMOOTH * w
        others = [j for j in range(n) if j != y]

        win = []          # win[k] = P(we win | we choose k)
        no_unique_below = 1.0
        for k in range(100):
            pop_k = (P[k] + SMOOTH * w) / denom_pop        # how popular k is overall
            q = 1.0       # P(nobody else chooses k)
            s = 0.0       # will equal sum_j p_jk / (1 - p_jk)
            for j in others:
                # player j's probability of k: own history, shrunk toward the crowd
                p = (c[j][k] + prior * pop_k) / (C[j] + prior)
                if p > 0.999:
                    p = 0.999
                q *= 1.0 - p
                s += p / (1.0 - p)
            win.append(q * no_unique_below)
            # q*s = P(exactly one other player chooses k), i.e. k is unique among the others
            no_unique_below *= 1.0 - q * s
            if q > 0.999:     # nobody will pick k, so no larger number can do better
                break

        best = max(win)
        options = [k for k in range(len(win)) if win[k] >= ratio * best]
        return random.choices(options, [win[k] for k in options])[0]

    def play(n, hist, lw, lc, y):
        try:
            total = sum(hist)
            if st["n"] != n or total < st["last_total"]:   # a new game has started
                reset(n)
            if total > st["last_total"]:                   # a new round has been played
                learn(n, lc, y)
                st["last_total"] = total
            if st["rounds"] < WARMUP:
                return random.randint(0, 8)
            return choose(n, y)
        except Exception:
            # Never crash: a crash would disqualify us
            return random.randint(0, 10)

    return play


play = make_play()
