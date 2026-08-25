*This project has been created as part of the 42 curriculum by hbouzien.*

# Fly-in

## Description

Fly-in is a drone routing simulator. Given a map file describing a network
of zones and the connections between them, the program routes a fleet of
drones from a single start zone to a single end zone in as few simulation
turns as possible, while respecting every movement and capacity rule of
the network.

The problem is a graph problem with a scheduling problem on top of it.
Finding a route for one drone is pathfinding; moving fifteen drones at
once through zones that hold only one or two of them at a time is
scheduling. The program separates those two questions into two components
and lets a third component — the simulation engine — act as the referee
that decides, turn by turn, which of the proposed moves are legal.

The whole project is written in Python with no third-party graph library:
the graph, the pathfinding, the scheduling and the turn engine are all
implemented from scratch, as required by the subject.

## Instructions

Requirements: Python 3.10 or later.

```bash
make install                                  # install dependencies
make run                                      # run the default easy map
make run MAP=maps/hard/02_capacity_hell.txt   # run any map
make gui MAP=maps/medium/02_circular_loop.txt # run with the interface
make bench                                    # every map vs its target
make lint                                     # flake8 + mypy
make clean                                    # remove caches
```

The program can also be called directly:

```bash
python3 main.py <map_file> [--gui]
```

Without `--gui` the simulation prints one line per turn to the terminal,
in the format required by the subject, followed by the total turn count.
With `--gui` a window opens instead and the same simulation is played
back visually.

## Usage example

```
$ python3 main.py maps/medium/02_circular_loop.txt
D1-loop_a D2-loop_a
D1-loop_b D2-loop_b D3-loop_a D4-loop_a
D1-loop_b_exit_point D3-loop_b D5-loop_a
D1-exit_point
D1-goal D2-loop_b_exit_point D4-loop_b D6-loop_a
...
Total turns: 15
```

Each line lists the drones that moved during that turn. A drone that
waits is omitted from the line, and a drone that has reached the end zone
is no longer tracked. `D1-loop_b_exit_point` is a drone in flight on the
connection towards a restricted zone: it takes off on one turn and must
land on the next.

## Project structure

| File | Responsibility |
| --- | --- |
| `zone.py` | A single zone: name, coordinates, type, colour, capacity. Knows its own entry cost. |
| `connection.py` | A single connection between two zones, with its link capacity. |
| `graph.py` | The world: a registry of zones and an adjacency map of connections. |
| `map_parser.py` | Reads and validates a map file, produces a `ParseMap`. |
| `pathfinder.py` | Dijkstra over the graph, with support for excluded edges. |
| `scheduler.py` | Finds the usable routes and assigns each drone to one of them. |
| `simulation.py` | The turn engine and the referee for every movement rule. |
| `display_gui.py` | The graphical interface. |
| `main.py` | Wires everything together and handles errors. |
| `benchmark.py` | Development tool: runs every provided map against its target. |

## Technical choices

**Names as the common currency.** The graph stores zones in
`dict[str, Zone]` and connections in `dict[str, dict[str, Connection]]`,
both keyed by zone name. Every component passes names around — paths are
lists of names, drone positions are names, the output format is built
from names — and resolves a name into a full object only at the moment a
detail is needed. Zone objects were tried as dictionary keys first; that
forced every caller to hold the exact stored instance in order to ask the
graph anything, so the design moved to names.

**Cost lives on the zone, not on the edge.** The subject defines movement
cost by the type of the destination zone, so `Zone.entry_cost()` returns
it and the pathfinder queries the destination on every relaxation. This
also handles the fact that the cost of a move is not symmetric: entering
a restricted zone costs two turns while leaving it costs one.

**Blocked zones are excluded when the graph is built.** A blocked zone is
not an expensive zone, it is not a road at all, so it is registered but
receives no connections. The pathfinder therefore needs no special case
for it.

**The scheduler runs once, before the clock starts.** It computes routes
and hands each drone a route, then never participates in the turn loop
again. Waiting is not scheduled: it emerges when the referee denies a
move because a zone or a connection is full.

## Algorithm

### Pathfinding — Dijkstra

Breadth-first search finds the route with the fewest hops, which is the
wrong answer as soon as zones have different costs: a three-hop route
through two restricted zones costs five turns while a four-hop route
through normal zones costs four. Dijkstra replaces the queue with a
priority queue ordered by cost so far, which generalises the "first time
you reach a node, it is by the best route" guarantee from hops to
weights.

The implementation uses `heapq` with `(cost, zone)` tuples, a `dist`
dictionary holding the best cost known for each zone, a `parent`
dictionary for reconstructing the path backwards from the destination,
and a stale-entry check: a zone can be pushed more than once with
different costs, and only the cheapest pop is meaningful, so any pop
whose cost is worse than the recorded best is skipped. `heapq` is a
general-purpose container, not graph logic, so it does not fall under the
forbidden-library rule.

