"""Regression cases for what an operator can and cannot conclude."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from lab import ROOT, read_csv
from monitor import CASES, RECOVERY, STALE, Sample, State, replay, simulate, trace, transitions


def run(case):
    return list(replay(simulate(case)))


class LineTests(unittest.TestCase):
    def test_equal_display_different_decisions(self):
        stop, loss = [run(c)[28] for c in ('stop', 'loss')]
        self.assertEqual(stop.display, loss.display)
        self.assertEqual(stop.display, 12480)
        self.assertEqual((stop.primary_age, loss.primary_age), (0, 13))
        self.assertEqual((stop.state, loss.state), (State.STOP, State.LOST))

    def test_exact_threshold(self):
        for case, state in [('stop', State.STOP), ('loss', State.LOST), ('blind', State.UNKNOWN)]:
            with self.subTest(case=case):
                frames = run(case)
                self.assertEqual(frames[15 + STALE - 1].state, State.WAIT)
                self.assertEqual(frames[15 + STALE].state, state)

    def test_first_sample_after_gap_does_not_count_as_progress(self):
        frames = run('loss')
        self.assertEqual(frames[40].good_intervals, 0)
        self.assertEqual(frames[42].state, State.CHECK)
        self.assertEqual(frames[43].state, State.RUN)
        self.assertEqual(frames[43].good_intervals, RECOVERY)

    def test_stop_has_no_gap(self):
        frames = run('stop')
        self.assertTrue(all(f.primary_age == f.witness_age == 0 for f in frames))
        self.assertEqual(frames[40].good_intervals, 1)
        self.assertEqual(frames[42].state, State.RUN)

    def test_blind_is_never_a_stop(self):
        self.assertNotIn(State.STOP, [f.state for f in run('blind')])
        self.assertEqual(run('blind')[28].witness_age, 13)

    def test_normal_has_no_incident(self):
        self.assertEqual(list(transitions(trace(simulate("normal")))),
                         [(0, State.START), (1, State.RUN)])

    def test_single_dropped_sample(self):
        rows = list(simulate('normal'))
        rows[10] = Sample(10, None, rows[10].witness)
        frames = list(replay(rows))
        self.assertEqual(frames[10].state, State.WAIT)
        self.assertEqual(frames[11].state, State.WAIT)
        self.assertEqual(frames[12].state, State.RUN)

    def test_flapping_restarts_recovery(self):
        rows = list(simulate("loss"))
        rows[42] = Sample(42, None, rows[42].witness)
        frames = list(replay(rows))
        self.assertEqual(frames[42].state, State.UNKNOWN)
        self.assertEqual(frames[42].good_intervals, 0)
        self.assertEqual(frames[45].state, State.CHECK)
        self.assertEqual(frames[46].state, State.RUN)

    def test_counter_disagreement(self):
        rows = [Sample(i, 0, i) for i in range(10)]
        self.assertEqual(list(replay(rows))[-1].state, State.UNKNOWN)

    def test_still_witness_cannot_prove_progress(self):
        rows = [Sample(0, 0, 0)] + [Sample(i, None, 0) for i in range(1, 8)]
        self.assertEqual(list(replay(rows))[-1].state, State.UNKNOWN)

    def test_no_baseline(self):
        rows = [Sample(i, None, i) for i in range(8)]
        frames = list(replay(rows))
        self.assertEqual(frames[-1].state, State.UNKNOWN)
        self.assertIsNone(frames[-1].display)

    def test_prefix_independence(self):
        for case in CASES:
            rows = list(simulate(case))
            # Later samples may never explain away an earlier gap.
            full = list(replay(rows))
            for n in range(1, len(rows)):
                self.assertEqual(list(replay(rows[:n])), full[:n])

    def test_reject_invalid_sequences(self):
        for bad in [Sample(0, 3, 3), Sample(2, 3, 3), Sample(1, -1, 2),
                    Sample(1, 2, 0), Sample(1, 1.5, None), Sample(1, True, 9)]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                list(replay([Sample(0, 1, 1), bad]))

    def test_csv_errors(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / 'in.csv'
            for data in ['foo', 'second,primary,witness\n', 'second,primary,witness\n0,8',
                         'second,primary,witness\n0,4,x']:
                path.write_text(data, encoding='utf-8')
                with self.assertRaises(ValueError):
                    trace(read_csv(path))

    def test_published_evidence_matches_python(self):
        html = (ROOT / 'index.html').read_text(encoding='utf-8')
        data = json.loads(html.split('const lab=', 1)[1].split(';', 1)[0].replace('/*DATA*/', ''))
        self.assertEqual(set(CASES), set(data['runs']))
        for case in CASES:
            evidence = list(read_csv(ROOT / 'examples' / f'{case}.csv'))
            self.assertEqual(evidence, list(simulate(case)))
            self.assertEqual(trace(evidence), data['runs'][case])


if __name__ == '__main__':
    unittest.main()
