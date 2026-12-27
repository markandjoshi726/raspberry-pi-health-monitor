"""Run the signal processing path locally on deterministic synthetic data."""
import json
from pathlib import Path

import numpy as np

from processing import ppg_metrics
from sensors import decode_hsc


def optical_inputs():
    t = np.arange(1200) / 100.0
    wave = np.sin(2 * np.pi * 1.2 * t)
    samples = np.column_stack((20000 + 1000 * wave, 15000 + 500 * wave))
    return {
        'warmup': samples[:400],
        'steady': samples,
        'flat': np.tile([20000, 15000], (1200, 1)),
        'mismatch': np.column_stack((samples[:, 0], 15000 - 500 * wave)),
    }


def run_demo():
    config = json.loads(Path(__file__).with_name('config.json').read_text())
    # No hardware calibration applies to synthetic optical samples.
    cfg = dict(config['ppg'], spo2_calibration=None)
    scenarios = optical_inputs()
    results = {key: ppg_metrics(data, cfg) for key, data in scenarios.items()}
    return {
        'source': 'synthetic',
        'optical': results,
        'pressure_mbar': round(decode_hsc([0x20, 0x00]), 2),
    }


if __name__ == '__main__':
    print(json.dumps(run_demo(), indent=2, allow_nan=False))
