import redis
from app.rate_limit.redis_limit import RedisLimiter
def test_rate_limit_blocks_when_exceeded():
    r = redis.Redis(host="localhost", port=6379, db=15, decode_responses=True)
    r.flushdb()
    lim = RedisLimiter(r, namespace="test")
    for _ in range(3):
        res = lim.check_and_increment("k","u",2,10,100,1000,1)
    assert res.allowed is False
