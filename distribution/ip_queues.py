# distribution/ip_queues.py

import asyncio

def create_ip_queues(total_ips):
    return [asyncio.Queue() for _ in range(total_ips)]
