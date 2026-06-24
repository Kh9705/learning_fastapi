from sqlalchemy import Column,String,Integer,Float,Enum,ForeignKey

import enum
from sqlalchemy.orm import relationship
from database import Base,engine


class GenderEnum(str,enum.Enum):
    male="male"
    female="female"
    others="others"

class UserDB(Base):
    __tablename__="users"
    id= Column(Integer,primary_key=True,index=True)
    username=Column(String,unique=True,index=True,nullable=False)
    hashed_password= Column(String,nullable=False)

    patients= relationship("PatientDB",back_populates="owner")

class PatientDB(Base):
    __tablename__= "patients"

    id= Column(String,primary_key=True,index=True)
    name= Column(String,nullable=False)
    city= Column(String,nullable=False)
    age= Column(Integer,nullable=False)
    gender= Column(Enum(GenderEnum),nullable=False)
    height= Column(Float,nullable=False)
    weight= Column(Float,nullable=False)

    owner_id=Column(Integer,ForeignKey("users.id"))
    owner= relationship("UserDB",back_populates="patients")

if __name__== '__main__':
    Base.metadata.create_all(bind=engine)


