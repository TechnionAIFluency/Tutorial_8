# SkyDrop delivery planner: spec

This file is the source of truth. The code follows the spec, and the tests check the code **against the spec**.
If the code and the spec disagree, the code is wrong (or the spec needs a change, agreed by the team first).

## Goal

Before a drone takes off, answer one question: **can it fly this delivery and come back safely?**
The dispatcher types the distance, the parcel mass and the wind, and gets a yes or no, with the numbers behind it.

## Non-goals

These are fine to want, but this tool does not do them:

- Route planning, maps, or obstacles. The route is a straight line, out and back.
- Several parcels or several stops in one flight.
- Battery ageing, temperature, or climbing and landing energy.

## Anti-goals

The tool must **never** do these:

- Say "yes" to a flight that eats into the reserve. A wrong "no" costs a delay; a wrong "yes" can drop a drone on a
  street.
- Guess a number. Every number it prints comes from the formulas below.

## Constraints

Limits we must stay inside:

- `drone.py` uses only the Python standard library.
- The drone numbers below (battery, reserve, speed, power) are fixed for this version.

## Boundary

| Input | Unit | Allowed |
| --- | --- | --- |
| `distance` | km, one way | more than 0 |
| `payload` | kg | from 0 up to **and including** 3.0 |
| `headwind` | m/s, on the way out | from 0 up to (not including) 15 |

The drone, fixed for this version:

| Constant | Value |
| --- | --- |
| Battery | 500 Wh |
| Reserve | 20% of the battery = 100 Wh |
| Airspeed | 15 m/s |
| Power, empty | 400 W |
| Extra power per kg of payload | 80 W |

## Success criteria

Each criterion has an ID. A test that checks a criterion puts the ID in its name, for example `test_sc2_...`.

### SC1: energy of a round trip

- Power while flying = 400 W + 80 W × payload (kg).
- Ground speed = airspeed − headwind. Time of a leg = distance ÷ ground speed.
- Energy of a leg = power × time. Energy used = energy out + energy back.
- The drone flies **out with the parcel** and **back empty**.

Example: 10 km, 2 kg, no wind → out 103.70 Wh, back 74.07 Wh, **used 177.78 Wh, left 322.22 Wh**.

### SC2: the reserve

A delivery is **feasible** only if the battery left at landing is **at least 100 Wh**.

Examples, 2 kg, no wind:

| Distance | Battery left | Feasible |
| --- | --- | --- |
| 22 km | 108.89 Wh | yes |
| 23 km | 91.11 Wh | **no** |
| 25 km | 55.56 Wh | **no** (there is still energy, but it is the reserve) |

### SC3: the payload limit

- Payload from 0 to **3.0 kg, including 3.0**, is allowed.
- More than 3.0 kg, or less than 0: refuse with `ValueError`. Do not return a plan.

### SC4: wind

- The headwind blows against the drone on the way **out**. On the way **back** the same wind is a **tailwind**:
  ground speed back = airspeed + headwind.
- Headwind below 0, or 15 m/s and above: refuse with `ValueError`.

Example: 10 km, 2 kg, headwind 5 m/s → out 155.56 Wh, back 55.56 Wh, **used 211.11 Wh, left 288.89 Wh**.

### SC5: the command line

```text
python3 drone.py --distance 10 --payload 2 [--headwind 0]
```

- It prints these lines, in this order, one decimal each:
  `distance`, `payload`, `headwind`, `energy used`, `battery left`, `reserve`, `feasible` (`yes` or `no`).
- Exit code: **0** if feasible, **1** if not feasible, **2** if the input is refused (with `error: ...` on stderr).

### SC6: the longest delivery (built in Tutorial 7)

`max_distance_km(payload_kg, headwind_ms=0)` returns the longest one-way distance, in km, for which the delivery is
still feasible (SC2).

- Accurate to 0.01 km.
- The same inputs are refused as in SC3 and SC4, with `ValueError`.
- Check: a delivery 0.01 km shorter than the returned distance is feasible; 0.1 km longer is not.

Examples:

| Payload | Headwind | Longest delivery |
| --- | --- | --- |
| 0 kg | 0 m/s | 27.00 km |
| 2 kg | 0 m/s | 22.50 km |
| 3 kg | 0 m/s | 20.77 km |
| 2 kg | 5 m/s | 18.95 km |
| 3 kg | 10 m/s | 10.00 km |

### SC7: the tool menu (the MCP server, Tutorial 8)

`skydrop_server.py` lets an agent use this planner as a tool. It is an **MCP server** named `skydrop`, made from
`templates/my_server.py`, and `.mcp.json` tells Copilot how to start it.

- `max_distance_km(payload_kg, headwind_ms=0)` runs SC6 once: the longest delivery, one way, in km, for this parcel
  and this wind. It answers in JSON: `max_distance_km` and `limits` (`max_payload_kg`, `headwind_below_ms`, read
  from the constants in `drone.py`, never typed twice). The limits come back **with** the number, so the agent never
  has to remember them.
- A refused input (SC3, SC4) comes back as JSON text, `{"error": "..."}`. It is not a crash: the agent reads it and
  tries again.
- Every call is written to `runs/calls.jsonl` (time, inputs, answer), the record you check the agent against.
- **No tool searches.** There is no "heaviest parcel" tool. Finding the heaviest parcel for a distance is the agent's
  job; the server only runs the planner, once per call.
