

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-71b9d84851d94764b211d6bfa2667399-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3NzU3MTE3MDYsInAiOnsicm9hIjp7Im5zIjpbIjAxOWQ3MGFhLTM4MDEtNzUwNC1hNDQ2LTk2ZWVkOGE0MTZlNCJdfSwicnciOnsibnMiOlsiMDE5ZDcwYWEtMzgwMS03NTA0LWE0NDYtOTZlZWQ4YTQxNmU0Il19fSwicmlkIjoiMDlhYWM2NzktMDllOC00NzBiLTkzMjEtMTg2MmI3MWEyMDU2In0.HQC4SpbnfQmTwwhQIcUTwCiCEyK3cLFpUiy08soeG4FIXDcmIuKVhz0cEmzRoy6z6i1QmsKluTUoAY6dO0YQDg",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

