import json
import redis

r = redis.Redis()

with open('./src/config.json', 'r') as f:
    config = json.load(f)
