import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error

# 1. Load the sample sales dataset
df = pd.read_csv("datasets/sample_sales.csv")

df["date"] = pd.to_datetime(df["date"])
df = df.sort_values("date").reset_index(drop=True)

# 2. Create features for machine learning
df["day_of_week"] = df["date"].dt.day_of_week
df["day_of_month"] = df["date"].dt.day
df["month"] = df["date"].dt.month
df["is_weekend"] = (df["day_of_week"] >= 5).astype(int)

# Previous sales information
df["previous_day_revenue"] = df["daily_revenue"].shift(1)
df["previous_week_revenue"] = df["daily_revenue"].shift(7)
df["average_last_7_days"] = df["daily_revenue"].shift(1).rolling(window=7).mean()

# Remove rows without historical information
df = df.dropna().reset_index(drop=True)

# 3. Select input features and target
features = [
    "day_of_week",
    "day_of_month",
    "month",
    "is_weekend",
    "previous_day_revenue",
    "previous_week_revenue",
    "average_last_7_days",
]

X = df[features]
y = df["daily_revenue"]

# 4. Split data chronologically (80% training, 20% testing)
split_index = int(len(df) * 0.8)

X_train = X.iloc[:split_index]
X_test = X.iloc[split_index:]

y_train = y.iloc[:split_index]
y_test = y.iloc[split_index:]

# 5. Train the Random Forest model
model = RandomForestRegressor(n_estimators=100, random_state=42)

model.fit(X_train, y_train)

# 6. Evaluate the model
predictions = model.predict(X_test)

mae = mean_absolute_error(y_test, predictions)

print("Model training completed!")
print(f"Mean Absolute Error: Rs. {mae:.2f}")

# 7. Train the final model using all available sample data
model.fit(X, y)

# 8. Forecast the next 7 days
history = list(pd.read_csv("datasets/sample_sales.csv")["daily_revenue"])

last_date = df["date"].max()

print("\nNext 7 Days Sales Forecast:")

for i in range(1, 8):
    forecast_date = last_date + pd.Timedelta(days=i)

    previous_day = history[-1]
    previous_week = history[-7]
    average_last_7 = sum(history[-7:]) / 7

    input_data = pd.DataFrame(
        [
            {
                "day_of_week": forecast_date.day_of_week,
                "day_of_month": forecast_date.day,
                "month": forecast_date.month,
                "is_weekend": int(forecast_date.day_of_week >= 5),
                "previous_day_revenue": previous_day,
                "previous_week_revenue": previous_week,
                "average_last_7_days": average_last_7,
            }
        ]
    )

    predicted_revenue = model.predict(input_data[features])[0]

    print(f"{forecast_date.date()}: " f"Rs. {predicted_revenue:.2f}")

    history.append(predicted_revenue)

print("\nForecasting completed!")
