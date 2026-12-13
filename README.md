# StockMaster – Inventory & Stock Management System

StockMaster is a web-based Inventory and Stock Management System developed using Python and Django. It helps manage product categories, products, stock levels, and stock transactions efficiently.

## Features

- User Registration and Login
- Dashboard with Inventory Overview
- Category Management (Add, View, Update, Delete)
- Product Management (Add, View, Update, Delete)
- Stock In and Stock Out Management
- Automatic Stock Quantity Updates
- Stock Transaction History
- Low Stock Identification
- Product Search and Filtering
- Pagination
- Form Validation and Login Protection

## Technologies Used

- **Backend:** Python, Django
- **Database:** MySQL
- **Frontend:** HTML, CSS, Bootstrap 5
- **Version Control:** Git and GitHub

## Project Structure

```text
StockMaster/
│
├── accounts/
├── config/
├── inventory/
├── templates/
├── .gitignore
├── manage.py
├── requirements.txt
└── README.md
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/aditi-sharma-dev/StockMaster-Inventory-Management-System.git
cd StockMaster-Inventory-Management-System
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root directory.

Add the following variables:

```env
SECRET_KEY=your_secret_key
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost

DB_NAME=stockmaster_db
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_HOST=localhost
DB_PORT=3306
```

### 5. Create the MySQL Database

Create a database named:

```sql
CREATE DATABASE stockmaster_db;
```

### 6. Apply Migrations

```bash
python manage.py migrate
```

### 7. Run the Development Server

```bash
python manage.py runserver
```

Open your browser:

```text
http://127.0.0.1:8000/
```

## Database Models

- **Category:** Stores product categories.
- **Product:** Stores product details, price, quantity, and minimum stock level.
- **StockTransaction:** Records stock-in and stock-out activities.

## Author

**Aditi Sharma**

GitHub: [aditi-sharma-dev](https://github.com/aditi-sharma-dev)

## License

This project is developed for learning and portfolio purposes.