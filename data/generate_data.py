import pandas as pd
import random
from datetime import datetime, timedelta
import os

num_rows = 1000

data = []

categories = ['Electronics', 'Clothing', 'Books', 'Home', 'Sports']

for i in range(num_rows):
    order_date = datetime.now() - timedelta(days=random.randint(0, 180))
    quantity = random.randint(1, 5)
    unit_price = random.randint(100, 2000)

    data.append({
        "order_id": i + 1,
        "customer_id": random.randint(1, 200),
        "product_id": random.randint(1, 100),
        "order_date": order_date,
        "product_category": random.choice(categories),
        "quantity": quantity,
        "unit_price": unit_price,
        "total_price": quantity * unit_price
    })

df = pd.DataFrame(data)

file_path = os.path.join(os.path.dirname(__file__), "orders.csv")
df.to_csv(file_path, index=False)

print("✅ Dataset created at:", file_path)
