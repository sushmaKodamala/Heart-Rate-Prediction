import time

class HeartRateEstimator:

    def __init__(self):
        self.bpm = 75
        self.last_blink_time = time.time()

    def update_blink(self):

        current_time = time.time()

        interval = current_time - self.last_blink_time

        self.last_blink_time = current_time

        if interval > 0:

            estimated_bpm = int(60 + (10 / interval))

            if estimated_bpm > 100:
                estimated_bpm = 100

            if estimated_bpm < 60:
                estimated_bpm = 60

            self.bpm = estimated_bpm

    def get_bpm(self, eye_open):

        if not eye_open:
            return 0

        return self.bpm