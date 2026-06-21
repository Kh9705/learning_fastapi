# def insert_patient_data(name: str,age: int):


#     #Acually want to insert in database
#     print(name)
#     print(age)
#     print("Inserted into database")


# insert_patient_data('Khushhal','Twenty')# As senior programmer we thought age integer but wanted string as in function signature not given so it is a failure as we are not doing validation of type 
# #which is a problem as we have to put a particular type in db


# # we can ad din signature but ncant enforce in this manner


# # to enforce

# def insert_patient_data(name: str,age: int):


#     #Acually want to insert in database
#     if type(name)==str and type(age)==int:
#         print(name)
#         print(age)
#         print("Inserted into database")

#     else:
#         raise TypeError('Incorrect data type')


# #So pydantic solves this manual type correction


# #we also have to add validaton for better use as a senior programmer


# #Define a Pydantic model with ideal schema of data
# #Instantiate the modelwith raw i/p data
# #Pass the validated model objecy yo functions o ruse it throughout codebase 

from pydantic import BaseModel,EmailStr,Field
from typing import List,Dict,Optional,Annotated

#we can also make Optional
class Patient(BaseModel):

    name: Annotated[str, Field(max_length=50, title='Name of the patient', description='Give the name of the patient in less than 50 chars', examples=['Nitish', 'Amit'])]
    email: EmailStr
    age:int= Field(gt=0)
    allergies:Optional[List[str]]=None #only list if we wnat to validate 2 level whats inside list thats why we had to import Typing module
    Contact_details:Dict[str,str]

 

patirnt_info={'name':'Khushhal','age':'20','email':'Khushhalsinha0909@gmail.com' ,'allergies':['pollen','dust'],'Contact_details':{'Khushhal':'7700813444'}}

patient1=Patient(**patirnt_info)

def insert_patient_data(patient:Patient):


    #Acually want to insert in database
    print(patient.name)
    print(patient.age)
    print("Inserted into database") 

    #if optional value not passed none will be printed



insert_patient_data(patient1)


from pydantic import BaseModel, EmailStr, AnyUrl, Field
from typing import List, Dict, Optional, Annotated

class Patient(BaseModel):

    name: Annotated[str, Field(max_length=50, title='Name of the patient', description='Give the name of the patient in less than 50 chars', examples=['Nitish', 'Amit'])]
    email: EmailStr
    linkedin_url: AnyUrl
    age: int = Field(gt=0, lt=120)
    weight: Annotated[float, Field(gt=0, strict=True)]
    married: Annotated[bool, Field(default=None, description='Is the patient married or not')]
    allergies: Annotated[Optional[List[str]], Field(default=None, max_length=5)]
    contact_details: Dict[str, str]


def update_patient_data(patient: Patient):

    print(patient.name)
    print(patient.age)
    print(patient.allergies)
    print(patient.married)
    print('updated')

patient_info = {'name':'nitish', 'email':'abc@gmail.com', 'linkedin_url':'http://linkedin.com/1322', 'age': '30', 'weight': 75.2,'contact_details':{'phone':'2353462'}}

patient1 = Patient(**patient_info)

update_patient_data(patient1) 