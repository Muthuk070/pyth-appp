'''
try:
 class Tyre():
    def CEAT(self):
        g="good condition, too good rating for 10 is 8.9"
        return g

 class Car():
   # store02=Tyre().CEAT();
    def Gdetails(self):
        x=99;
        y="inhufbwhnfcnwjncjiwncihbcuhwbch";
        z=y+','+str(x)
        return z
    
    def swift(self):
        store01=self.Gdetails()
        store03=Tyre().CEAT()
        print(store01)
      
        print("Tyre details:",store03)

 C=Car();
 C.swift() 

except Exception as e:
     print(e)
'''
'''
class Vechile():
   def __init__(self,brand):
      self.brand=brand
      
   def start(self):
      return f"{self.brand} vechile started..."  
           
class Car(Vechile):
      def __init__(self,brand,modell):
         super().__init__(brand) 
         self.modell=modell

      def started(self):
        p=super().start()   
        return f"{p},Model: {self.modell} car is now running"


C1=Car("Marutzi","Swift")
print(C1.started())
'''
'''
from decimal import Decimal

z = Decimal('0.1') + Decimal('0.2')
print(z)                # Looks like 0.3
print(repr(z))          # Shows the imprecision
print(z == Decimal('0.3'))         # False!
'''

#import secrets
#print(secrets.token_urlsafe(64))



import requests

url = "http://127.0.0.1:5043/chatbot"  # update port
token = "nJ1Eht8gf5x4lwyi2rdv42h9whNNBSlW1hwxGLu-Nb5q-Gy10FWglGpd1DfcsEKSh3pXxcOhXtTA_6VAbaJt7w"

payload = {
    "username": "muthu",
    "questions": "Hello"
}

headers = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {token}"
}

try:
    response = requests.post(url, headers=headers, json=payload, timeout=5)  # 5-second timeout
    print("Status Code:", response.status_code)
    print("Response:", response.text)
except requests.exceptions.RequestException as e:
    print("Request failed:", e)

input("Press Enter to exit...")
