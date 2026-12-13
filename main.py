from fastapi import FastAPI, Request
from dal import update_or_adding_query,select_query
from pydantic import BaseModel
from typing import Literal

app = FastAPI()

class Ticket(BaseModel):
    customer_name:str
    title:str
    description:str
    priority:Literal["LOW","MEDIUM","HIGH"]

@app.middleware('http')
async def http_middleware(req: Request, call_next):
    result = await call_next(req)
    return result
    
@app.post("/tickets")
def create_ticket(ticket:Ticket):
    result = update_or_adding_query("INSERT INTO tickets(customer_name,title,description,priority) VALUES(%s,%s,%s,%s);",
    (ticket.customer_name,ticket.title,ticket.description,ticket.priority))
    return result

@app.get("/all")
def get_all():
    new_id = select_query("SELECT * FROM tickets;")
    return new_id