import os
import sys
import random
from datetime import datetime, timedelta

# Add backend root to Python path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.db.database import engine, Base, SessionLocal
from app.db.models import Customer, Category, Product, Order, OrderItem, Payment, InventoryLog

def seed_database():
    print("Recreating database tables...")
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    session = SessionLocal()

    try:
        print("Seeding categories...")
        categories_data = [
            {"name": "Electronics", "description": "Gadgets, devices, and accessories"},
            {"name": "Apparel", "description": "Clothing, footwear, and fashion items"},
            {"name": "Home & Kitchen", "description": "Home decor, cookware, and appliances"},
            {"name": "Books", "description": "Fiction, non-fiction, and technical books"},
            {"name": "Fitness", "description": "Exercise equipment, apparel, and supplements"},
        ]
        categories = []
        for cat in categories_data:
            c = Category(name=cat["name"], description=cat["description"])
            session.add(c)
            categories.append(c)
        session.flush()

        print("Seeding products...")
        products_data = [
            # Electronics
            {"name": "Wireless Noise-Canceling Headphones", "cat": "Electronics", "price": 249.99, "stock": 45},
            {"name": "Ultra HD Smart Monitor 27-inch", "cat": "Electronics", "price": 399.99, "stock": 30},
            {"name": "Ergonomic Mechanical Keyboard", "cat": "Electronics", "price": 129.50, "stock": 80},
            {"name": "Portable Power Bank 20000mAh", "cat": "Electronics", "price": 49.99, "stock": 150},
            # Apparel
            {"name": "Premium Cotton Hoodie", "cat": "Apparel", "price": 59.99, "stock": 120},
            {"name": "Slim Fit Denim Jeans", "cat": "Apparel", "price": 79.90, "stock": 90},
            {"name": "Breathable Running Shoes", "cat": "Apparel", "price": 119.00, "stock": 60},
            # Home & Kitchen
            {"name": "Espresso Coffee Machine", "cat": "Home & Kitchen", "price": 299.99, "stock": 25},
            {"name": "Stainless Steel Cookware Set", "cat": "Home & Kitchen", "price": 189.99, "stock": 40},
            {"name": "Robot Vacuum Cleaner", "cat": "Home & Kitchen", "price": 349.50, "stock": 20},
            # Books
            {"name": "Designing Data-Intensive Applications", "cat": "Books", "price": 45.00, "stock": 100},
            {"name": "Clean Code Architecture Guide", "cat": "Books", "price": 39.99, "stock": 85},
            {"name": "Python for Data Analysis", "cat": "Books", "price": 42.50, "stock": 110},
            # Fitness
            {"name": "Adjustable Dumbbell Set", "cat": "Fitness", "price": 199.99, "stock": 35},
            {"name": "Non-Slip Yoga Mat", "cat": "Fitness", "price": 29.99, "stock": 200},
            {"name": "Smart Fitness Tracker Band", "cat": "Fitness", "price": 89.99, "stock": 75},
        ]

        cat_map = {c.name: c.id for c in categories}
        products = []
        for p in products_data:
            prod = Product(
                category_id=cat_map[p["cat"]],
                name=p["name"],
                description=f"High quality {p['name']} from our official line.",
                price=p["price"],
                stock_quantity=p["stock"]
            )
            session.add(prod)
            products.append(prod)
        session.flush()

        print("Seeding customers...")
        customers_data = [
            {"name": "Aarav Sharma", "email": "aarav.sharma@example.com", "phone": "+91-9876543210", "city": "Bangalore", "state": "Karnataka"},
            {"name": "Priya Patel", "email": "priya.patel@example.com", "phone": "+91-9876543211", "city": "Mumbai", "state": "Maharashtra"},
            {"name": "Rohan Gupta", "email": "rohan.gupta@example.com", "phone": "+91-9876543212", "city": "Delhi", "state": "Delhi"},
            {"name": "Ananya Reddy", "email": "ananya.reddy@example.com", "phone": "+91-9876543213", "city": "Hyderabad", "state": "Telangana"},
            {"name": "Vikram Singh", "email": "vikram.singh@example.com", "phone": "+91-9876543214", "city": "Chennai", "state": "Tamil Nadu"},
            {"name": "Siddharth Nair", "email": "siddharth.nair@example.com", "phone": "+91-9876543215", "city": "Kochi", "state": "Kerala"},
            {"name": "Sneha Roy", "email": "sneha.roy@example.com", "phone": "+91-9876543216", "city": "Kolkata", "state": "West Bengal"},
            {"name": "Aditya Verma", "email": "aditya.verma@example.com", "phone": "+91-9876543217", "city": "Pune", "state": "Maharashtra"},
            {"name": "Kavya Joshi", "email": "kavya.joshi@example.com", "phone": "+91-9876543218", "city": "Ahmedabad", "state": "Gujarat"},
            {"name": "Neha Kapoor", "email": "neha.kapoor@example.com", "phone": "+91-9876543219", "city": "Chandigarh", "state": "Punjab"},
        ]

        customers = []
        for cust in customers_data:
            c = Customer(**cust)
            session.add(c)
            customers.append(c)
        session.flush()

        print("Seeding orders, items, payments, and inventory logs...")
        statuses = ["Delivered", "Delivered", "Delivered", "Shipped", "Pending"]
        payment_methods = ["UPI", "Credit Card", "Net Banking", "PayPal"]
        
        # Generate 50 realistic orders over the last 12 months
        now = datetime.utcnow()
        for i in range(1, 51):
            customer = random.choice(customers)
            days_ago = random.randint(1, 360)
            order_date = now - timedelta(days=days_ago)
            status = random.choice(statuses)
            
            order = Order(
                customer_id=customer.id,
                order_date=order_date,
                status=status,
                total_amount=0.0, # Will calculate below
                shipping_address=f"{random.randint(10, 999)} Main Street, {customer.city}, {customer.state}"
            )
            session.add(order)
            session.flush()

            # Add 1 to 4 items per order
            num_items = random.randint(1, 4)
            chosen_products = random.sample(products, num_items)
            order_total = 0.0

            for prod in chosen_products:
                qty = random.randint(1, 3)
                item_total = qty * prod.price
                order_total += item_total

                item = OrderItem(
                    order_id=order.id,
                    product_id=prod.id,
                    quantity=qty,
                    unit_price=prod.price,
                    total_price=item_total
                )
                session.add(item)

                # Inventory Log entry
                inv_log = InventoryLog(
                    product_id=prod.id,
                    change_type="Sale",
                    quantity_change=-qty,
                    log_date=order_date
                )
                session.add(inv_log)

            order.total_amount = round(order_total, 2)

            # Payment entry
            payment = Payment(
                order_id=order.id,
                payment_method=random.choice(payment_methods),
                payment_status="Completed" if status != "Cancelled" else "Refunded",
                payment_date=order_date + timedelta(minutes=random.randint(5, 60)),
                amount=order.total_amount
            )
            session.add(payment)

        session.commit()
        print("Database seeded successfully!")

    except Exception as e:
        session.rollback()
        print(f"Error seeding database: {e}")
        raise e
    finally:
        session.close()

if __name__ == "__main__":
    seed_database()
