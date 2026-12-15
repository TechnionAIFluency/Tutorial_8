# Shell or MCP, measured (Part 4)

Before you run it, guess: which side will be **cheaper**, and which will be **more reliable**?

> My guess:

Run `./compare.sh` and copy the table it prints:

```text
(paste the table here)
```

Answer in one line each:

1. Which side was cheaper this time? Is one run enough to be sure? Why not?
>
2. On the shell side, the agent reads text like `battery left: 91.1 Wh`. On the MCP side it reads JSON like
   `"battery_left_wh": 91.11`. Which is easier to misread, and why?
>
3. With `shell(./drone)` the agent could run only the planner. If the rule were `shell(uv)`, what else could it run?
   With MCP, what can it run?
>
