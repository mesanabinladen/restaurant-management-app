"""Headless table planning. Coordinates retain the units from tables.json."""
import json
from pathlib import Path


def load_tables(path=None):
    path = Path(path) if path is not None else Path(__file__).with_name("tables.json")
    with path.open(encoding="utf-8") as file:
        return json.load(file)


def plan_tables(reservations, tables=None, *, unavailable=(), max_states=50000):
    """Return a JSON-serializable plan without modifying the inputs.

    Reservations require a unique string 'id' and positive integer
    'number_of_people'. Optional 'table_id' is the previous assignment.
    Each group sits at one table. Tables may host multiple groups.
    Minimize unassigned groups, then changed previous assignments, then
    the sum of table preference ranks. Lower 'room_priority' and
    'table_priority' values are preferred; defaults keep bar and larger
    tables first.
    Search is bounded by max_states; inspect 'optimal' before assuming
    the global optimum was proven.
    """
    if tables is None:
        tables = load_tables()
    if type(max_states) is not int or max_states < 1:
        raise ValueError("max_states must be a positive integer")
    def positive(n):
        return type(n) is int and n > 0
    table_ids = set()
    for t in tables:
        if not positive(t.get("id")) or t["id"] in table_ids or not positive(t.get("chairs")):
            raise ValueError("Tables require unique positive integer ids and positive chairs")
        for field in ("room_priority", "table_priority"):
            if field in t and (
                type(t[field]) is not int or t[field] < 0
            ):
                raise ValueError(f"{field} must be a non-negative integer")
        table_ids.add(t["id"])
    blocked = set(unavailable)
    if not blocked <= table_ids:
        raise ValueError("Unknown unavailable table")
    ordered = sorted(
        tables,
        key=lambda t: (
            t.get("room_priority", int(t.get("room") != "bar")),
            t.get("table_priority", -t["chairs"]),
            t["id"],
        ),
    )
    active = [t for t in ordered if t["id"] not in blocked and t.get("available", True)]
    index = {t["id"]: i for i, t in enumerate(active)}
    groups = []
    ids = set()
    for r in reservations:
        rid = r.get("id")
        if not isinstance(rid, str) or not rid or rid in ids or not positive(r.get("number_of_people")):
            raise ValueError("Reservations require unique nonempty string ids and positive number_of_people")
        old = r.get("table_id")
        if old is not None and not positive(old):
            raise ValueError("table_id must be a positive integer or null")
        ids.add(rid)
        groups.append(dict(r))
    # Process larger groups first, with stable input ordering for ties.
    groups.sort(key=lambda r: -r["number_of_people"])
    capacities = tuple(t["chairs"] for t in active)
    best_score = (len(groups) + 1, 0, 0)
    best = None
    seen = {}
    visited = 0
    truncated = False

    def choices(r, remaining):
        old = r.get("table_id")
        n = r["number_of_people"]
        fitting = [i for i, free in enumerate(remaining) if free >= n]
        fitting.sort(key=lambda i: (active[i]["id"] != old, i))
        return fitting + [None]

    def step(r, remaining, i):
        old = r.get("table_id")
        tid = active[i]["id"] if i is not None else None
        delta = (int(i is None), int(old is not None and old != tid), i if i is not None else 0)
        if i is None:
            return remaining, delta
        updated = list(remaining)
        updated[i] -= r["number_of_people"]
        return tuple(updated), delta

    # Seed with a complete greedy plan even when the search budget is tiny.
    remaining = capacities
    seed = []
    score = (0, 0, 0)
    for r in groups:
        i = choices(r, remaining)[0]
        remaining, delta = step(r, remaining, i)
        score = tuple(a + b for a, b in zip(score, delta))
        seed.append(i)
    best, best_score = seed, score

    # Iterative DFS avoids recursion limits for large reservation lists.
    stack = [(0, capacities, (0, 0, 0), ())]
    while stack:
        pos, remaining, score, path = stack.pop()
        if score >= best_score:
            continue
        if pos == len(groups):
            best, best_score = path, score
            continue
        key = (pos, remaining)
        if key in seen and seen[key] <= score:
            continue
        if visited >= max_states:
            truncated = True
            break
        seen[key] = score
        visited += 1
        r = groups[pos]
        for i in reversed(choices(r, remaining)):
            next_remaining, delta = step(r, remaining, i)
            next_score = tuple(a + b for a, b in zip(score, delta))
            if next_score < best_score:
                stack.append((pos + 1, next_remaining, next_score, path + (i,)))

    assignments = {}
    moved = []
    unassigned = []
    occupancy = {t["id"]: 0 for t in ordered}
    for r, i in zip(groups, best):
        tid = active[i]["id"] if i is not None else None
        assignments[r["id"]] = tid
        if tid is None:
            unassigned.append(r["id"])
        else:
            occupancy[tid] += r["number_of_people"]
        if r.get("table_id") is not None and r["table_id"] != tid:
            moved.append(r["id"])
    rendered = []
    for t in ordered:
        rendered.append({**t, "available": t["id"] in index,
                         "occupied": occupancy[t["id"]],
                         "free_chairs": t["chairs"] - occupancy[t["id"]],
                         "reservation_ids": [rid for rid, tid in assignments.items() if tid == t["id"]]})
    return {"assignments": assignments, "tables": rendered, "unassigned": unassigned,
            "moved": moved, "optimal": not truncated, "states": visited}
