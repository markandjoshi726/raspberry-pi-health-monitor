"""Desktop checks for the demo, sample expiry and cloud payloads."""
import os
import unittest
from unittest.mock import Mock, patch

import numpy as np

from demo import run_demo
from main import Blynk, State
from processing import ppg_metrics


class OfflineTests(unittest.TestCase):
    def test_demo_outputs(self):
        data = run_demo()
        self.assertEqual(data['source'], 'synthetic')
        self.assertAlmostEqual(data['pressure_mbar'], 300, delta=0.1)
        optical = data['optical']
        self.assertAlmostEqual(optical['steady']['pulse_bpm'], 72, delta=1)
        for key in ('warmup', 'flat', 'mismatch'):
            self.assertIsNone(optical[key]['pulse_bpm'])
        for result in optical.values():
            self.assertIsNone(result['spo2_pct'])

    def test_nonfinite_samples(self):
        for value in (np.nan, np.inf, -np.inf):
            samples = np.full((800, 2), 15000.0)
            samples[100, 1] = value
            self.assertEqual(ppg_metrics(samples, {})['ppg_status'], 'invalid samples')

    def test_expiry_boundary(self):
        state = State()
        with patch('main.time.monotonic', return_value=10):
            state.put('cuff_mmhg', 20)
            state.samples.append((1, 2))
            state.last_ppg = 10
        with patch('main.time.monotonic', return_value=10.99):
            values, samples, _, _ = state.snapshot()
            self.assertEqual(values['cuff_mmhg'], 20)
            self.assertEqual(samples, [(1, 2)])
        with patch('main.time.monotonic', return_value=11):
            values, samples, _, _ = state.snapshot()
            self.assertIsNone(values['cuff_mmhg'])
            self.assertEqual(samples, [])

    def test_cloud_rejection_and_validity_flags(self):
        with patch.dict(os.environ, {'BLYNK_AUTH_TOKEN': 'offline', 'BLYNK_SERVER': 'blynk.cloud'}):
            with patch('requests.Session') as session:
                get = session.return_value.get
                get.return_value.status_code = 429
                cloud = Blynk()
                metrics = {'pulse_bpm': 72, 'spo2_pct': None, 'ratio': 0.6}
                with self.assertLogs('health_monitor', level='WARNING'):
                    ok = cloud.publish({}, metrics, {'motion': True, 'sound': False}, 'demo')
                self.assertFalse(ok)
                params = get.call_args.kwargs['params']
                self.assertEqual([params[k] for k in ('v2', 'v6', 'v10', 'v11', 'v12')],
                                 [72, 1, 1, 0, 0])
                self.assertNotIn('v3', params)
                self.assertNotIn('v4', params)
                self.assertFalse(get.call_args.kwargs['allow_redirects'])
                cloud.close()
