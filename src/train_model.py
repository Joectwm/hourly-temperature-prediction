import argparse
from pathlib import Path
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.tree import DecisionTreeRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error
import joblib

def load_data(csv_path):
    df = pd.read_csv(csv_path, na_values=["M"])
    return df
    

def preprocess_data(df):
    data = df[["valid","tmpf"]].copy()
    
    data['valid'] = pd.to_datetime(data['valid'], errors = "coerce")
    data['tmpf'] = pd.to_numeric(data['tmpf'],errors = 'coerce')
    
    data = data.dropna(subset = ['valid','tmpf'])
    data = data.loc[data['valid'].dt.minute == 51]
    data = data.sort_values('valid')
    
    data['target_time'] = data ['valid'].shift(-1)
    data['target_temp'] = data ['tmpf'].shift(-1)
    
    one_hour_pair = (
        data['target_time'] - data['valid']
    ) == pd.Timedelta(hours =1)
    
    return data.loc[one_hour_pair].reset_index(drop=True)
    
    
    

def split_data(data):
    validation_start = pd.Timestamp('2025-10-1')
    test_start = pd.Timestamp('2026-04-01')
    
    train = data.loc[
        data['target_time'] < validation_start   
    ].copy()
    
    validation = data.loc[
        (data['valid'] >= validation_start)
        & (data['target_time'] <test_start)
    ].copy()
    
    test = data.loc[
        data['valid'] >= test_start
    ].copy()
    
    return train, validation, test
    

def evaluate_baseline(validation):
    predictions = validation['tmpf']
    actual = validation['target_temp']
    
    absolute__errors = (actual -predictions).abs()
    mae = absolute__errors.mean()
    
    return mae
    
    
def train_model(train):
    X_train = train[['tmpf']]
    y_train = train['target_temp']
    
    models = {
        "Linear regression" : LinearRegression(),
        "Decision tree" : DecisionTreeRegressor(
            max_depth=5,
            min_samples_leaf=20,
            random_state=21,
        ),
        "Random forest": RandomForestRegressor(
            n_estimators=200,
            max_depth=10,
            min_samples_leaf=10,
            random_state=21,
            n_jobs=-1,
        ),
    }
    
    for name,model in models.items():
        model.fit(X_train,y_train)
        print(f'Trained:{name}')
        
    return models
    
def save_model(best_name, best_model, scores, test_mae, version='v1'):
    project_folder = Path(__file__).resolve().parent.parent
    model_folder = project_folder/'models'
    model_folder.mkdir(parents=True, exist_ok=True)
    model_name = best_name.lower().replace(" ","_")
    output_path = model_folder / f'{model_name}_{version}.joblib'
    
    artifact = {
        'method': best_name,
        'model' : best_model,
        'features': ['tmpf'],
        'target': 'next_hour_temperature(at_:51)',
        'validation_scores': scores,
        "test_mae": test_mae,    
    }
    
    joblib.dump(artifact,output_path)
    print(f'\nSaved model to {output_path}')
    
def model_evalution(model,data):
    X = data[['tmpf']]
    actual = data ['target_temp']
    
    predictions = model.predict(X)
    mae = mean_absolute_error(actual, predictions)
    
    return mae

def model_seclection(models,data):
    scores = {
        'Persistence': evaluate_baseline(data)
    }
    
    for name, model in models.items():
        scores[name] = model_evalution(model,data)
        
    print('\nValidation results')
    for name, mae in scores.items():
        print(f'{name:<20} MAE:{mae:.4f}°F')
        
    best_name = min(scores,key=scores.get)
    best_model = models.get(best_name)
    
    return best_name, best_model, scores
    
def main():
    parser = argparse.ArgumentParser(
        description="Train an temperature model"
    )
    
    parser.add_argument("--input",
    required=True)
    
    args = parser.parse_args()
    csv_path = Path(args.input)
    df = load_data(csv_path)
    
    print("Dataset shape:", df.shape)
    
    data = preprocess_data(df)
    
    print("\nFirst five preprocessed data")
    print(data.head().to_string(index=False))
    
    print("\nNumbers of usable data_pairs",len(data))
    
    train, validation, test = split_data(data)
    
    for name, dataset in [
        ('Training', train),
        ('Valitation', validation),
        ('Test', test),
    ]:
        print(
            name,
            'data:', len(dataset),
            'from:', dataset['valid'].min(),
            'to:', dataset['target_time'].max(),
        )
    
    baseline_mae = evaluate_baseline(validation)
    print(f'\nValidation persistence MAE: {baseline_mae:.2f} °F')
    
    models = train_model(train)
    
    best_name, best_model, scores = model_seclection(
        models, validation
    )
    
    print(f'\nSelected method: {best_name}')
    
    if best_name == "Persistence":
        test_mae = evaluate_baseline(test)
    else:
        test_mae = model_evalution(best_model,test)
    
    print(f'Final test MAE: {test_mae:.4f} °F')
    
    save_model(best_name, best_model, scores, test_mae)
    

if __name__ == "__main__":
    main()
