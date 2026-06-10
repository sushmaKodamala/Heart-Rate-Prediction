import time

class HeartRateEstimator:

    def __init__(self):
        self.bpm = 75
        self.last_blink_time = time.time()

    def update_blink(self):

        current_time = time.time()

        interval = current_time - self.last_blink_time

        self.last_blink_time = current_time

        if interval < 2:
            self.bpm += 1

        elif interval > 5:
            self.bpm -= 1

        self.bpm = max(50, min(110, self.bpm))

    def get_bpm(self, eye_open):

        if not eye_open:
            return 0

        return self.bpm