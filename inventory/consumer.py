from database import redis
from main import Product
import time

key = 'order_completed'
group = 'inventory-group'

try:
    redis.xgroup_create(key, group, mkstream=True)
except:
    print('Group already exists!')

while True:
    try:

        results = redis.xreadgroup(
            group,
            key,
            {key: '>'},
            count=1,
            block=5000
        )

        if results:

            for result in results:

                obj = result[1][0][1]

                try:

                    product = Product.get(obj['product_id'])

                    if not product:

                        error_event = {
                            'order_id': obj['id'],
                            'product_id': obj['product_id'],
                            'timestamp': str(time.time()),
                            'error_reason': 'Proizvod ne postoji u katalogu'
                        }

                        redis.xadd(
                            'product_not_found_events',
                            error_event,
                            '*'
                        )

                        print("Product not found")
                        continue

                    if product.quantity < int(obj['quantity']):

                        error_event = {
                            'order_id': obj['id'],
                            'product_id': obj['product_id'],
                            'timestamp': str(time.time()),
                            'error_reason': 'Nedovoljna količina na stanju'
                        }

                        redis.xadd(
                            'out_of_stock_events',
                            error_event,
                            '*'
                        )

                        print("Out of stock")
                        continue

                    product.quantity -= int(obj['quantity'])
                    product.save()

                    print(f"Stock updated for {product.name}")

                except Exception as e:
                    print(f"Error: {e}")

    except Exception as e:
        print(str(e))