from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import Column, Integer, String
import database
import models
#from database import engine, SessionLocal
#from sqlalchemy.orm import Session
#import sqlalchemy


'''app = FastAPI()

@app.get("/")
def hello(name: str = "World"):
    """return a friendly HTTP greeting"""
    return {
        "message": f"hello {name}!"
    }'''

app = FastAPI()

# 2. Automatically create tables on startup
database.Base.metadata.create_all(bind=database.engine)
#models.database.Base.metadata.create_all(bind=database.engine)

@app.on_event("startup")
def seed_data():
    #Populates the database with sample users if the table is empty.
    cd ~hellodb = database.SessionLocal()
    try:
        # Check if users already exist to avoid duplicates
        if db.query(models.User).count() == 0:
            sample_users = [
                models.User(name="Alice Smith", email="alice@example.com"),
                models.User(name="Bob Jones", email="bob@example.com"),
                models.User(name="Charlie Brown", email="charlie@example.com"),
            ]
            db.add_all(sample_users)
            db.commit()
            print("Sample data populated successfully.")
    except Exception as e:
        print(f"Error seeding data: {e}")
        db.rollback()
    finally:
        db.close()


"""
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.get("/")
def read_root():
    return {"message": "Database tables ensured and API is live!"}

@app.on_event("startup")
def seed_data():
    #Populates the database with sample users if the table is empty.
    db = database.SessionLocal()
    try:
        # Check if users already exist to avoid duplicates
        if db.query(models.User).count() == 0:
            sample_users = [
                models.User(name="Alice Smith", email="alice@example.com"),
                models.User(name="Bob Jones", email="bob@example.com"),
                models.User(name="Charlie Brown", email="charlie@example.com"),
            ]
            db.add_all(sample_users)
            db.commit()
            print("Sample data populated successfully.")
    except Exception as e:
        print(f"Error seeding data: {e}")
        db.rollback()
    finally:
        db.close()
"""

@app.post("/users/")
def create_user(name: str, email: str, db: Session = Depends(database.get_db)):
    db_user = models.User(name=name, email=email)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

@app.get("/users/{user_id}")
def read_user(user_id: int, db: Session = Depends(database.get_db)):
    # Reference the model via models.User
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@app.get("/")
def root():
    return {"message": "Cloud Run API is active"}