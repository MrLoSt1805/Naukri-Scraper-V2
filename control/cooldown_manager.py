# control/cooldown_manager.py

import time
import asyncio   # ✅ ADD THIS

class CooldownManager:
    def __init__(self):
        self.cooldowns = {}

    def trigger(self, ip_index, seconds):
        self.cooldowns[ip_index] = time.time() + seconds

    async def wait_if_needed(self, ip_index):
        until = self.cooldowns.get(ip_index)
        if until:
            remaining = until - time.time()
            if remaining > 0:
                await asyncio.sleep(remaining)
