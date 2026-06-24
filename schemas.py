from pydantic import BaseModel,Field,computed_field
from typing import Literal,Optional

class PatientCreate(BaseModel):

    id:str
    name:str
    city:str
    age: int= Field(...,gt=0,lt=120)
    gender:Literal['male','female','others']
    height:float= Field(...,gt=0)
    weight:float= Field(...,gt=0)

class PatientUpdate(BaseModel):
    name: Optional[str] = None
    city: Optional[str] = None
    age: Optional[int] = Field(default=None, gt=0, lt=120)
    gender: Optional[Literal['male', 'female', 'others']] = None
    height: Optional[float] = Field(default=None, gt=0)
    weight: Optional[float] = Field(default=None, gt=0)  

class PatientOut(BaseModel):

    id:str
    name:str
    city:str
    age:int
    gender:str
    height:float
    weight:float
    owner_id:int
    @computed_field
    @property

    def bmi(self)->float:

        return round(self.weight/(self.height**2),2)
    
    @computed_field
    @property
    def verdict(self) -> str:
        if self.bmi < 18.5:
            return 'Under-weight'
        elif self.bmi < 25:
            return 'Normal'
        elif self.bmi < 30:
            return 'Overweight'
        else:
            return 'Obese'

    class Config:
        from_attributes= True  #Pydantic by default only read dictionary so by adding this it will also read from other sources like db

class UserCreate(BaseModel):
    username:str
    password:str

class Token(BaseModel):

    access_token:str
    token_type:str