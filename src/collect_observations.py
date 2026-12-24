import argparse
import requests
from pathlib import Path
import pandas as pd
from io import StringIO


class WeatherCollector:
    def __init__(self, station, network):
        self.station = station
        self.network = network
        self.url = "https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py"
    
    
    def fetch_latest(self):
        params = {
            "station": self.station,
            "network": self.network,
            "hours": 3,
              
        }
        
        response = requests.get(
            self.url,
            params = params,
            timeout = 30,
        )
        response.raise_for_status()
        
        retrieved_at = pd.Timestamp.now(tz='UTC')
        
        csv_data = StringIO(response.text)
        df = pd.read_csv(csv_data,na_values=['M'])
        
        df['valid'] = pd.to_datetime(df['valid'],utc=True)
        df['tmpf'] = pd.to_numeric(df['tmpf'],errors='coerce')
        df['retrieved_at'] = retrieved_at
        
        return df
    
    def select_latest(self, df):
        valid_data = df.dropna(subset = ['valid', 'tmpf'])
        
        valid_data.sort_values(
            'valid', ascending = False
        )
        
        if valid_data.empty:
            raise ValueError('No usable data found')
        
        lastest_tmp = valid_data.iloc[0]
        
        hourly_data = valid_data[ valid_data['valid'].dt.minute == 51]
        
        if hourly_data.empty:
            raise ValueError('No uaseble data at : 51')
        
        latest_hourly = hourly_data.iloc[0]
        
        return lastest_tmp, latest_hourly
        
    def is_fresh(self, observation_time, max_age_minutes = 60):
        current_time = pd.Timestamp.now(tz='UTC')
        
        age = current_time - observation_time
        
        return (pd.Timedelta(0) <= age <= pd.Timedelta(minutes=max_age_minutes))
    
    def fetch_history(self,start_time, end_time):
        #params keep same as the API documentation from IEM 
        
        params = {
            "station": self.station,
            "network": self.network, 
            "sts": start_time+"T00:00:00Z",
            "ets" : end_time+"T00:00:00Z",
            
            
        }
        
        response = requests.get(
            self.url,
            params = params,
            timeout = 30,
        )
        response.raise_for_status()
        return response.text
    
    def save_data(self, csv_text, output_path):
        path = Path(output_path)
        path.parent.mkdir(parents = True, exist_ok = True)
        
        path.write_text(csv_text, encoding= "utf-8")
        
        print(f"Data saved to: {path.resolve()}")
        
        
def main():
    
    parser = argparse.ArgumentParser(
        description="Collect weather data for a station."
    )
    
    parser.add_argument("--station",
    required=True)
    parser.add_argument("--network",
    required=True)
    
    parser.add_argument("--start_time")
    parser.add_argument("--end_time")
    parser.add_argument("--output", default=None)
    
    args = parser.parse_args()
    
    project_folder = Path(__file__).resolve().parent.parent
    if args.output is None:
        args.output  = (
            project_folder / "data" / "raw" / f"{args.station}.csv"
        )
    
    
    collector = WeatherCollector(
        station = args.station,
        network = args.network,
    )
    
    # comment out when need to collect history data
    #data = collector.fetch_history(args.start_time, args.end_time)
    
    #collector.save_data(data, args.output)
    
    df = collector.fetch_latest()
    
    print(df[['station', 'valid', 'tmpf','retrieved_at']].head(10))
    print(df.shape)
    
    latest_tmp, latest_hourly = collector.select_latest(df)
    
    print("\nLatest available observation:")
    print(latest_tmp[["station", "valid", "tmpf", "retrieved_at"]])

    print("\nLatest model input:")
    print(latest_hourly[["station", "valid", "tmpf", "retrieved_at"]])
    #print(data[:2000])
    
    now = pd.Timestamp.now(tz='UTC')
    
    recent = now - pd.Timedelta(minutes = 10)
    old = now - pd.Timedelta(minutes=80)
    future = now + pd.Timedelta(minutes = 10 )
    
    print ( collector.is_fresh(recent), collector.is_fresh(old), collector.is_fresh(future))
    
        
    
if __name__ == "__main__":
    main()
        
        