from fastapi import FastAPI, Response, HTTPException
from pydantic import BaseModel, Field, EmailStr
from typing import Optional

app = FastAPI()

class MealCreate(BaseModel):
  name: str = Field(min_length = 2, max_length = 100)
  description: str = Field(min_length = 10, max_length = 100)
  price: float = Field(gt= 0)
  category: str = Field(min_length = 5, max_length = 30)
  is_available: bool 

class MealUpdate(BaseModel):
  name: str|None = Field(default=None, examples=[None])
  description: str|None = Field(default=None, examples=[None])
  price: float|None = Field(default=None, examples=[None])
  category: str|None = Field(default=None, examples=[None])
  is_available: bool|None = Field(default=None, examples=[None])


class Customer(BaseModel):
  name: str = Field(min_length = 3, max_length=100)
  email: EmailStr
  phone: str

class Delivery_address(BaseModel):
  street: str
  city: str
  state: str

class OrderMeal(BaseModel):
  meal_id: int
  quantity: int = Field(gt = 0)

class CreateOrder(BaseModel):
  customer: Customer
  delivery_address: Delivery_address
  items: list[OrderMeal]
  total_amount: float
  payment_method: str
  status: str = Field(default = "pending")

class UpdateOrder(BaseModel):
  order_id: Optional[int] = Field(default=None, examples=[None])
  customer: Optional[Customer] = Field(default=None, examples=[None])
  delivery_address: Optional[Delivery_address] = Field(default=None, examples=[None])
  items: Optional[list[OrderMeal]] = Field(default=None, examples=[None])
  total_amount: Optional[float] = Field(default=None, examples=[None])
  payment_method: Optional[str] = Field(default=None, examples=[None])
  status: Optional[str] = Field(default=None, examples=[None])

  
class OrderResponse(BaseModel):
  order_id: Optional[int] = None
  customer: Optional[Customer] = None
  delivery_address: Optional[Delivery_address] = None
  items: Optional[list[OrderMeal]] = None
  total_amount: Optional[float] = None
  status: Optional[str] = None

  

meals = [
    {
      "id": 1,
      "name":"Jollof Rice",
      "description": "Jollof rice is one of the most popular delicacy in Nigeria and Africa at large.",
      "price": 4500,
      "category": "Continental",
      "is_available": True
    },
    {
      "id": 2,
      "name":"Iyan & Egusi",
      "description": "Iyan(yoruba name) known as pounded yam is a delicacy of yoruba people of Nigeria.",
      "price": 2700,
      "category": "Local",
      "is_available": True
    }
]

orders = [
  {
    "order_id": 1,
    "customer": {
      "name": "Chidi Okafor",
      "email": "chidi@email.com",
      "phone": "+2348023456789"
    },
    "delivery_address": {
      "street": "No 56 ndibuisi road", 
      "city": "enugu",
      "state": "Enugu state."
    },
    "items": [],
    "total_amount": 34000,
    "payment_method": "cash",
    "status": "pending"
  }
]

@app.get("/")
def read_root():
    return "Welcome to Naija Chop, home of Nigeria special delicacies. Try us once and become trap into our web 😂."

@app.get("/health")
def get_health_status(response: Response):
    response.status_code = 200
    return {
        "status": response.status_code,
        "is_ok": True
    }

@app.get("/meals")
def get_meals(category = None, is_available = None, search = None):
  if category:
    selected_meal = []
    for meal in meals:
      if meal["category"].lower() == category.lower():
        selected_meal.append(meal)
    return selected_meal
      
  if is_available:
    selected_meal = []
    for meal in meals:
      if str(is_available).lower() == str(meal["is_available"]).lower():
        selected_meal.append(meal)
    return selected_meal
      
  if search:
    selected_meal = []
    for meal in meals:
      if search.lower() in meal["name"].lower():
        selected_meal.append(meal)
    return selected_meal
    
  return meals

@app.get("/meals/{meal_id}")
def get_specific_meal(meal_id: int):
  for meal in meals:
    if meal["id"] == meal_id:
      return meal

  raise HTTPException(status_code = 404, detail = "Meal not in inventory.")


@app.post("/meals", status_code = 201)
def create_meal(meal: MealCreate):
  new_meal = meal.model_dump()

  new_id = max(m["id"] for m in meals) + 1

  new_meal["id"] = new_id

  meals.append(new_meal)

  return new_meal

@app.put("/meals/{meal_id}")
def update_meal(meal_id: int, updated: MealUpdate):
  trans_update = updated.model_dump(exclude_none = True)
  for i, meal in enumerate(meals):
    if meal["id"] == meal_id:
      meals[i].update(trans_update)
      return meals[i]

  raise HTTPException(status_code = 404, detail = "Meal not Found: Can't update null meal.")


@app.delete("/meals/{meal_id}")
def delete_meal(meal_id: int):
  for i, meal in enumerate(meals):
    if meal["id"] == meal_id:
      meals.pop(i)
      return {
        "msg": "Meal deleted successfully"
      }
  raise HTTPException(status_code = 404, detail = "Meal not Found")


# Order endpoints

@app.get("/orders")
def get_orders(status = None, customer_email = None):

  if status:
    selected_order = []
    for order in orders:
      if order["status"] == status:
        selected_order.append(order)
    return selected_order

  if customer_email:
    selected_order = []
    for order in orders:
      if order["customer"]["email"] == customer_email:
        selected_order.append(order)

    return selected_order
      
  return orders

@app.get("/orders/{order_id}", response_model = OrderResponse)
def get_specific_order(order_id:int):
  for order in orders:
    if order["order_id"] == order_id:
      return order

  raise HTTPException(status_code = 404, detail="Order doesn't exist!.")

@app.post("/orders", status_code = 201)
def create_order(order: CreateOrder):
  
  new_order = order.model_dump()

  order_meal_ids = []

  for order_meal in new_order["items"]:
    order_meal_ids.append(order_meal["meal_id"])

  for meal in meals:
    if not meal["is_available"]:
      raise HTTPException(status_code = 431, detail = f"{meal["name"]} is not available at the moment.")
  
    if meal["id"] in order_meal_ids:
      order_meal_ids.remove(meal["id"])
    
  
  if order_meal_ids:
    raise HTTPException(status_code = 404, detail = f"Meal in order does not exist!.")
    
  
  new_id = len(orders) + 1

  new_order["order_id"] = new_id

  orders.append(new_order)

  return new_order

@app.put("/orders/{order_id}")
def update_order(order_id: int, updated: UpdateOrder):
  for idx, order in enumerate(orders):
    if order["order_id"] == order_id:
      trans_updated = updated.model_dump(exclude_none = True)
      orders[idx].update(trans_updated)

      return orders[idx]

  raise HTTPException(status_code = 404, detail = "Order doesn't exist!.")

@app.delete("/orders/{order_id}")
def cancel_order(order_id: int):
  for i, order in enumerate(orders):
    if order["order_id"] == order_id:
      orders[i].update({"status": "Cancelled"})
      return order

  raise HTTPException(status_code = 404, detail = "Order doesn't exist!.")

  


  
    
    
  
    
    
      
      
      
    
      
    

