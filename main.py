# Grocery Delivery App — COMPLETE LOGIC BY @ PRADIP KUMAR @


from fastapi import FastAPI, Query, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional

app = FastAPI()


#  DATA STORAGE


grocery_items = [
    {"id": 1, "name": "Rice", "price": 60, "category": "Grains", "in_stock": True},
    {"id": 2, "name": "Milk", "price": 50, "category": "Dairy", "in_stock": True},
    {"id": 3, "name": "Bread", "price": 40, "category": "Bakery", "in_stock": False},
    {"id": 4, "name": "Apple", "price": 120, "category": "Fruits", "in_stock": True},
    {"id": 5, "name": "Eggs", "price": 80, "category": "Dairy", "in_stock": True},
]

cart = []
orders = []
deliveries = []
order_counter = 1


#  HELPER FUNCTIONS


def find_item(item_id: int):
    return next((item for item in grocery_items if item["id"] == item_id), None)

def calculate_total(price: int, quantity: int):
    return price * quantity


#  HOME


@app.get("/")
def home():
    return {"message": "Welcome to Grocery Delivery API"}


#  GROCERY ITEMS (GET)


@app.get("/grocery-items")
def get_all_items():
    return {"items": grocery_items, "total": len(grocery_items)}

@app.get("/grocery-items/filter")
def filter_items(
    category: Optional[str] = None,
    min_price: Optional[int] = None,
    max_price: Optional[int] = None
):
    result = grocery_items

    if category:
        result = [i for i in result if i["category"].lower() == category.lower()]

    if min_price is not None:
        result = [i for i in result if i["price"] >= min_price]

    if max_price is not None:
        result = [i for i in result if i["price"] <= max_price]

    return {"filtered_items": result}

@app.get("/grocery-items/{item_id}")
def get_item(item_id: int):
    item = find_item(item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    return {"item": item}

@app.get("/grocery-items/summary")
def summary():
    in_stock = [i for i in grocery_items if i["in_stock"]]
    out_stock = [i for i in grocery_items if not i["in_stock"]]

    return {
        "total": len(grocery_items),
        "in_stock": len(in_stock),
        "out_of_stock": len(out_stock)
    }


#  POST (ADD ITEM)


class NewItem(BaseModel):
    name: str = Field(..., min_length=2)
    price: int = Field(..., gt=0)
    category: str
    in_stock: bool = True

@app.post("/grocery-items", status_code=201)
def add_item(item: NewItem):
    new_id = max(i["id"] for i in grocery_items) + 1

    new_item = {
        "id": new_id,
        "name": item.name,
        "price": item.price,
        "category": item.category,
        "in_stock": item.in_stock
    }

    grocery_items.append(new_item)
    return {"message": "Item added", "item": new_item}


#  UPDATE (PUT)


@app.put("/grocery-items/{item_id}")
def update_item(item_id: int, price: Optional[int] = None, in_stock: Optional[bool] = None):
    item = find_item(item_id)

    if not item:
        raise HTTPException(status_code=404, detail="Item not found")

    if price is not None:
        item["price"] = price

    if in_stock is not None:
        item["in_stock"] = in_stock

    return {"message": "Item updated", "item": item}


#  DELETE

@app.delete("/grocery-items/{item_id}")
def delete_item(item_id: int):
    item = find_item(item_id)

    if not item:
        raise HTTPException(status_code=404, detail="Item not found")

    grocery_items.remove(item)
    return {"message": "Item deleted"}


#  CART SYSTEM


@app.post("/cart/add")
def add_to_cart(item_id: int = Query(...), quantity: int = Query(1)):

    item = find_item(item_id)

    if not item:
        raise HTTPException(status_code=404, detail="Item not found")

    if not item["in_stock"]:
        raise HTTPException(status_code=400, detail="Item out of stock")

    for c in cart:
        if c["item_id"] == item_id:
            c["quantity"] += quantity
            c["subtotal"] = calculate_total(item["price"], c["quantity"])
            return {"message": "Cart updated", "cart": c}

    subtotal = calculate_total(item["price"], quantity)

    new_cart = {
        "item_id": item_id,
        "name": item["name"],
        "quantity": quantity,
        "subtotal": subtotal
    }

    cart.append(new_cart)

    return {"message": "Added to cart", "cart": new_cart}

@app.get("/cart")
def view_cart():
    total = sum(c["subtotal"] for c in cart)
    return {"cart": cart, "total": total}

@app.delete("/cart/{item_id}")
def remove_cart(item_id: int):
    for c in cart:
        if c["item_id"] == item_id:
            cart.remove(c)
            return {"message": "Item removed"}
    raise HTTPException(status_code=404, detail="Item not in cart")


#  CHECKOUT → ORDER


class Checkout(BaseModel):
    customer_name: str
    address: str

@app.post("/cart/checkout")
def checkout(data: Checkout):
    global order_counter

    if not cart:
        raise HTTPException(status_code=400, detail="Cart is empty")

    total = sum(c["subtotal"] for c in cart)

    order = {
        "order_id": order_counter,
        "customer": data.customer_name,
        "items": cart.copy(),
        "total": total
    }

    orders.append(order)
    cart.clear()

    order_counter += 1

    return {"message": "Order placed", "order": order}

@app.get("/orders")
def get_orders():
    return {"orders": orders}

#  DELIVERY SYSTEM

@app.post("/delivery/start")
def start_delivery(order_id: int):

    order = next((o for o in orders if o["order_id"] == order_id), None)

    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    delivery = {
        "order_id": order_id,
        "status": "Out for delivery"
    }

    deliveries.append(delivery)

    return {"message": "Delivery started", "delivery": delivery}

@app.put("/delivery/complete/{order_id}")
def complete_delivery(order_id: int):

    for d in deliveries:
        if d["order_id"] == order_id:
            d["status"] = "Delivered"
            return {"message": "Order delivered"}

    raise HTTPException(status_code=404, detail="Delivery not found")

#  ADVANCED (SEARCH + SORT + PAGINATION)


@app.get("/grocery-items/browse")
def browse_items(
    keyword: Optional[str] = None,
    sort_by: str = "price",
    order: str = "asc",
    page: int = 1,
    limit: int = 3
):
    result = grocery_items

    if keyword:
        result = [i for i in result if keyword.lower() in i["name"].lower()]

    if sort_by in ["price", "name"]:
        result = sorted(result, key=lambda x: x[sort_by], reverse=(order == "desc"))

    total = len(result)
    start = (page - 1) * limit
    paginated = result[start:start + limit]

    return {
        "total": total,
        "page": page,
        "total_pages": -(-total // limit),
        "items": paginated
    }

# order search api 

@app.get("/orders/search")
def search_orders(customer: str):
    result = [o for o in orders if customer.lower() in o["customer"].lower()]

    if not result:
        return {"message": "No orders found"}

    return {"orders": result}

# delivery check status 

@app.get("/delivery/status/{order_id}")
def check_delivery(order_id: int):

    for d in deliveries:
        if d["order_id"] == order_id:
            return {"status": d["status"]}

    return {"error": "Delivery not found"}

# empty cart handling 

@app.get("/delivery/status/{order_id}")
def check_delivery(order_id: int):

    for d in deliveries:
        if d["order_id"] == order_id:
            return {"status": d["status"]}

    return {"error": "Delivery not found"}