Complexity: **O((V + E) log V)**, the logarithm coming from the heap
operations. Paths are computed once, before the simulation starts, and
reused for every turn; nothing is recalculated inside the turn loop.

`solve_excluding(start, end, excluded)` is the same algorithm with one
extra line in the relaxation loop: an edge listed in `excluded` is
skipped as if it did not exist. `solve` is defined as
`solve_excluding(start, end, set())`, so there is only one implementation
to maintain.

### Scheduling — route discovery and fleet distribution

Sending every drone down the single cheapest route makes them queue in
single file, and the total turn count becomes the length of that route
plus one turn per additional drone. On a map that offers parallel routes
this wastes the network. The scheduler therefore does two things.

**Route discovery.** It calls the pathfinder repeatedly. Each time a
route is found, every edge that route uses is added to the excluded set —
in both directions, since connections are bidirectional — and the search
runs again. Edges that touch the start or the end zone are not excluded,
because every route necessarily uses them. The loop stops when no further
route can be found. On a map whose routes all pass through the same
chokepoint this correctly returns a single route and the behaviour
degrades to single file, which is the optimal strategy there.

Excluding edges rather than whole zones is deliberate. Excluding zones
would also remove convergence points such as a wide merge zone that
several routes are meant to share, and would hide routes that genuinely
exist.

**Fleet distribution.** With a set of routes in hand, drones are assigned
one at a time. For each drone, the finish time it would obtain on each
route is estimated as the cost of that route plus the number of drones
already sent down it, since drones on the same route travel in single
file. The drone is assigned to the route with the smallest estimate, and
that route's load counter is incremented so the next drone sees the
queue it would be joining. This is a greedy load balancer: cheap routes
fill up first, and once a cheap route is congested enough, a longer but
empty route becomes the better choice and drones start taking it.

Complexity: **O(P · (V + E) log V)** for discovering P routes, then
**O(D · P)** for distributing D drones — negligible next to the searches.

### Simulation — the referee

The engine advances the world one turn at a time. Each turn:

1. **Landings.** Drones that took off towards a restricted zone on the
   previous turn must arrive now; the subject forbids them from waiting
   on the connection. Their arrival is unconditional, which is safe
   because the destination slot was reserved when they took off.
2. **Intentions.** Every drone that is neither delivered nor in flight
   reports the next zone on its route.
3. **Occupancy baseline.** The engine counts the drones that are
   guaranteed to be in a zone when the turn ends: those that are not
   moving, and those that are landing. Drones that intend to move are
   deliberately not counted at their current zone — this is what
   implements the rule that a drone leaving a zone frees its capacity
   during that same turn. Drones in flight are counted in no zone at all.
4. **Link baseline.** Drones in flight occupy their connection, so they
   are counted against it.
5. **Validation.** Intentions are examined in ascending drone-id order,
   which makes the tie-break deterministic. A move is granted only if the
   connection has room and the destination zone has room; the start and
   end zones are exempt from capacity limits. Each granted move
   immediately claims a slot in both counters so the next drone sees an
   accurate picture, and each denied move puts its drone back into the
   occupancy count at its current zone, since it is now staying there. If
   the destination is a restricted zone the drone does not arrive: it
   enters the in-flight state and will land on the next turn.
6. **Application and output.** Only now are positions updated. The turn
   line is assembled from the drones that landed, moved, or took off.

Complexity per turn: **O(D)** for D drones, with dictionary lookups
throughout, so the engine handles large fleets without difficulty. Memory
is **O(V + E + D)**: the graph, one route per drone, and a handful of
per-turn dictionaries that are discarded at the end of each turn.

## Visual representation

The graphical interface (`--gui`) satisfies the visual-feedback
requirement of the subject. It drives the simulation itself, calling the
engine one turn at a time and reading the drone positions straight from
it, so what is displayed is always exactly what the engine decided rather
than a re-interpretation of the printed output.

What it shows and why it helps:

- **The network at its real coordinates.** Zones are placed using the x
  and y values from the map file, scaled to the window, so the topology
  a reader sees matches the map they wrote.
- **Zone colours from the map metadata.** The `color` tag drives the fill
  colour, with a fallback palette based on the zone type for colour names
  the interface does not recognise. Zone type and capacity are printed
  under each zone, and the start and end zones are outlined distinctly.
- **Connection capacity as line thickness**, with a numeric label when the
  capacity is greater than one, so bottlenecks are visible before the
  drones reach them.
- **Drones as numbered markers** arranged in a ring inside their zone, so
  a zone holding three drones shows three distinct markers instead of one
  stack — the state of a congested zone can be read at a glance.
- **Drones in flight drawn on the connection itself**, at its midpoint and
  with a distinct outline. This makes the two-turn cost of entering a
  restricted zone directly observable: the marker sits on the edge for
  one turn before appearing inside the zone.
