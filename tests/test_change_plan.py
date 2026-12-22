import unittest
from pathlib import Path
from src.change_plan import DATA, apply_batch, latest_per_order, load_rows, metrics

class ChangePlanTests(unittest.TestCase):
    def setUp(self):
        self.initial = load_rows(DATA / 'orders_initial.csv')
        self.changes = load_rows(DATA / 'orders_changes.csv')

    def test_input_sizes(self):
        self.assertEqual(len(self.initial), 4)
        self.assertEqual(len(self.changes), 4)
        self.assertEqual(len(latest_per_order(self.changes)), 3)

    def test_upsert_and_status(self):
        result = apply_batch(apply_batch({}, self.initial), self.changes)
        self.assertEqual(result['1002']['status'], 'SHIPPED')
        self.assertEqual(result['1003']['status'], 'CANCELLED')
        self.assertIn('1005', result)
        self.assertEqual(metrics(result)['active_orders'], 4)
        self.assertEqual(metrics(result)['active_amount'], '458.70')

    def test_replay_does_not_change_target(self):
        result = apply_batch(apply_batch({}, self.initial), self.changes)
        self.assertEqual(apply_batch(result, self.changes), result)

    def test_stale_event_ignored(self):
        result = apply_batch({}, self.changes)
        original = next(row for row in self.initial if row['order_id'] == '1002')
        self.assertEqual(apply_batch(result, [original]), result)

    def test_conflicting_timestamp_rejected(self):
        row = self.changes[0].copy()
        incompatible = row.copy()
        incompatible['status'] = 'RETURNED'
        with self.assertRaises(ValueError):
            latest_per_order([row, incompatible])

if __name__ == '__main__':
    unittest.main()
