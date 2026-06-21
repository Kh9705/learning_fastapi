from fastapi import FastAPI,Path,HTTPException,Query
import json
from fastapi.responses import JSONResponse
from pydantic import BaseModel,Field,computed_field
from typing import Annotated,Literal,Optional
app= FastAPI()



class Patient(BaseModel):
    id: Annotated[str,Field(...,description="ID OF THE PATIENT",example=['POO1'])]

    name:Annotated[str,Field(...,description="Name of the patient")]
    city:Annotated[str,Field(...,description="City where you live in")]
    age:Annotated[int,Field(...,gt=0,lt=120,description="Age of the patient")]
    gender:Annotated[Literal['male','female','others'],Field(...,description="Gender of the patient")]
    height:Annotated[float,Field(...,gt=0,description="Height of the patient in mtrs")]
    weight:Annotated[float,Field(...,gt=0,description="Weight of the patient in kgs")]

    @computed_field
    @property
    def bmi(self)->float:
        return round(self.weight/(self.height**2),2)

    @computed_field
    @property

    def verdict(self)->str:
        if self.bmi<18.5 :
            return 'Under-weight'
        elif self.bmi<25:
            return 'Normal'
        elif self.bmi<30:
            return 'Overweight'
        else:
            return 'Obese'


class PatientUpdate(BaseModel):
    name: Annotated[Optional[str], Field(default=None)]
    city: Annotated[Optional[str], Field(default=None)]
    age: Annotated[Optional[int], Field(default=None, gt=0)]
    gender: Annotated[Optional[Literal['male', 'female']], Field(default=None)]
    height: Annotated[Optional[float], Field(default=None, gt=0)]
    weight: Annotated[Optional[float], Field(default=None, gt=0)]


# dictionary
def load_data():
    with open("patients.json","r") as f:
        data= json.load(f)
    
    return data

#to json
def save_data(data):

    with open('patients.json','w')as f:
        json.dump(data,f)
    

@app.get("/")

def hello():
    return {'message':'Patient Management System'}

@app.get("/about")

def about():
    return {'message':'A fully functional API to manage patient records'}




@app.get("/view")

def v():
    data= load_data()

    return data



@app.get("/patient/{patient_id}")

def p(patient_id: str=Path(...,description='ID of patient in DB',example='P001')):

    data= load_data()

    if patient_id in data:
        return data[patient_id]
    
    raise HTTPException(status_code=404,detail='Patient not found')

@app.get("/sort")
def sort(
    sort_by: str = Query(..., description='Sort by: height, weight, bmi'),
    order: str = Query('asc', description='asc or desc')
):

    allowed_fields = ['height', 'weight', 'bmi']
    allowed_order = ['asc', 'desc']

    if sort_by not in allowed_fields:
        raise HTTPException(
            status_code=404,
            detail=f'Select only these {allowed_fields}'
        )

    if order not in allowed_order:
        raise HTTPException(
            status_code=404,
            detail=f'Select only these {allowed_order}'
        )

    data = load_data()

    rev = True if order == 'desc' else False

    sort_data = sorted(
        data.values(),
        key=lambda x: x.get(sort_by),
        reverse=rev
    )

    return sort_data
    


@app.post("/create")

def create_patient(patient: Patient):

    #load existing data
    data= load_data()

    #check if the patient already exist we will raise error
    if patient.id in data:
        raise HTTPException(status_code= 400,detail='Patient already exist')
    
    #new patient add to dataset
    data[patient.id]= patient.model_dump(exclude=['id'])  #convert json to dictionary

    #save into json file

    save_data(data)


    return JSONResponse(status_code=201,content={'message':'patient created succesfully'})

@app.put("/edit/{patient_id}")

def  update_patient(patient_id:str,patient_update: PatientUpdate):

    data= load_data()

    if patient_id not in data:
        raise HTTPException(status_code=404,detail='Patient not found')
    
    existing_patient_info= data[patient_id]

    updated_patient_info= patient_update.model_dump(exclude_unset=True)

    for key,value in updated_patient_info.items():
        existing_patient_info[key]= value

    existing_patient_info['id']= patient_id
    patient_pydantic_object=Patient(**existing_patient_info)

    existing_patient_info=patient_pydantic_object.model_dump(exclude='id')

    data[patient_id]= existing_patient_info

    save_data(data)
    
    return JSONResponse(status_code=200,content={'message':'Patient updated successfully'})
 

@app.delete("/delete/{patient_id}")

def delete_patient(patient_id:str):
    
    data= load_data()

    if patient_id not in data:
        raise HTTPException(status_code=404,detail='Patient not found')
    
    del data[patient_id]

    save_data(data)

    return JSONResponse(status_code=200,content={'message':'Patient Deleted'})