import unittest

from app.feedback import FeedbackEngine, FeedbackSettings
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

    def test_fanatec_pedals_drive_adaptive_triggers(self):
        engine = FeedbackEngine(FeedbackSettings(enabled=True, smoothing=1.0))
        output = engine.update(
            TelemetrySnapshot(
                fanatec_connected=True,
                fanatec_throttle=0.75,
                fanatec_brake=0.50,
            )
        )
        self.assertGreater(output.r2_strength, 0)
        self.assertGreater(output.l2_strength, 0)
        self.assertGreater(output.r2_strength, output.l2_strength)

    def test_one_pedal_axis_is_not_enough_to_activate_fanatec_mode(self):
        engine = FeedbackEngine(FeedbackSettings(enabled=True, smoothing=1.0))
        output = engine.update(
            TelemetrySnapshot(
                fanatec_connected=True,
                fanatec_throttle=0.75,
                fanatec_brake=None,
            )
        )
        self.assertEqual(output.r2_strength, 0)
        self.assertEqual(output.l2_strength, 0)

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
