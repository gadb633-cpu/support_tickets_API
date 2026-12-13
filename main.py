from fastapi import FastAPI, HTTPException
from dal import update_or_adding_query,select_query
from pydantic import BaseModel,Field
from typing import Literal

app = FastAPI()

class Ticket(BaseModel):
    customer_name:str
    title:str
    description:str = Field(min_length=5)
    priority:Literal["LOW","MEDIUM","HIGH"]

# @app.middleware('http')
# async def http_middleware(req: Request, call_next):
#     result = await call_next(req)
#     return result
    
@app.post("/tickets",status_code=201)
def create_ticket(ticket:Ticket):
    result = update_or_adding_query("INSERT INTO tickets(customer_name,title,description,priority) VALUES(%s,%s,%s,%s);",
    (ticket.customer_name,ticket.title,ticket.description,ticket.priority))
    return result

@app.get("/tickets")
def get_by_priority_and_status(priority:str=None,status:str = None):
    query= "SELECT * FROM tickets WHERE 1=1"
    params=[]
    if priority:
        query += " AND priority = %s"
        params.append(priority)
    if status:
        query += " AND status = %s"
        params.append(status)
    result = select_query(query,tuple(params))
    return result
            
@app.get("/tickets/{ticket_id}")
def select_by_id(ticket_id:int):
    result = select_query("SELECT * FROM tickets WHERE id=%s;",(ticket_id,))
    if not result:
        raise HTTPException(status_code=404,detail=f"Product with id {ticket_id} not found")
    return result