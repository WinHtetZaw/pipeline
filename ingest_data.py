#!/usr/bin/env python
# coding: utf-8

# In[ ]:


import pandas as pd
import click
from sqlalchemy import create_engine
from tqdm.auto import tqdm


# In[ ]:

DATA_URL = "https://github.com/DataTalksClub/nyc-tlc-data/releases/download/misc/taxi_zone_lookup.csv"


# In[ ]:


dtype = {
    "LocationID": "Int64",
    "Borough": "string",
    "Zone": "string",
    "service_zone": "string"
}

# In[ ]:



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