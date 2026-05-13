import redis
from config import settings

r = redis.Redis(
    host=settings.REDIS_HOST,
    port=settings.REDIS_PORT,
    db=settings.REDIS_DB,
    decode_responses=True
)

while True:

    messages = r.xread({
        "product_not_found_events": "0",
        "out_of_stock_events": "0"
    }, block=0)

    for stream, msgs in messages:

        for _, data in msgs:

            print("\n==============================")

            print(f"ORDER ID: {data.get('order_id')}")
            print(f"PRODUCT ID: {data.get('product_id')}")
            print(f"RAZLOG: {data.get('error_reason')}")
            print(f"TIMESTAMP: {data.get('timestamp')}")

            print("==============================\n")