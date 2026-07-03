carriers = [
    {"id": 1, "code": "GHN", "name": "Giao Hang Nhanh", "max_weight_capacity": 5000, "status": "ACTIVE"},
    {"id": 2, "code": "GHTK", "name": "Giao Hang Tiet Kiem", "max_weight_capacity": 3000, "status": "ACTIVE"},
    {"id": 3, "code": "VTP", "name": "Viettel Post", "max_weight_capacity": 10000, "status": "SUSPENDED"}
]

shipments = [
    {
        "id": 1,
        "carrier_id": 1,
        "order_reference": "ORD-2026-001",
        "total_weight": 4200,
        "dispatch_date": "2026-07-01",
        "shift": "MORNING"
    }
]
from fastapi import FastAPI,HTTPException,status
from pydantic import BaseModel,Field
app = FastAPI()
class Carriers(BaseModel):
    code : str = Field(...,min_length=3)
    name : str = Field(...)
    max_weight_capacity : int = Field(...)
    status : str = Field(...)
class Shipments(BaseModel):
    carrier_id : int
    order_reference : str 
    total_weight : int
    dispatch_date : str
    shift : str
@app.post('/Carriers/create',status_code=status.HTTP_201_CREATED)
def add_carriers(carrier : Carriers):
    new_id = len(carriers) + 1
    for i in carriers:
        if i['code'] == carrier.code:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail='Code has excist')
    if carrier.name == '':
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail='Name cant be empty')
    if len(carrier.name) < 3:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail='Name need higher than 3 symbols')
    if carrier.max_weight_capacity <= 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail='Max weight capacity must higher than 0')
    if carrier.status.upper() not in ('ACTIVE','INACTIVE','SUSPENDED'):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail='Wrong type status')
    new_carrier = carrier.model_dump()
    new_carrier['id'] = new_id
    carriers.append(new_carrier)
    return {'message':'Add new carrier successfully'}
@app.get('/Carrier',status_code=status.HTTP_200_OK)
def display_carrier():
    return {'message':'List Carriers','Data':carriers}
@app.get('/Carriers/{carrier_id}',status_code=status.HTTP_200_OK)
def search_carrier(carrier_id : int):
    flag = False
    for i in carriers:
        if i['id'] == carrier_id:
            flag = True
            return {'message':'Carrier has found','data':i}
    if flag == False:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail='Carrier not found')
@app.put('/Carriers/{carrier_id}',status_code=status.HTTP_200_OK)
def search_update(carrier_id:int,new_carrier_code : str,new_carrier_name: str,new_carrier_max_weight_capacity:int,new_status:str):
    flag = False
    for i in carriers:
        if i['id'] == carrier_id:
            flag = True
            if new_carrier_code == '':
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail='Code cant be empty')
            if new_carrier_name == '':
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail='Name cant be empty')
            if len(new_carrier_name) < 3:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail='Name need higher than 3 symbols')
            if new_carrier_max_weight_capacity <= 0:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail='Max weight capacity must higher than 0')
            if new_status not in ('ACTIVE','INACTIVE','SUSPENDED'):
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail='Wrong type status')
            i['code'] = new_carrier_code
            i['name'] = new_carrier_name
            i['max_weight_capacity'] = new_carrier_max_weight_capacity
            i['status'] = new_status
            return {'message':'Update completed'}
    if flag == False:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail='Carrier not found')
@app.delete('/Carriers/{carrier_id}',status_code=status.HTTP_200_OK)
def delete_search(carrier_id : int):
    flag = False
    for i in carriers:
        if i['id'] == carrier_id:
            flag = True
            carriers.remove(i)
            return {'message':'Delete completed'}
    if flag == False:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail='Carrier not found')
@app.post('/Shipment',status_code=status.HTTP_201_CREATED)
def create_shipment(shipment : Shipments):
    for i in carriers:
        if shipment.carrier_id != i['id']:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail='Carrier id not found')
        if shipment.carrier_id == i['id'] and i['status'] != 'ACTIVE':
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail='STATUS MUST BE ACTIVE')
    if shipment.total_weight <= 0 :
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail='total_weight must higher than 0')
    for i in carriers:
        if i['id'] == shipment.carrier_id and i['max_weight_capacity'] < shipment.total_weight:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail='total weight too heavy')
    if shipment.shift.upper() not in ('MORNING','AFTERNOON','EVENING'):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail='SHIFT NOT VERIFY ')
    new_shipment = shipments.append(shipment.model_dump())
    new_shipment['id'] = len(shipments) + 1
    shipments.append(new_shipment)
    return {'message':'Add shipment complete'}
@app.get('/Shipment',status_code=status.HTTP_200_OK)
def display_shipment():
    return {'message':'list shipment','data':shipments}