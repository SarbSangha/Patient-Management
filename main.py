from fastapi import FastAPI,HTTPException
import json
from pydantic import BaseModel,Field,computed_field
from typing import Optional,Annotated,Literal
from fastapi.responses import JSONResponse

app=FastAPI()
def load_data():
    with open ('patients.json','r') as f:
        data=json.load(f)
    return data

def save_data(data):
    with open ('patients.json','w') as f:
        json.dump(data,f)

@app.get('/')
def home():
    return({'message','Welcome to the home '})


@app.get("/view")
def view():
    data=load_data()
    return data
    


class Patient_update(BaseModel):
    name:Annotated[Optional[str] ,Field(description='name of patient',examples=['anurag'],default=None)]
    city:Annotated[Optional[str] ,Field(description='City of the patient',examples=['noida'],default=None)]
    age:Annotated[Optional[int] ,Field(description='age of the patient',examples=['18'],default=None)]
    gender:Annotated[Optional[Literal['male','female']] ,Field(description='gender of patient',examples=[''],default=None)]
    height:Annotated[Optional[float] ,Field(gt=0,description='height',examples=[''],default=None)]
    weight:Annotated[Optional[float] ,Field(gt=0,description='weight',examples=[''],default=None)]


class Patient(BaseModel):
    id:Annotated[str ,Field(...,description='id of patient',examples=['P001'])]
    name:Annotated[str ,Field(...,description='name of patient',examples=['anurag'])]
    city:Annotated[str ,Field(...,description='City of the patient',examples=['noida'])]
    age:Annotated[int ,Field(...,description='age of the patient',examples=['18'])]
    gender:Annotated[Literal['male','female'] ,Field(...,description='gender of patient',examples=[''])]
    height:Annotated[float ,Field(...,gt=0,description='height',examples=[''])]
    weight:Annotated[float ,Field(...,gt=0,description='weight',examples=[''])]
    @computed_field
    @property
    def bmi (self)->float:
        bmi=round(self.weight/(self.height**2),2)
        return bmi
    
    @computed_field
    @property
    def verdict(self)->str:
        if self.bmi<18.5:
            return 'Underweight'
        elif self.bmi<25:
            return 'normal'
        elif self.bmi<30:
            return 
        else:
            return 'obese'

@app.put('/update/{patient_id}')
def update_patient(patient_id: str,patient_update:Patient_update):
    data=load_data()

    if patient_id not in data:
        raise HTTPException(status_code=404, detail='patient not found')
    existing_patient_info = data[patient_id]

    update_patient_info=patient_update.model_dump(exclude_unset=True)

    for key,value in update_patient_info.items():
        existing_patient_info[key]=value

    existing_patient_info['id']=patient_id
    pydantic_object =Patient(**existing_patient_info)

    existing_patient_info=pydantic_object.model_dump(exclude='id')

    data[patient_id]=existing_patient_info

    save_data(data)

    raise HTTPException(status_code=200,detail={'message':'ok bro'})



@app.delete('/delete/{patient_id}')
def delete_patient(patient_id:str):
    data=load_data()

    if patient_id not in data:
        raise HTTPException(status_code=404, detail='patient not found')
    
    del data[patient_id]
    save_data(data)

    raise HTTPException(status_code=200,detail="deleted scuess fully")


@app.post('/create')
def create_patient(patient:Patient):# patient is pydantic object
    # load existing data
    data=load_data()

    # check if patient exist
    if patient.id in data:
        raise HTTPException(status_code=400,detail='Patient already exists')


    #  add new patient if not exist
    data[patient.id]=patient.model_dump(exclude=['id'])# model_dump convert pydantic object to dictionary
    
    # data saved
    save_data(data)

    # return response every thing done

    return JSONResponse(status_code=201,content={'message':'success'})