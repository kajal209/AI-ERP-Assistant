from pathlib import Path

import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error


def generate_sales_forecast():
    # Locate the sample dataset
    project_root = Path(__file__).resolve().parents[2]
    dataset_path = project_root / "datasets" / "sample_sales.csv"

    # Load and prepare data
    df = pd.read_csv(dataset_path)

    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date").reset_index(drop=True)

    # Create date-based features
    df["day_of_week"] = df["date"].dt.day_of_week
    df["day_of_month"] = df["date"].dt.day
    df["month"] = df["date"].dt.month
    df["is_weekend"] = (df["day_of_week"] >= 5).astype(int)

    # Create historical sales features
    df["previous_day_revenue"] = df["daily_revenue"].shift(1)
    df["previous_week_revenue"] = df["daily_revenue"].shift(7)

    df["average_last_7_days"] = df["daily_revenue"].shift(1).rolling(window=7).mean()

    df = df.dropna().reset_index(drop=True)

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

    # Chronological train-test split
    split_index = int(len(df) * 0.8)

    X_train = X.iloc[:split_index]
    X_test = X.iloc[split_index:]

    y_train = y.iloc[:split_index]
    y_test = y.iloc[split_index:]

    # Train and evaluate the model
    model = RandomForestRegressor(
        n_estimators=100,
        random_state=42,
    )

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)
    mae = mean_absolute_error(y_test, predictions)

    # Retrain using all available data
    model.fit(X, y)

    # Generate the next seven days of forecasts
    history = pd.read_csv(dataset_path)["daily_revenue"].tolist()
    last_date = df["date"].max()

    forecasts = []

    for i in range(1, 8):
        forecast_date = last_date + pd.Timedelta(days=i)

        input_data = pd.DataFrame(
            [
                {
                    "day_of_week": forecast_date.day_of_week,
                    "day_of_month": forecast_date.day,
                    "month": forecast_date.month,
                    "is_weekend": int(forecast_date.day_of_week >= 5),
                    "previous_day_revenue": history[-1],
                    "previous_week_revenue": history[-7],
                    "average_last_7_days": sum(history[-7:]) / 7,
                }
            ]
        )

        predicted_revenue = float(model.predict(input_data[features])[0])

        forecasts.append(
            {
                "date": str(forecast_date.date()),
                "predicted_revenue": round(predicted_revenue, 2),
            }
        )

        history.append(predicted_revenue)

    return {
        "data_source": "synthetic_sample_data",
        "model": "Random Forest Regressor",
        "mean_absolute_error": round(float(mae), 2),
        "forecast": forecasts,
    }
