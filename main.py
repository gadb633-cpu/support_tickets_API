from urllib3.util import url
from fastapi import FastAPI, HTTPException,Request
from dal import update_or_adding_query,select_query
from pydantic import BaseModel,Field
from typing import Literal

app = FastAPI()

class Ticket(BaseModel):
    customer_name:str = Field(min_length=1)
    title:str= Field(min_length=1)
    description:str = Field(min_length=5)
    priority:Literal["LOW","MEDIUM","HIGH"]
    
class Status(BaseModel):
    status:Literal["CLOSED","IN_PROGRESS"]

@app.middleware('http')
async def http_middleware(req: Request, call_next):
    print(req.method,req.url)
    result = await call_next(req)
    return result

@app.get("/tickets/summary")
def get_summary():
   summery = {
    "total":select_query("SELECT COUNT(*) as total FROM tickets;",fetchall=False)["total"],
    "open":select_query("SELECT COUNT(*) as open FROM tickets WHERE status = 'OPEN';",fetchall=False)["open"],
    "in_progress":select_query("SELECT COUNT(*) as in_progress FROM tickets WHERE status = 'IN_PROGRESS';",fetchall=False)["in_progress"],
    "closed":select_query("SELECT COUNT(*) as closed FROM tickets WHERE status = 'CLOSED';",fetchall=False)["closed"],
    "high_priority_active":select_query("SELECT COUNT(*) as high_priority_active FROM tickets WHERE  priority = 'HIGH' AND status != 'CLOSED';",fetchall=False)["high_priority_active"]}
   return summery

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

@app.patch("/tickets/{ticket_id}/status")
def patch_status(ticket_id:int,status:Status):
    row = select_by_id(ticket_id)
    if row["status"] == "OPEN":
        result_history = update_or_adding_query("INSERT INTO `status_history`(`old_status`,`ticket_id`,`new_status`) VALUES(%s,%s,%s);",(row["status"],ticket_id,status.status))
        result = update_or_adding_query("UPDATE tickets SET status = %s WHERE id = %s;",(status.status,ticket_id))
        return result
    if row["status"] == "CLOSED":
        raise HTTPException(status_code=409,detail="your are idiot")
    if row["status"] == "IN_PROGRESS":
        result_history = update_or_adding_query("INSERT INTO `status_history`(`old_status`,`ticket_id`,`new_status`) VALUES(%s,%s,%s);",(row["status"],ticket_id,status.status))
        result = update_or_adding_query("UPDATE tickets SET status = %s WHERE id = %s;",(status.status,ticket_id))
        if not result:
            raise HTTPException(status_code=409,detail="your are idiot")
        return result

@app.delete("/tickets/{ticket_id}",status_code=204)
def delete_ticket(ticket_id:int):
    row = select_by_id(ticket_id)
    if row["status"] !="CLOSED":
        raise HTTPException(status_code=409,detail="your are completely idiot!!!")
    update_or_adding_query("DELETE * FROM tickets WHERE id = %s;",(ticket_id,))    

@app.get("/tickets/{ticket_id}")
def select_by_id(ticket_id:int):
    result = select_query("SELECT * FROM tickets WHERE id=%s;",(ticket_id,),fetchall=False)
    if not result:
        raise HTTPException(status_code=404,detail=f"Product with id {ticket_id} not found")
    return result

@app.get("/tickets/{ticket_id}/history")
def get_history(ticket_id:int):
    result = select_query("SELECT * FROM status_history WHERE ticket_id = %s ORDER BY id;",(ticket_id,))
    if not result:
        raise HTTPException(status_code=404,detail=f"Product with id {ticket_id} not found")
    return result