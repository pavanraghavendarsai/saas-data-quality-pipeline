# Load the cleaned CSV files from data/processed and write each one to a Postgres table.

# pandas reads CSV files into DataFrames; os builds file paths that work on any computer.
import pandas as pd
import os
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

# The processed files this script loads. Each name is also the source for the table name.
file_names=['accounts_clean.csv','invoices_clean.csv','payments_clean.csv','plans_clean.csv','subscriptions_clean.csv']
# Maps each cleaned CSV to its date columns, so pandas reads them as dates.
# Files with no date columns get an empty list.
date_columns={
    'accounts_clean.csv':['created_at'],
    'invoices_clean.csv': ['invoice_date', 'due_date'],
    'payments_clean.csv':['attempted_at'],
    'plans_clean.csv':[],
    'subscriptions_clean.csv': ['started_at','ended_at']
    }

# __file__ is this script's path (src/data_ingestion.py).
# The first dirname gives the src folder, the second gives the project folder that contains data/.
file_path=((os.path.dirname(os.path.dirname(__file__))))


def read_tables(file_names, file_path):
    # Dictionary that will hold table name -> DataFrame.
    tables={}
    # Read each processed CSV into a DataFrame and store it under its name without ".csv".
    for file in file_names:
        # Build the full path, e.g. <project>/data/processed/accounts_clean.csv.
        data_file_path=os.path.join(file_path,'data','processed',file)
        df=pd.read_csv(data_file_path,parse_dates=date_columns[file])
        # splitext splits "accounts_clean.csv" into ("accounts_clean", ".csv"); keep the name only.
        name,_=os.path.splitext(file)
        tables[name]=df
    return tables


def write_tables(engine, tables):
    # Write each DataFrame to a table of the same name. 'replace' drops and recreates the table on every run.
    for single_table in tables.items():
        # single_table is (table name, DataFrame); index 0 is the name, index 1 is the DataFrame.
        single_table[1].to_sql(name=single_table[0],con=engine,if_exists='replace',index=False)
        print(f"table created:{single_table[0]} ")


def main():
    tables = read_tables(file_names, file_path)

    # The host comes from the DB_HOST environment variable. It defaults to localhost when running on your computer.
    # Inside Docker Compose, DB_HOST is set to "postgres", the name of the database service.
    db_host = os.environ.get('DB_HOST', 'localhost')
    db_user = os.environ['POSTGRES_USER']
    db_password = os.environ['POSTGRES_PASSWORD']
    db_name = os.environ['POSTGRES_DB']

    engine = create_engine(URL.create(drivername='postgresql+psycopg', username=db_user, password=db_password, host=db_host, port=5432, database=db_name))

    write_tables(engine, tables)


if __name__ == "__main__":
    main()
