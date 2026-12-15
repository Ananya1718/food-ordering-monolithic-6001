# Foodie – Online Food Ordering Application

## Project Overview
Foodie is an online food ordering application developed using a monolithic architecture. It allows customers to browse restaurants, view menus, add food items to a shopping cart, place orders, make simulated payments, and track deliveries.

## Technologies Used
- **Frontend:** HTML, CSS
- **Backend:** Python, Flask
- **Database:** SQLite
- **Development Tool:** Visual Studio Code

## Application Modules
1. User Management – Customer registration and login.
2. Restaurant Management – Displays restaurant information.
3. Menu Management – Displays food items, descriptions and prices.
4. Shopping Cart – Add, update and remove food items.
5. Order Management – Places orders and generates order details.
6. Payment Management – Simulates payment and updates payment status.
7. Order Tracking – Displays order status.
8. Delivery Management – Assigns delivery details and updates delivery status.

## Architecture
The application follows a monolithic architecture. All eight modules are integrated into a single Flask application and use a shared SQLite database.

## Project Structure
```text
food-ordering-monolithic/
│
├── app.py
├── requirements.txt
├── database/
│   └── foodie.db
├── templates/
├── static/
├── documentation/
├── diagrams/
└── screenshots/
```

## How to Run the Application

1. Install Python.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Run the application:

```bash
python app.py
```

4. Open the browser and visit:

```text
http://127.0.0.1:5000
```

## Database
The application uses SQLite to store customer details, restaurants, menu items, orders, order items, payments and delivery information.

## Project Type
Academic Project – Online Food Ordering Application using Monolithic Architecture.