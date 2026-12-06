import urllib.parse
import pandas as pd
import numpy as np
from sqlalchemy import create_engine
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error, r2_score

# PostgreSQL Database Connection 
DB_USER = "postgres"
DB_PASSWORD = "PARAS@31072006"   # Yahan aap apna asli password likhein
DB_HOST = "localhost"
DB_PORT = "5432"
DB_NAME = "contoso_100k"

# Yeh line password ke @ ko safely encode kar degi
encoded_password = urllib.parse.quote_plus('PARAS@31072006')

connection_string = f"postgresql://{DB_USER}:{encoded_password}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
engine = create_engine(connection_string)

def run_retail_pulse_pipeline():
    try:
        print("[INFO] Fetching data from PostgreSQL 'retail_analytics_summary' table...")

        query = """
        SELECT
            storekey AS store_id,
            productkey AS product_id,
            categoryname AS category,
            unitprice AS unit_price,
            quantity AS historical_sales,
            total_revenue,
            total_profit
        FROM retail_analytics_summary;
        """

        df = pd.read_sql(query, con=engine)
        print(f"[INFO] Data fetched successfully! Total rows: {len(df)}")
        df.fillna(0, inplace=True)
        
        features = ['store_id', 'product_id', 'unit_price', 'total_revenue', 'total_profit']
        target = 'historical_sales'
        
        X = df[features]
        y = df[target]
        
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        print("[INFO] Training Random Forest Machine Learning Model...")
        model = RandomForestRegressor(n_estimators=100, random_state=42)
        model.fit(X_train, y_train)
        
        predictions = model.predict(X_test)
        r2 = r2_score(y_test, predictions)
        print(f"[SUCCESS] Model Trained! Accuracy (R2 Score): {r2:.2f}")
        
        df['Predicted_Demand'] = model.predict(df[features])
        
        output_file = "retail_pulse_forecast_output.csv"
        df.to_csv(output_file, index=False)
        print(f"[INFO] Output exported successfully to '{output_file}'!")

    except Exception as e:
        print(f"[ERROR] Script mein yeh error aayi hai: {e}")

if __name__ == "__main__":
    run_retail_pulse_pipeline()