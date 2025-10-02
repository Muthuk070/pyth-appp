# main.py
from dotenv import load_dotenv
load_dotenv()
from fastapi.middleware.cors import CORSMiddleware
from bank.services import service
# ✅ Import DB + model
from bank.models.db.db import Base, engine, SessionLocal
from fastapi import FastAPI
from bank.api import auth, user, transaction

# Create tables after importing models
Base.metadata.create_all(bind=engine)


app = FastAPI()

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Limit to http://localhost:3000 in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],

)

'''
Argument	            Meaning
allow_origins=["*"]	    Allow any domain to access this backend (use caution in production!)
allow_credentials=True	Allow cookies, authentication headers (like JWT tokens)
allow_methods=["*"]	    Allow all HTTP methods: GET, POST, PUT, DELETE, etc.
allow_headers=["*"]	    Allow all headers (like Content-Type, Authorization, etc.)
'''

app.include_router(auth.router, prefix="/auth", tags=["Authentication"])
app.include_router(user.router, prefix="/user", tags=["Dashboard"])
app.include_router(transaction.router, prefix="/txn", tags=["Transactions"])
app.include_router(service.router,prefix="/servi",tags=["Servicesworks"])


#uvicorn main:app --reload --port 5000
