# Monolithic Architecture – Food Ordering Application

## 1. Introduction
The Online Food Ordering Application is developed using Monolithic Architecture. In this architecture, all application modules are integrated into a single application.

## 2. Architecture Overview
The application uses a Flask backend, HTML and CSS frontend, and SQLite database. The frontend communicates with the Flask application, which handles all business logic and database operations.

## 3. Modules
The application consists of eight modules:

1. User Management – Handles user registration and login.
2. Restaurant Management – Displays restaurant information.
3. Menu Management – Displays food items and prices.
4. Shopping Cart – Allows users to add, update and remove items.
5. Order Management – Handles order placement.
6. Payment Management – Simulates payment processing.
7. Order Tracking – Displays order status.
8. Delivery Management – Manages delivery details and status.

## 4. Database
SQLite is used to store user, restaurant, menu, order, payment and delivery information.

## 5. Advantages
- Simple to develop and manage.
- All modules are maintained in one application.
- Easy communication between modules.
- Suitable for small and medium-sized applications.

## 6. Conclusion
The application demonstrates how multiple functionalities can work together within a single Flask application using Monolithic Architecture.