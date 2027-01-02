import os
from google.cloud.sql.connector import Connector, IPTypes
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import pg8000

# Configuration from environment variables (set these in Cloud Run)
INSTANCE_CONNECTION_NAME = os.environ.get("INSTANCE_CONNECTION_NAME") # project:region:instance
DB_USER = os.environ.get("DB_USER")
DB_PASS = os.environ.get("DB_PASS")
DB_NAME = os.environ.get("DB_NAME")

# Initialize Cloud SQL Connector
connector = Connector(refresh_strategy="LAZY")

def getconn():
    # Fetch the IAM Service Account email  (e.g. sa-name@project-id.iam.gserviceaccount.com)
    db_user = os.environ["GCSQL_DB_USER"]
    # Auto-convert db user email: PostgreSQL IAM usernames must truncate the ".gserviceaccount.com" suffix
    if db_user.endswith(".gserviceaccount.com"):
        db_user = db_user.replace(".gserviceaccount.com", "")
        
    conn = connector.connect(        
        os.environ["INSTANCE_CONNECTION_NAME"], #INSTANCE_CONNECTION_NAME,
        "pg8000",  # Use "pymysql" for MySQL or "pytds" for SQL Server
        user=db_user, # password=DB_PASS, #db=DB_NAME, <--- 2. CRITICAL: Notice 'password' is completely removed
        enable_iam_auth=True, # <--- 1. CRITICAL: Enables passwordless IAM Auth
        db=os.environ["DB_NAME"]  #,ip_type=IPTypes.PUBLIC  # Or IPTypes.PRIVATE if using a VPC connector
    )
    return conn

# Create the SQLAlchemy Engine (the connection pool)
# Note: creator bypasses the URL argument
engine = create_engine(
    "postgresql+pg8000://",
    creator=getconn,
)

session_local = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()
