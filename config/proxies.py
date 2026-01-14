# # config/proxies.py

# # One proxy = one identity
# PROXIES = [
#     "http://user:pass@proxy1:port",
#     "http://user:pass@proxy2:port",
#     "http://user:pass@proxy3:port",
#     "http://user:pass@proxy4:port",
# ]




# config/proxies.py

# 🔴 SMOKE TEST MODE: NO PROXIES
# aiohttp expects None if no proxy is used

PROXIES = [
    None
]
