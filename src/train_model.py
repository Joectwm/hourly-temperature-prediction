import argparse
from pathlib import Path
import pandas as pd

def load_data(csv_path):
    df = pd.read_csv(csv_path, na_values=["M"])
    return df
    

def preprocess_data():
    pass

def split_data():
    pass

def evaluate_baseline():
    pass
    
def train_model():
    pass

def save_model():
    pass
    
def model_evalution():
    pass
    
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

if __name__ == "__main__":
    main()
