import unittest
from app.feedback import FeedbackEngine, FeedbackSettings
from app.models import TelemetrySnapshot

class FeedbackTests(unittest.TestCase):
    def test_disabled_is_neutral(self):
        engine=FeedbackEngine(FeedbackSettings(enabled=False))
        out=engine.update(TelemetrySnapshot(connected=True,game_active=True,throttle=1,brake=1))
        self.assertEqual(out.r2_strength,0)
        self.assertEqual(out.l2_strength,0)
    def test_enabled_maps_inputs(self):
        settings=FeedbackSettings(enabled=True,smoothing=1)
        engine=FeedbackEngine(settings)
        out=engine.update(TelemetrySnapshot(connected=True,game_active=True,throttle=.5,brake=.25,grip_slip=.8))
        self.assertAlmostEqual(out.r2_strength,.21)
        self.assertAlmostEqual(out.l2_strength,.105)
        self.assertGreater(out.rumble,0)

if __name__=='__main__': unittest.main()
