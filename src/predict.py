import argparse
from pathlib import Path
import joblib
import pandas as pd

import math

def load_model(model_path):
    model_path = Path(model_path)
    
    # if not model_path.is_file():
    #     raise FileNotFoundError(
    #         f'Model file not found:{model_path}'
    #     )
        
    artifact = joblib.load(model_path)
    return artifact

def predict_temperature(artifact, current_temp):
    
    
    method = artifact['method']
    model = artifact['model']
    
    if method == 'Persistence':
        return current_temp
    
    X = pd.DataFrame({
        'tmpf':[current_temp]
    })
    
    prediction = model.predict(X)
    
    return float(prediction[0])

def main():
    parser = argparse.ArgumentParser(description="Prediction the next hourly temperature.")
    
    parser.add_argument(
        "--model",
        default = "models/persistence_v1.joblib",
        help="Path to the saved model",
    )
    
    parser.add_argument(
        "--temperature",
        type=float,
        required=True,
        help="Current temperature in Fahrenheit",
    )
    
    args = parser.parse_args()
    
    model_path = Path(args.model)
    artifact = load_model(model_path)
    
    print("Selected method:", artifact['method'])
    print("Features:",artifact['features'])
    print('Current temperature:', args.temperature)
    
    prediction = predict_temperature( artifact, args.temperature)
    
    print(f'Predicted next hour temperature is: {prediction:.2f} °F')
    
    
    

if __name__ == "__main__":
    main()