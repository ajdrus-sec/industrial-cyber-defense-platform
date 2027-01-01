# Shift report | Line 04, collector outage

**Disposition:** Raise a telemetry incident. There is independent evidence of movement throughout the gap. No production stop has been demonstrated. These are synthetic readings, in elapsed seconds from the start of the replay.

| Time | Display | Primary age | Independent | Interpretation |
| --- | ---: | ---: | ---: | --- |
| 00:15 | 12,480 | 0 s | 12,480 | Last pair before the gap |
| 00:16 | 12,480 | 1 s | 12,481 | One missing sample. Wait. |
| 00:20 | 12,480 | 5 s | 12,485 | Threshold met. Independent count still advancing. |
| 00:28 | 12,480 | 13 s | 12,493 | Thirteen more packs observed independently. |
| 00:39 | 12,480 | 24 s | 12,504 | Last missing sample |
| 00:40 | 12,505 | 0 s | 12,505 | Both channels present. Recovery baseline only. |
| 00:43 | 12,508 | 0 s | 12,508 | Three healthy intervals. Close the alarm. |

## Investigation

Run `python lab.py --csv examples/loss.csv`. The two blank fields at 16 seconds in the **blind** trace are different from the one blank field in this trace. The display caches a value. The evidence file never fills in a missed observation.

At 28 seconds the primary still shows 12,480. Its last sample arrived at 15 seconds. The independent reading advances once per second throughout the gap. At the same instant in [the process stop](../examples/stop.csv), both samples are fresh and the count has remained at 12,480 for 13 seconds. The two faults call for different teams.

## Decision and follow-up

1. Preserve the observed samples and the shift log. Check the last successful receipt on the primary path. Ask operations for a local observation if independent coverage becomes uncertain.
2. Investigate the collection path. The lab suppresses primary samples until second 40. In a real incident these observations alone would not pinpoint a component or establish intent.
3. At 40 seconds, compare the totals. Check the next three one-second intervals. Keep the missing records blank. Record **24 missing samples**, not 24 seconds of confirmed downtime.
4. Escalate discrepancies or interrupted recovery. Keep the original incident notes even after the alarm clears.

## Överlämning till nästa skift

Panelen visade 12 480 från sekund 15. Den andra räknaren fortsatte att öka. Vi saknar 24 mätvärden från huvudflödet, men har inget belägg för ett produktionsstopp. Båda räknarna visade 12 505 vid sekund 40. Tre sekunder senare var återhämtningen verifierad. Följ upp varför värdena uteblev och kontrollera att luckan inte bokförts som stillestånd.
