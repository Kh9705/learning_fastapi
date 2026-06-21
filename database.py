from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker,declarative_base
engine = create_engine("postgresql://khushhal:test1234@localhost:5432/patient_db")
SessionLocal= sessionmaker(bind= engine)

Base= declarative_base()
