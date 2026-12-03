#!/usr/bin/env python
# coding: utf-8

# In[ ]:


import pandas as pd
import click
from sqlalchemy import create_engine
from tqdm.auto import tqdm


# In[ ]:

DATA_URL = (
    "https://github.com/DataTalksClub/nyc-tlc-data/"
    "releases/download/yellow/"
    "yellow_tripdata_2021-01.csv.gz"
)
# prefix = 'https://github.com/DataTalksClub/nyc-tlc-data/releases/download/yellow/'


# In[ ]:


dtype = {
    "VendorID": "Int64",
    "passenger_count": "Int64",
    "trip_distance": "float64",
    "RatecodeID": "Int64",
    "store_and_fwd_flag": "string",
    "PULocationID": "Int64",
    "DOLocationID": "Int64",
    "payment_type": "Int64",
    "fare_amount": "float64",
    "extra": "float64",
    "mta_tax": "float64",
    "tip_amount": "float64",
    "tolls_amount": "float64",
    "improvement_surcharge": "float64",
    "total_amount": "float64",
    "congestion_surcharge": "float64"
}


# In[ ]:


parse_dates = [
    "tpep_pickup_datetime",
    "tpep_dropoff_datetime"
]


# In[ ]:

@click.command()
@click.option('--pg-user', default='root')
@click.option('--pg-pass', default='root')
@click.option('--pg-host', default='localhost')
@click.option('--pg-port', default=5432, type=int)
@click.option('--pg-db', default='ny_taxi')
@click.option('--target-table', default='yellow_taxi_data')
def run(pg_user, pg_pass, pg_host, pg_port, pg_db, target_table):

    engine = create_engine(
        f"postgresql+psycopg://{pg_user}:{pg_pass}"
        f"@{pg_host}:{pg_port}/{pg_db}"
    )

    df_iter = pd.read_csv(
        DATA_URL,
        dtype=dtype,
        parse_dates=parse_dates,
        iterator=True,
        chunksize=100_000,
    )

    first = True
    total_rows = 0

    print("Start loop insert")
    for df_chunk in tqdm(df_iter):
        if first:
            # Create table schema without inserting data
            df_chunk.head(0).to_sql(
                name=target_table,
                con=engine,
                if_exists="replace",
                index=False,
            )

            first = False
            print("Table created")

        # Insert chunk
        df_chunk.to_sql(
            name=target_table,
            con=engine,
            if_exists="append",
            index=False,
        )

        total_rows += len(df_chunk)

        print("Inserted:", len(df_chunk))

    print("Total rows inserted:", total_rows)
    engine.dispose()

if __name__ == "__main__":
    run()