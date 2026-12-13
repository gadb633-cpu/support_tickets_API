import mysql.connector as sql

def connection_to_db():
    try:
        con = sql.connect(
            host="127.0.0.1",
            port=3305,
            user="root",
            password="kodkod",
            database="mysql",
            use_pure=True)
        return con
    except Exception as e:
        print(e)

def select_query(query,params=(),fetchall=True):
    con = connection_to_db()
    try:
        cursor = con.cursor(dictionary=True)
        cursor.execute(query,params)
        if fetchall:
            result = cursor.fetchall()
        else:
            result = cursor.fetchone()    
        return result
    except Exception as e:
        print(e)
    finally:
        cursor.close()
        con.close()
        
def update_or_adding_query(query,params= ()):
    con = connection_to_db()    
    try:
        cursor = con.cursor(dictionary=True)
        cursor.execute(query,params)
        con.commit()
        return cursor.lastrowid or cursor.rowcount
    except Exception as e:
        print(e)
    finally:
        cursor.close()
        con.close()