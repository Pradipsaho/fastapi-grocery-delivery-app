#  FastAPI Grocery Delivery App by pradip kumar

 A complete backend system built using FastAPI as part of internship training. which is innomatics research lab intern 

##  Project Overview for my project

This project simulates a real-world grocery delivery system where users can:
- Browse grocery items
- Add items to cart
- Place orders
- Track delivery status

---

##  Features Implemented 

###  Day 1 – GET APIs
- Home route
- Get all items
- Get item by ID
- Summary endpoint

###  Day 2 – Query Parameters
- Filter by category
- Filter by price range

### Day 3 – POST + Validation
- Add new grocery item (Pydantic validation)

###  Day 4 – CRUD Operations
- Update item
- Delete item

### Day 5 – Multi-Step Workflow
- Cart → Checkout → Order → Delivery

###  Day 6 – Advanced APIs
- Search items
- Sort results
- Pagination
- Combined browsing API

---

##  Technologies Used
- FastAPI
- Python
- Pydantic

---

##  How to Run

```bash
uvicorn main:app --reload
