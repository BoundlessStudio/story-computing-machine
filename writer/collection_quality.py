"""Keep individual-story strengths when a resemblance is minor."""
from itertools import combinations

from engine import digest


def choose(pid, cards, matches, votes, incumbent):
    faithful = [k for k, card in cards.items() if not card["failure"].strip()] or list(cards)
    burden = {k: sum(3 if h["level"] == "close" else 1 for h in hits) for k, hits in matches.items()}
    if incumbent in faithful:
        # A single broad resemblance does not dislodge a strong story.
        better = [k for k in faithful if burden[k] <= burden[incumbent] - 2]
        if not better:
            return incumbent
    else:
        better = faithful
    best = min(burden[k] for k in better)
    options = [k for k in better if burden[k] <= best + 1]
    # Read support from all the same-prompt matchups, including the incumbent.
    wins = {k: 0 for k in cards}
    support = {k: 0 for k in cards}
    for slot, _ in enumerate(combinations(sorted(cards), 2)):
        choices = []
        for order in (1, 2):
            vote = votes["plain", pid, slot, order]
            if vote["eligible"]:
                choices.append(vote["candidate"])
                support[vote["candidate"]] += 1
        if len(choices) == 2 and choices[0] == choices[1]:
            wins[choices[0]] += 1
    winner = min(options, key=lambda k: (-wins[k], -support[k], burden[k], digest(pid + "\n" + k)))
    return incumbent if incumbent in faithful and not support[winner] else winner
