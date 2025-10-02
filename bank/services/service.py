from abc import abstractmethod,ABC
import google.generativeai as genai
import os
from fastapi import APIRouter
from dotenv import load_dotenv

load_dotenv()

router=APIRouter()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
if not GOOGLE_API_KEY:
    raise RuntimeError("Missing GOOGLE_API_KEY in .env")

genai.configure(api_key=GOOGLE_API_KEY)
genemini_model_name = os.getenv("GEMINI_MODEL")
model = genai.GenerativeModel(model_name=genemini_model_name)

MEMORY_N = int(os.getenv("CHATBOT_MEMORY_N", "5"))

# -------- Abstract Class --------
class AbstractClassed(ABC):
    @abstractmethod
    def defifun(self):
        pass

# -------- Concrete Class that Implements Policy --------
class PolicyGenerator(AbstractClassed):
    def defifun(self):
        X = str(365) + " days working"
        Bank_Policy = f''' 
XYZ BANK - POLICY
Live worry free with comprehensive insurance plans.
We work hard to provide the best to our families so that they lead happy and comfortable lives. Certain events like unfortunate death of earning member, critical illness, medical emergencies, accidents, natural and man made calamities etc. can adversely affect our family's well being and finances.
The insurance plans provide you protection from life's uncertainties and avenues to save for your long term financial goals. Buy these products online at your convenience and secure the future of your family today! And finally Bank will be working all the {X}
'''
        return Bank_Policy
    


# -------- Routes --------

@router.get("/")
def home():
    return {"message": "FastAPI backend is running!"}

@router.get("/policy")
def get_policy():
    print("Policy requested, delaying response...")
  #  await asyncio.sleep(5)
    policy = PolicyGenerator().defifun()
    return {"policy": policy}