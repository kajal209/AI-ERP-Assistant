import csv
import random
from datetime import date, timedelta
from pathlib import Path

random.seed(42)

number_of_days = 120
end_date = date.today()
start_date = end_date - timedelta(days=number_of_days - 1)

dataset_path = Path(__file__).resolve().parent / "sample_sales.csv"

with open(dataset_path, "w", newline="") as file:
    writer = csv.writer(file)

    writer.writerow(["date", "total_sales", "daily_revenue"])

    for day in range(number_of_days):
        current_date = start_date + timedelta(days=day)

        # Create a gradual sales trend
        base_sales = 3 + (day // 30)

        # Slightly reduce activity on weekends
        if current_date.weekday() >= 5:
            base_sales = max(1, base_sales - 1)

        total_sales = random.randint(
            max(1, base_sales - 1),
            base_sales + 2,
        )

        average_order_value = random.randint(1000, 3000)
        daily_revenue = total_sales * average_order_value

        writer.writerow([current_date, total_sales, daily_revenue])

print("Sample sales dataset created successfully!")
print(f"Dataset period: {start_date} to {end_date}")
print(f"Total days: {number_of_days}")
