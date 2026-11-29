import unittest

from app.feedback import (
    FeedbackEngine,
    FeedbackSettings,
    progressive_curve,
)
from app.models import TelemetrySnapshot


class FeedbackTests(unittest.TestCase):
    def test_disabled_is_neutral(self):
        engine = FeedbackEngine(FeedbackSettings(enabled=False))
        output = engine.update(
            TelemetrySnapshot(
                fanatec_connected=True,
                fanatec_throttle=1.0,
                fanatec_brake=1.0,
            )
        )
        self.assertEqual(output.r2_strength, 0)
        self.assertEqual(output.l2_strength, 0)

    def test_progressive_curve_is_monotonic(self):
        quarter = progressive_curve(0.25, 2.0)
        half = progressive_curve(0.50, 2.0)
        full = progressive_curve(1.00, 2.0)
        self.assertGreater(half, quarter)
        self.assertGreater(full, half)
        self.assertAlmostEqual(full, 1.0)
        self.assertLess(quarter, 0.10)

    def test_fanatec_pedals_drive_r2_and_l2_progressively(self):
        engine = FeedbackEngine(
            FeedbackSettings(enabled=True, smoothing=1.0, curve_power=2.0)
        )
        quarter = engine.update(
            TelemetrySnapshot(
                fanatec_connected=True,
                fanatec_throttle=0.25,
                fanatec_brake=0.25,
            )
        )
        half = engine.update(
            TelemetrySnapshot(
                fanatec_connected=True,
                fanatec_throttle=0.50,
                fanatec_brake=0.50,
            )
        )
        full = engine.update(
            TelemetrySnapshot(
                fanatec_connected=True,
                fanatec_throttle=1.0,
                fanatec_brake=1.0,
            )
        )
        self.assertGreater(half.r2_strength, quarter.r2_strength)
        self.assertGreater(full.r2_strength, half.r2_strength)
        self.assertGreater(half.l2_strength, quarter.l2_strength)
        self.assertGreater(full.l2_strength, half.l2_strength)

    def test_releasing_pedals_releases_trigger_force(self):
        engine = FeedbackEngine(FeedbackSettings(enabled=True, smoothing=1.0))
        engine.update(
            TelemetrySnapshot(
                fanatec_connected=True,
                fanatec_throttle=0.8,
                fanatec_brake=0.6,
            )
        )
        output = engine.update(
            TelemetrySnapshot(
                fanatec_connected=True,
                fanatec_throttle=0.0,
                fanatec_brake=0.0,
            )
        )
        self.assertEqual(output.r2_strength, 0)
        self.assertEqual(output.l2_strength, 0)

    def test_abs_and_tc_are_separate_high_frequency_haptics(self):
        engine = FeedbackEngine(FeedbackSettings(enabled=True, smoothing=1.0))
        output = engine.update(
            TelemetrySnapshot(
                connected=True,
                game_active=True,
                abs_active=True,
                tc_active=True,
            )
        )
        self.assertGreater(output.high_frequency, 0)
        self.assertEqual(output.low_frequency, 0)

    def test_lmu_inputs_work_as_fallback_when_on_track(self):
        engine = FeedbackEngine(FeedbackSettings(enabled=True, smoothing=1.0))
        output = engine.update(
            TelemetrySnapshot(
                connected=True,
                game_active=True,
                throttle=0.6,
                brake=0.3,
            )
        )
        self.assertGreater(output.r2_strength, 0)
        self.assertGreater(output.l2_strength, 0)


if __name__ == "__main__":
    unittest.main()
