# distribution/shard_manager.py

def assign_ip(job_id, total_ips):
    return hash(job_id) % total_ips
