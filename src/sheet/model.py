"""Small orders on big sheets: what does each way of planning cost?"""

import math

MASK = 0xFFFFFFFF


class Luck:
    """The same small random generator as in web/model.js."""

    def __init__(self, seed):
        self.s = seed * 2654435761 & MASK

    def u(self):
        self.s = self.s + 0x6D2B79F5 & MASK
        t = self.s
        t = (t ^ t >> 15) * (t | 1) & MASK
        t = (t ^ t + ((t ^ t >> 7) * (t | 61) & MASK)) & MASK
        return ((t ^ t >> 14) & MASK) / 4294967296

    def between(self, a, b):
        return a + int(self.u() * (b - a + 1))


def new_orders(c, r, day, number):
    k, p, end = 0, r.u(), math.exp(-c["orders"])
    while p > end:
        k += 1
        p *= r.u()
    out = []
    for i in range(k):
        n = r.between(*c["pieces"])
        a, b = 10 * r.between(c["long"][0] // 10, c["long"][1] // 10), 10 * r.between(c["short"][0] // 10, c["short"][1] // 10)
        out.append({"id": number + i, "n": n, "a": max(a, b), "b": min(a, b), "due": day + r.between(*c["due"])})
    return out


def place(c, orders, lengths):
    """Put all pieces on sheets, in columns from the left. lengths: leftovers to use first. Long pieces go first."""
    parts = sorted(((o["a"], o["b"], o["id"]) for o in orders for _ in range(o["n"])), key=lambda p: (-p[0], -p[1], p[2]))
    sheets = [{"length": s, "new": False, "cols": [], "parts": []} for s in sorted(lengths)]
    for a, b, who in parts:
        spot = None
        for s in sheets:
            for col in s["cols"]:
                if a <= col[1] and col[2] + b <= c["height"]:
                    spot = (s, col)
                    break
            if spot:
                break
            x = sum(col[1] + c["gap"] for col in s["cols"])
            if x + a <= s["length"]:
                col = [x, a, 0]
                s["cols"].append(col)
                spot = (s, col)
                break
        if not spot:
            col = [0, a, 0]
            s = {"length": c["length"], "new": True, "cols": [col], "parts": []}
            sheets.append(s)
            spot = (s, col)
        s, col = spot
        s["parts"].append({"x": col[0], "y": col[2], "a": a, "b": b, "id": who})
        col[2] += b + c["gap"]
    return [s for s in sheets if s["parts"]]


def used(s):
    """How far the pieces reach from the left edge."""
    return max(p["x"] + p["a"] for p in s["parts"])


def area(parts):
    return sum(p["a"] * p["b"] for p in parts) / 1e6


def choose(c, how, queue, shelf, day):
    """Which orders to cut today. An empty list means wait."""
    if how == "none" or not queue:
        return list(queue)
    first = sorted(queue, key=lambda o: (o["due"], o["id"]))
    must = [o for o in first if o["due"] <= day] if how == "due" else []
    sheets = place(c, first, shelf)
    fill = area(sheets[-1]["parts"]) * 1e6 / (sheets[-1]["length"] * c["height"])
    if not must and len(sheets) == 1 and fill < c["full"]:
        return []
    take = must or first[:1]
    room = len(place(c, take, shelf))
    for o in first:    # fill up the same sheets with orders that could still wait
        if o not in take and len(place(c, [*take, o], shelf)) <= room:
            take.append(o)
    return take


def cut(c, keep, queue, shelf):
    """Cut everything. Gives the sheets, the new shelf and the square metres of steel bought and thrown away."""
    sheets = place(c, queue, shelf if keep else [])
    left = list(shelf)
    bought = waste = 0.0
    h = c["height"] / 1000
    for s in sheets:
        if s["new"]:
            bought += s["length"] / 1000 * h
        else:
            left.remove(s["length"])
        rest = s["length"] - used(s) - c["gap"]
        if not (keep and rest >= c["smallest"]):
            rest = 0
        else:
            left.append(rest)
        s["rest"] = rest
        waste += (s["length"] - rest) / 1000 * h - area(s["parts"])
    left.sort(reverse=True)
    waste += sum(left[c["shelf"]:]) / 1000 * h
    return sheets, left[: c["shelf"]], bought, waste


def run(c, plan, seed=1, days=None):
    p, r, days = c["plans"][plan], Luck(seed), days or c["days"]
    queue, shelf, t = [], [], {"steel": 0.0, "waste": 0.0, "parts": 0.0, "late": 0, "orders": 0, "late_orders": 0, "sheets": 0, "waited": 0}
    for day in range(days):
        for o in new_orders(c, r, day, t["orders"]):
            queue.append({**o, "in": day})
            t["orders"] += 1
        take = choose(c, p["wait"], queue, shelf if p["keep"] else [], day)
        if take:
            sheets, shelf, bought, waste = cut(c, p["keep"], take, shelf)
            t["steel"] += bought
            t["waste"] += waste
            t["sheets"] += len(sheets)
            t["parts"] += sum(area(s["parts"]) for s in sheets)
            for o in take:
                d = max(0, day - o["due"])
                t["late"] += d
                t["late_orders"] += d > 0
                t["waited"] += day - o["in"]
            queue = [o for o in queue if o not in take]
    money = t["waste"] * c["steel"] * (1 - c["scrap"]) + t["late"] * c["late"] + t["sheets"] * c["setup"]
    n = t["orders"] - len(queue)
    return {"waste": 100 * t["waste"] / (t["waste"] + t["parts"]), "late": 100 * t["late_orders"] / n, "waited": t["waited"] / n, "sheets": 100 * t["sheets"] / n, "cost": money / n, "steelcost": t["waste"] * c["steel"] * (1 - c["scrap"]) / n, "latecost": t["late"] * c["late"] / n, "setupcost": t["sheets"] * c["setup"] / n}
