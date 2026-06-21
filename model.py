from sqlalchemy import Column,String,Integer,Float,Enum

import enum

from database import Base,engine


class GenderEnum(str,enum.Enum):
    male="male"
    female="female"
    others="others"


class PatientDB(Base):
    __tablename__= "patients"

    id= Column(String,primary_key=True,index=True)
    name= Column(String,nullable=False)
    city= Column(String,nullable=False)
    age= Column(Integer,nullable=False)
    gender= Column(Enum(GenderEnum),nullable=False)
    height= Column(Float,nullable=False)
    weight= Column(Float,nullable=False)

if __name__== '__main__':
    Base.metadata.create_all(bind=engine)