- **Play, pause, step and a speed control**, plus a live counter of
  delivered and in-flight drones and the text of the current turn. Being
  able to step one turn at a time is what makes the scheduling behaviour
  legible: a viewer can watch a drone be denied, wait, and be granted the
  same move once the zone ahead clears.

## Performance

Measured with `make bench` against the reference targets from the
subject:

| Map | Drones | Routes found | Turns | Target | Result |
| --- | --- | --- | --- | --- | --- |
| Linear path | 2 | 1 | 4 | 6 | pass |
| Simple fork | 4 | 2 | 4 | 8 | pass |
| Basic capacity | 4 | 1 | 4 | 6 | pass |
| Dead end trap | 5 | 1 | 8 | 12 | pass |
| Circular loop | 6 | 1 | 15 | 15 | pass |
| Priority puzzle | 5 | 2 | 7 | 12 | pass |
| Maze nightmare | 8 | 1 | 13 | 30 | pass |
| Capacity hell | 12 | 1 | 16 | 35 | pass |
| Ultimate challenge | 15 | 1 | 26 | 45 | pass |
| The Impossible Dream | 25 | 1 | 67 | 45 | over by 22 |

All nine mandatory maps are solved at or under their target. Every map
runs in well under a hundredth of a second.

## Known limitations

- **Priority zones are not preferred in pathfinding.** The subject gives
  priority zones the same movement cost as normal zones but states that
  they should be preferred. Since Dijkstra optimises cost alone, it
  cannot distinguish them; implementing the preference would require a
  secondary sort key over equal-cost routes. This is not implemented.
- **The challenger map is over its reference record**, 67 turns against
  45. That map is explicitly optional and does not affect the grade.
  Beating it would require time-aware planning, in which each drone
  reserves the zones it will occupy at each future turn and later drones
  plan around those reservations, rather than the current approach of
  planning all routes before the clock starts.
- **Routes are not strictly disjoint.** They do not share interior edges,
  but they may share the edges leading out of the start zone and into the
  end zone, since every route needs those. Conflicts there are caught by
  the capacity checks in the simulation rather than prevented by the
  route discovery.
- **Deadlock is detected, not resolved.** The engine aborts with a clear
  error if a run exceeds a turn ceiling. It has no mechanism for backing
  a drone out of a corridor to break a symmetric wait.

## Resources

- Red Blob Games, *Introduction to A\**:
  <https://www.redblobgames.com/pathfinding/a-star/introduction.html> —
  the interactive explanations of graph representation, breadth-first
  search and Dijkstra used while learning the algorithms.
- Stern et al., *Multi-Agent Pathfinding: Definitions, Variants, and
  Benchmarks* (SoCS 2019) — the standard vocabulary for the multi-drone
  problem: vertex conflicts, edge conflicts, makespan.
- Silver, *Cooperative Pathfinding* (AIIDE 2005) — the reservation-table
  approach, read as background on what a time-aware scheduler would
  look like.
- *JAIR Special Track on Multi-Agent Path Finding*:
  <https://www.jair.org/index.php/jair/SpecialTrack-MAPF> — the collected
  research on the problem this project is a small instance of.
- Felner et al., *Multi-Agent Path Finding — An Overview*:
  <https://www.researchgate.net/publication/336611576_Multi-Agent_Path_Finding_-_An_Overview>
  — a survey of the problem variants and the main families of solvers.
- Karimov, *What is the role of Python's `__hash__` and `__eq__` methods?*:
  <https://elshad-karimov.medium.com/what-is-the-role-of-pythons-hash-and-eq-methods-2ade678c1565>
  — read while deciding how zone objects should compare and hash, which
  led to keying the graph by zone name instead.
- Python documentation for `heapq` and `tkinter`.

### Use of AI

An AI assistant was used throughout the project, in the roles described
below. Every line of the simulation, pathfinding, scheduling, parsing and
graph code in this repository was written by hand; the assistant did not
write those modules.

- **Learning the theory.** Graph representations, breadth-first and
  depth-first search, Dijkstra, and the vocabulary of multi-agent
  pathfinding were worked through in a question-and-answer form, with the
  assistant setting exercises and reviewing the answers rather than
  supplying solutions.
- **Design discussion.** Whether to key the graph by zone objects or by
  zone names, where the cost of a move should live, which class should be
  allowed to change a drone's position, and whether to exclude zones or
  edges when searching for alternative routes were all argued out before
  being implemented.
- **Algorithm specification.** The turn engine and the scheduler were
  specified as pseudocode with the reasoning behind each step explained,
  then translated into Python by hand.
- **Code review.** Submitted code was reviewed for bugs. Problems found
  this way included a duplicate-connection check whose accumulator was
  being reset on every iteration, a priority queue whose tuples were
  ordered by zone name instead of by cost, an `Enum` in which two members
  shared a value and were therefore silently aliased, and a capacity
  check that omitted the start and end exemption and deadlocked the
  simulation as a result.
- **Development tooling.** The benchmark runner and the graphical
  interface were produced with substantial assistance.
