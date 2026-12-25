# Lace-up – E-commerce Website

A Django e-commerce web application built during my Python Developer internship at BrainyBeam Info-Tech Pvt. Ltd.

## Features
- User registration and login
- Admin panel: add, edit and delete products (CRUD)
- Product pages with size and quantity selection
- Cart, checkout and saved addresses
- Coupon / discount system with order summary
- Cash on Delivery and Razorpay online payment
- PDF generation using ReportLab

## Tech Stack
Python, Django, SQLite, HTML, CSS, JavaScript, Razorpay API, ReportLab

## How to run
1. Create a virtual environment and install packages: `pip install django razorpay reportlab pillow requests python-dotenv`
2. Create a `.env` file with `SECRET_KEY`, `RAZORPAY_KEY_ID` and `RAZORPAY_KEY_SECRET`
3. Run `python manage.py migrate`
4. Run `python manage.py runserver`
