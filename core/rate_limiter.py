import time
import threading

class RateLimiter:
    """Simple rate limiter: max_requests per minute."""

    def __init__(self, max_requests=10):
        self.max_requests = max_requests
        self.timestamps = []
        self.lock = threading.Lock()

    def wait_if_needed(self):
        with self.lock:
            now = time.time()
            # Remove timestamps older than 60 seconds
            self.timestamps = [t for t in self.timestamps if now - t < 60]

            if len(self.timestamps) >= self.max_requests:
                wait_time = 60 - (now - self.timestamps[0])
                if wait_time > 0:
                    print(f"[RateLimiter] Limit reached ({self.max_requests}/min). Waiting {wait_time:.1f}s...")
                    time.sleep(wait_time)
                    # Clean up again after waiting
                    now = time.time()
                    self.timestamps = [t for t in self.timestamps if now - t < 60]

            self.timestamps.append(time.time())

# Shared global limiter — 10 requests per minute across all agents
limiter = RateLimiter(max_requests=10)
