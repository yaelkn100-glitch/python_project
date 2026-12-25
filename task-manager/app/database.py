import aioodbc

# פרטי ההתחברות למסד הנתונים TaskManager
CONNECTION_STRING = (
    r"DRIVER={SQL Server};"
    r"SERVER=LAPTOP-HATQV12K\SQLEXPRESS;"
    r"DATABASE=TaskManager;"
    r"Trusted_Connection=yes;"
)

# פותחת חיבור חדש למסד הנתונים
async def get_connection():
    return await aioodbc.connect(dsn=CONNECTION_STRING)