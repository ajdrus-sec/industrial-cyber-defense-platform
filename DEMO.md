# Linewatch | Two-minute interview demo

Open the bundled index.html before you begin. Each paragraph is a suggested spoken explanation. The timestamps on the left refer to the video. The dashboard clock is simulation time.

### 00:00 · Frozen display

The display on this packing line is stuck at twelve thousand four hundred and eighty. Would you record that as production downtime?

### 00:10 · Baseline

Here is the baseline. An operator display and a separate counter observe the same boxes. Every second, both readings advance.

### 00:20 · First fault

Now the simulated conveyor stops. Both counters stop increasing at second sixteen. For a few seconds the monitor waits for more evidence.

### 00:30 · Fresh readings

Look at the sample ages. Both are zero. Fresh measurements keep arriving, but neither count has changed for five seconds.

### 00:40 · Process stop

The two signals agree on a stop. They cannot explain its cause. I would ask the operator to verify the equipment and record what happened.

### 00:50 · Second fault

Now I replay the same interval with a collector outage. The main count freezes on exactly the same number. Watch the second counter.

### 01:00 · Data gap

At twenty eight seconds, the independent counter is thirteen packs ahead. The primary reading is thirteen seconds old. The line is still moving.

### 01:10 · Missing samples

The chart leaves missing readings blank. Extending the blue line would suggest that the system measured a stop. It did not.

### 01:20 · No evidence

What if both paths go silent? The monitor reports an unknown state. I would ask someone on site to check the line.

### 01:30 · Recovery

The collector reconnects at forty seconds. The counter jumps. Three consecutive healthy intervals must pass before the alarm clears.

### 01:40 · Shift handover

For the next shift I would record the missing samples, the independent evidence of movement, and the time when recovery was verified.

### 01:50 · Try the replay

This is a simulation. All four cases use the same Python detector. Open the dashboard and compare the two faults at the same second.
