import json
import os

import redis
from redis.backoff import NoBackoff
from redis.retry import Retry

REDIS_URI = 'redis://localhost:6379/0'

def get_client(url):
    return redis.Redis.from_url(
        url,
        decode_responses = True,
        socket_connect_timeout = 0.5,
        socket_timeout = 0.5,
        retry = Retry(NoBackoff(),0)
    )

client = get_client(REDIS_URI)
def return_client():
    return client
def make_key(prefix,*parts):
    cleaned = (str(part).strip().replace(" ","-") for part in parts)
    return prefix+":"+":".join(cleaned)

def cache_get(key):
    try:
        value = client.get(key)
        return json.loads(value) if value is not None else None
    except redis.RedisError:
        pass

def cache_set(key,value,ttl = 3600):
    try:
        print("setting the cache")
        client.set(key,json.dumps(value),ex=ttl)
        print("Cache setted with the value of:",client.get(key))
    except redis.RedisError:
        pass
