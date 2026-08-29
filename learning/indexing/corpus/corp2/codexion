*This project has been created as part of the 42 curriculum by hbouzian.*

---

# Codexion

> Master the race for resources before the deadline masters you

## Description

Codexion is a concurrency simulation written in C that models multiple coders competing for a limited number of USB dongles in a shared workspace. Each coder must acquire two dongles simultaneously to compile their quantum code, then release them before debugging and refactoring. The simulation ends either when every coder has compiled the required number of times, or when one coder burns out from not compiling in time.

The project is a direct extension of the classic Dining Philosophers problem, with three added constraints: a dongle cooldown period after each release, a fair arbitration scheduler (FIFO or EDF) implemented as a priority queue (min-heap), and a separate monitor thread that detects burnout within 10ms of the actual deadline.

The core challenge is coordinating N threads sharing N resources in a circular layout — without deadlocks, without starvation, and with millisecond-precision timing.

---

## Instructions

### Compilation

```bash
make
```

This produces the `codexion` binary in the project root. Requires `cc` with `-Wall -Wextra -Werror -pthread`.

### Usage

```bash
./codexion number_of_coders time_to_burnout time_to_compile time_to_debug \
           time_to_refactor number_of_compiles_required dongle_cooldown scheduler
```

All arguments are mandatory. All time values are in milliseconds. The scheduler must be exactly `fifo` or `edf` *(lowercase)*.

| Argument | Description |
|---|---|
| `number_of_coders` | Number of coder threads and dongles (≥ 1) |
| `time_to_burnout` | Max ms a coder can go without starting a compile |
| `time_to_compile` | Time in ms a coder spends compiling (holds both dongles) |
| `time_to_debug` | Time in ms a coder spends debugging (holds no dongles) |
| `time_to_refactor` | Time in ms a coder spends refactoring (holds no dongles) |
| `number_of_compiles_required` | Simulation stops when all coders reach this count |
| `dongle_cooldown` | Ms a dongle remains unavailable after being released |
| `scheduler` | `fifo` (first come first served) or `edf` (earliest deadline first) |

### Examples

```bash
# 5 coders, safe parameters — should complete without burnout
./codexion 5 800 100 100 100 5 50 fifo

# 3 coders, EDF scheduler
./codexion 3 800 100 100 100 3 0 edf

# 1 coder edge case
./codexion 1 800 100 100 100 3 0 fifo

# Tight parameters — burnout expected
./codexion 4 300 100 100 100 100 0 fifo
```

### Output format

Every state change is logged as:

```
timestamp_ms coder_id message
```

Where `message` is one of:

- `has taken a dongle`
- `is compiling`
- `is debugging`
- `is refactoring`
- `burned out`

### Makefile rules

```bash
make        # build
make clean  # remove object files
make fclean # remove object files and binary
make re     # fclean + build
```

---

## Blocking cases handled

### Deadlock prevention — global scheduler

The primary deadlock prevention mechanism is a **global scheduler** (`scheduler.c`). Before touching any dongle, a coder must win the global scheduling queue. Only one coder at a time is allowed to acquire dongles. This eliminates circular wait entirely.

Without the scheduler, this chain forms at startup with 5 coders:

```
coder 1 holds dongle[0], waiting for dongle[1]
coder 2 holds dongle[1], waiting for dongle[2]
coder 3 holds dongle[2], waiting for dongle[3]  ← circular wait → burnout
```

With the scheduler, only one coder starts acquiring at a time. No partial holds means no chains, no circular wait. The scheduler releases its lock right after both dongles are acquired — so coders compile in parallel, only the acquisition window is serialized.

### Deadlock prevention — acquisition order (secondary defense)

Each coder always acquires the lower-index dongle first, regardless of which side it sits on physically.

```c
left  = coder->id - 1;
right = coder->id % n_coders;
first  = (left < right) ? left  : right;   // always lower index first
second = (left < right) ? right : left;
```

This breaks the circular wait condition (Coffman condition 4) as a secondary safety net.

### 1-coder edge case

With exactly one coder, `left == right == 0` — both indices point to the same dongle. Attempting to acquire it twice causes an instant deadlock. The fix is a `first != second` guard in `do_compile`: when indices are equal, the coder acquires once and skips the second acquisition entirely.

### Starvation prevention

Under FIFO scheduling, requests are served in strict arrival order via the min-heap keyed on `request_timestamp`. A coder that has been waiting longer always has a smaller key and is guaranteed to be served before any later arrival.

Under EDF scheduling, the coder with the earliest burnout deadline (`last_compile_start + time_to_burnout`) is served first. This prioritizes the most urgent coder and prevents burnout under feasible parameters. Once a coder is enqueued, its key does not change — later arrivals with an earlier deadline will naturally sort above it only if they are genuinely more urgent.

When two coders have equal keys (e.g. all coders at `t=0` with identical EDF deadlines), a secondary key — the enqueue order (`enqueue_order++`) — breaks the tie deterministically so the heap never produces arbitrary results.

### Cooldown handling

After a coder releases a dongle, `released_at = now_ms()` is stamped immediately. Any waiting coder checks `now_ms() - released_at >= dongle_cooldown` before taking the dongle. This check happens inside `acquire_dongle`'s wait loop under the dongle mutex, preventing any race between the cooldown check and the acquisition.

A dongle that has never been released has `released_at == 0`, which makes the cooldown check always return true — so freshly initialized dongles are immediately available.

When `dongle_cooldown == 0`, the check `now_ms() - 0 >= 0` is always true, so the cooldown is effectively disabled.

### Precise burnout detection

A dedicated monitor thread loops every 1ms and checks for each coder:

```c
elapsed = now_ms() - sim->coders[i].last_compile_start;
if (elapsed > time_to_burnout) → burnout
```

