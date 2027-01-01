# Table Management

This repository is designed primarily for headless use through the Python API or
CLI. The Tkinter interface is extremely basic and exists only as a local testing
aid; it is not intended as a complete or production-ready user interface.

## Structure and Installation

The `restaurant-management-app` folder is the complete project. `__init__.py`
exports `plan_tables` and `load_tables` for server integration.
You can copy the folder next to `server.py`, or install it in the
server's Python environment with

```sh
python3 -m pip install -e /path/restaurant-management-app
```

For local startup, enter the folder and run `python3 main.py`.
No external libraries are required by the planner. The GUI requires
Tkinter to be available in the Python installation.

## Integration with an External Application

Copy the folder as a subpackage of your application. The Python folder
name must be a valid identifier, for example
`restaurant-management-app`.

```python
from restaurant-management-app import plan_tables

reservations = [
    {"id": "p101", "number_of_people": 6, "table_id": 4},
    {"id": "p102", "number_of_people": 8},
]
plan = plan_tables(reservations, unavailable=[7])
# Return the plan as JSON from your route.
```

Pass IDs and previous assignments from the database on every call.
`table_id` is optional and may be null. Reservation IDs are unique strings,
and table IDs are positive integers. The planner does not modify the inputs
and saves nothing. The server decides when to persist `assignments` and
handles concurrent requests.

The response contains:

- `assignments` maps reservation ID to table ID or null.
- `tables` contains the floor plan with original coordinates, availability,
  occupancy, free chairs, and IDs of associated reservations.
- `unassigned` and `moved` are lists of reservation IDs. A previously
  assigned group that is now unassigned also appears in `moved`.
- `optimal` indicates whether the search proved optimality. `states` counts
  explored states.

Each group occupies only one table. Multiple groups may share a table within
its capacity. The objective order is to minimize unseated groups, then
changed previous assignments, then the sum of table preference ranks.
Lower `room_priority` and `table_priority` values indicate greater
preference; if absent, the bar and larger tables keep the default priority.
The search is limited to 50,000 states, configurable with `max_states`.
If the limit is reached, the best plan found is returned with
`optimal=False`.

To change the floor plan, pass `tables=list_of_dictionaries`. Capacity comes
from `chairs`; occupancy is calculated from assigned guests, not from the
table configuration. The supplied reservations must belong to the same
service and include every group to consider. `unavailable` contains IDs of
closed tables. The `available=False` floor-plan field is also supported.
For each table, you can also pass `room_priority` and `table_priority`,
non-negative integers used to order rooms first and tables within them
second.

## Local Startup

```sh
python3 main.py
python3 main.py --headless reservations.json
python3 main.py --headless - < reservations.json
python3 -m unittest test_planner
```

The headless file contains a JSON list of reservations in the format above.
Starting without options opens the existing Tkinter GUI, which keeps its
local workflow and does not use the new optimizer. The server integration
must call `plan_tables`. The default floor-plan path is relative to the
module; `--tables` is also available to the CLI.