The `last_compile_start` field is updated to `now_ms()` inside `do_compile`, after acquiring both dongles and before calling `usleep`. This means the burnout clock resets at the exact moment compiling begins — not when waiting starts, not after sleeping.

The 1ms monitor interval guarantees detection within 1ms of the actual deadline under normal system load, well within the 10ms requirement.

### Log serialization

All output goes through a single `log_state` function that locks `log_mtx` before `printf` and unlocks after. No other function writes to stdout. This guarantees that concurrent coder and monitor threads can never interleave partial log lines.

---

## Thread synchronization mechanisms

### Global scheduler mutex and condition variable (`sched_mtx`, `sched_cond`)

The scheduler uses `pthread_mutex_t sched_mtx` to protect the global waiting queue (`sched_queue`) and the `active_coder` field. A coder calls `scheduler_enter`: it pushes itself onto `sched_queue`, then calls `pthread_cond_wait` until it becomes head of the queue and `active_coder == -1`. It then sets `active_coder = c->id` and proceeds to acquire dongles. After both dongles are acquired it calls `scheduler_leave`, which resets `active_coder = -1` and broadcasts on `sched_cond` to wake the next waiter.

When the simulation stops, `set_stop` also broadcasts on `sched_cond` so threads blocked in `scheduler_enter` wake up, see `sim_stopped()`, and exit cleanly.

### Per-dongle mutex and condition variable (`pthread_mutex_t`, `pthread_cond_t`)

Each dongle has its own `pthread_mutex_t mtx` that protects all its fields: `owner`, `released_at`, and the `waiters` priority queue. Every read or write of these fields happens under this mutex.

The associated `pthread_cond_t cond` is used by waiting coders to sleep without busy-looping. When a dongle is released, `pthread_cond_broadcast` wakes all waiters.

The wait always uses `pthread_cond_timedwait` instead of `pthread_cond_wait`, with a 2ms timeout. This ensures that cooldown expiry is detected promptly even without an explicit signal — the thread wakes up, checks `cooldown_finished()`, and proceeds if ready.

The wait condition is always inside a `while` loop, not an `if`:

```c
while (!sim_stopped(sim))
{
    if (i_am_head(d, c) && cooldown_finished(d, sim) && d->owner == -1)
        break;
    pthread_cond_timedwait(&d->cond, &d->mtx, &deadline);
}
```

This guards against spurious wakeups, which POSIX explicitly allows.

### Global stop flag mutex (`stop_mtx`)

The `sim->stop` flag is accessed from both coder threads and the monitor thread. All reads and writes go through `sim_stopped()` and `set_stop()` which lock `stop_mtx`. This prevents a coder thread from reading a stale cached value of the flag.

### Log mutex (`log_mtx`)

`sim->log_mtx` serializes all stdout output. It is locked for the minimum time needed — one `printf` call. It is never held at the same time as a dongle mutex, which prevents priority inversion between logging and resource acquisition.

### Race condition prevention example

Consider two coders (A and B) both trying to acquire the same dongle at the same time:

1. Coder A calls `acquire_dongle`: locks `d->mtx`, pushes entry with key=100, enters `timedwait` (atomically releases mutex).
2. Coder B calls `acquire_dongle`: locks `d->mtx` (A released it via timedwait), pushes entry with key=150, enters `timedwait`.
3. Previous owner releases: locks `d->mtx`, sets `owner=-1`, stamps `released_at`, broadcasts, unlocks.
4. Both A and B wake. One gets `d->mtx` first — say A. A checks: I am head (key=100 < 150), cooldown done, `owner == -1` → breaks, sets `owner = A->id`, pops queue, unlocks.
5. B gets `d->mtx`. Checks: `i_am_head` → true (only entry left). `owner == -1` → false (A owns it). B goes back to `timedwait`.
6. A finishes, releases, stamps `released_at`, broadcasts. B wakes, now `owner == -1` and cooldown will expire after `dongle_cooldown` ms.

At no point do two coders hold the same dongle, because the ownership check and the assignment happen atomically under the mutex.

---

## Resources

### Documentation

- [POSIX Threads Programming — Lawrence Livermore National Laboratory](https://hpc-tutorials.llnl.gov/posix/)
- [pthread_cond_timedwait(3) — Linux man pages](https://man7.org/linux/man-pages/man3/pthread_cond_timedwait.3p.html)
- [gettimeofday(2) — Linux man pages](https://man7.org/linux/man-pages/man2/gettimeofday.2.html)
- Dijkstra, E.W. — *"Cooperating Sequential Processes"* (1965) — original Dining Philosophers formulation
- Coffman, E.G. et al. — *"System Deadlocks"* (1971) — the four Coffman conditions
- Liu, C.L. and Layland, J.W. — *"Scheduling Algorithms for Multiprogramming in a Hard-Real-Time Environment"* (1973) — EDF scheduling theory

### AI usage

Claude (Anthropic) was used as a discussion and learning partner throughout this project:

- **Concept learning**: discussing the fundamentals of POSIX threads, mutexes, and condition variables — with annotated examples and interactive exercises to build understanding before writing any project code.
- **Logic discussion**: talking through the overall architecture, the relationships between components, and the algorithms for each file before sitting down to implement them independently.
- **Resource guidance**: getting pointed toward relevant documentation, man pages, and academic references (Dijkstra, Coffman, Liu & Layland) to study the theory behind the synchronization problems being solved.
- **Applied examples**: working through concrete scenarios — cooldown timelines, FIFO vs EDF scheduling with real numbers, deadlock conditions — to solidify understanding through practice rather than passive reading.
- **Debugging discussion**: describing observed misbehavior and reasoning through the cause together, without having code written by AI.

All code in this repository was written by the student. AI was used to understand, not to produce.