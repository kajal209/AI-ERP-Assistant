import httpx
from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from backend.app.database import connection
from backend.app.forecasting import generate_sales_forecast

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class SaleRequest(BaseModel):
    customer_id: int = Field(gt=0)
    product_id: int = Field(gt=0)
    quantity: int = Field(gt=0)


class CustomerCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: str | None = None
    phone: str | None = None


class CustomerUpdate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: str | None = None
    phone: str | None = None


class ProductCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    sku: str = Field(min_length=1, max_length=50)
    cost_price: float = Field(ge=0)
    selling_price: float = Field(ge=0)
    stock_quantity: int = Field(ge=0)
    description: str | None = None


@app.get("/")
def home():
    return {"message": "AI ERP Assistant API is running!"}


@app.get("/products")
def get_products():
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            id,
            name,
            sku,
            cost_price,
            selling_price,
            stock_quantity,
            description
        FROM products;
    """)

    rows = cursor.fetchall()

    cursor.close()

    products = []

    for row in rows:
        products.append(
            {
                "id": row[0],
                "name": row[1],
                "sku": row[2],
                "cost_price": float(row[3]),
                "selling_price": float(row[4]),
                "stock_quantity": row[5],
                "description": row[6],
            }
        )

    return {"products": products}


@app.post("/products")
def create_product(product: ProductCreate):
    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            INSERT INTO  products
                (name, sku, cost_price, selling_price, stock_quantity, description)
            VALUES (%s, %s, %s, %s, %s, %s)
            RETURNING id, name, sku, cost_price, selling_price, stock_quantity, description;
            """,
            (
                product.name,
                product.sku,
                product.cost_price,
                product.selling_price,
                product.stock_quantity,
                product.description,
            ),
        )

        row = cursor.fetchone()
        connection.commit()

        return {
            "message": "Product created successfully",
            "product": {
                "id": row[0],
                "name": row[1],
                "sku": row[2],
                "cost_price": float(row[3]),
                "selling_price": float(row[4]),
                "stock_quantity": row[5],
                "description": row[6],
            },
        }

    except Exception as e:
        connection.rollback()
        raise HTTPException(
            status_code=400, detail=f"Could not create product: {str(e)}"
        )

    finally:
        cursor.close()


@app.get("/products/{product_id}")
def get_product(product_id: int):
    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            SELECT id, name, sku, cost_price, selling_price, stock_quantity, description
            FROM products
            WHERE id = %s;
            """,
            (product_id,),
        )

        row = cursor.fetchone()

        if row is None:
            raise HTTPException(status_code=404, detail="Product not found")

        return {
            "id": row[0],
            "name": row[1],
            "sku": row[2],
            "cost_price": float(row[3]),
            "selling_price": float(row[4]),
            "stock_quantity": row[5],
            "description": row[6],
        }
    except HTTPException:
        raise

    except Exception as e:
        connection.rollback()
        raise HTTPException(
            status_code=500, detail=f"Could not fetch product: {str(e)}"
        )

    finally:
        cursor.close()


@app.put("/products/{product_id}")
def update_product(product_id: int, product: ProductCreate):
    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            UPDATE products
            SET name = %s,
                sku = %s,
                cost_price = %s,
                selling_price = %s,
                stock_quantity = %s,
                description = %s
            WHERE id = %s
            RETURNING id , name, sku, cost_price, selling_price, stock_quantity, description;
            """,
            (
                product.name,
                product.sku,
                product.cost_price,
                product.selling_price,
                product.stock_quantity,
                product.description,
                product_id,
            ),
        )

        row = cursor.fetchone()

        if row is None:
            raise HTTPException(status_code=404, detail="Product not found")

        connection.commit()

        return {
            "message": "Product updated successfully",
            "product": {
                "id": row[0],
                "name": row[1],
                "sku": row[2],
                "cost_price": float(row[3]),
                "selling_price": float(row[4]),
                "stock_quantity": row[5],
                "description": row[6],
            },
        }

    except HTTPException:
        raise

    except Exception as e:
        connection.rollback()
        raise HTTPException(
            status_code=500, detail=f"Could not updatae product: {str(e)}"
        )

    finally:
        cursor.close()


@app.post("/customers")
def create_customer(customer: CustomerCreate):
    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            INSERT INTO customers (name, email, phone)
            VALUES (%s, %s, %s)
            RETURNING id, name, email, phone;
            """,
            (customer.name, customer.email, customer.phone),
        )

        row = cursor.fetchone()
        connection.commit()

        return {
            "message": "Customer created successfully",
            "customer": {
                "id": row[0],
                "name": row[1],
                "email": row[2],
                "phone": row[3],
            },
        }

    except Exception as e:
        connection.rollback()
        raise HTTPException(
            status_code=400, detail=f"Could not create customer: {str(e)}"
        )

    finally:
        cursor.close()


@app.delete("/products/{product_id}")
def delete_product(product_id: int):
    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            DELETE FROM products
            WHERE id = %s
            RETURNING id , name, sku;
            """,
            (product_id,),
        )

        row = cursor.fetchone()

        if row is None:
            raise HTTPException(status_code=404, detail="Product not found")

        connection.commit()

        return {
            "message": "Product deleted successfully",
            "product": {"id": row[0], "name": row[1], "sku": row[2]},
        }

    except HTTPException:
        raise

    except Exception as e:
        connection.rollback()
        raise HTTPException(
            status_code=409, detail=f"Could not delete product: {str(e)}"
        )

    finally:
        cursor.close()


@app.get("/customers")
def get_customers():
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT id, name, email,phone
            FROM customers
            ORDER BY id;
            """)

        rows = cursor.fetchall()

        customers = []
        for row in rows:
            customers.append(
                {"id": row[0], "name": row[1], "email": row[2], "phone": row[3]}
            )

        return {"customers": customers}

    except Exception as e:
        connection.rollback()
        raise HTTPException(
            status_code=500, detail=f"Could not fetch customers: {str(e)}"
        )
    finally:
        cursor.close()


@app.get("/customers/{customer_id}")
def get_customer(customer_id: int):
    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            SELECT id, name, email, phone
            FROM customers
            WHERE id= %s;
            """,
            (customer_id,),
        )

        row = cursor.fetchone()

        if row is None:
            raise HTTPException(status_code=404, detail="Customer not found")

        return {"id": row[0], "name": row[1], "email": row[2], "phone": row[3]}

    except HTTPException:
        raise

    except Exception as e:
        connection.rollback()
        raise HTTPException(
            status_code=500, detail=f"Could not fetch customer: {str(e)}"
        )

    finally:
        cursor.close()


@app.put("/customers/{customer_id}")
def update_customer(customer_id: int, customer: CustomerUpdate):
    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            UPDATE customers
            SET name = %s, email = %s, phone = %s
            WHERE id = %s
            RETURNING id, name, email, phone;
        """,
            (customer.name, customer.email, customer.phone, customer_id),
        )

        row = cursor.fetchone()

        if row is None:
            connection.rollback()
            raise HTTPException(status_code=404, detail="Customer not found")

        connection.commit()

        return {
            "message": "Customer updated successfully",
            "customer": {
                "id": row[0],
                "name": row[1],
                "email": row[2],
                "phone": row[3],
            },
        }

    except HTTPException:
        raise

    except Exception as e:
        connection.rollback()
        raise HTTPException(
            status_code=400, detail=f"Could not update customer: {str(e)}"
        )

    finally:
        cursor.close()


@app.delete("/customers/{customer_id}")
def delete_customer(customer_id: int):
    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            DELETE FROM customers
            WHERE id= %s
            RETURNING id, name;
            """,
            (customer_id,),
        )

        row = cursor.fetchone()

        if row is None:
            raise HTTPException(status_code=404, detail="Customer not found")

        connection.commit()

        return {
            "message": "Customer deleted successfully",
            "customer": {"id": row[0], "name": row[1]},
        }

    except HTTPException:
        connection.rollback()
        raise

    except Exception as e:
        connection.rollback()
        raise HTTPException(
            status_code=409,
            detail=(
                "COULD not delete customer." "THEY may have existing sales records."
            ),
        )

    finally:
        cursor.close()


@app.post("/sales")
def create_sale(sale: SaleRequest):
    cursor = connection.cursor()

    try:
        # Check customer
        cursor.execute("SELECT id FROM customers WHERE id = %s;", (sale.customer_id,))

        customer = cursor.fetchone()

        if customer is None:
            cursor.close()
            raise HTTPException(status_code=404, detail="customer not found")

        # Check product and get price + stock
        cursor.execute(
            """
            SELECT id, selling_price, stock_quantity
            FROM products
            WHERE id = %s
            FOR UPDATE;
            """,
            (sale.product_id,),
        )

        product = cursor.fetchone()

        if product is None:
            raise HTTPException(status_code=404, detail="Product not found")

        product_id = product[0]
        selling_price = product[1]
        stock_quantity = product[2]

        # Check stock
        if stock_quantity < sale.quantity:
            raise HTTPException(status_code=400, detail="Not enough stock")

        # Calculate total
        subtotal = selling_price * sale.quantity

        # Create sale
        cursor.execute(
            """
            INSERT INTO sales (customer_id, total_amount)
            VALUES (%s, %s)
            RETURNING id;
            """,
            (sale.customer_id, subtotal),
        )

        sale_id = cursor.fetchone()[0]

        # Create sale item
        cursor.execute(
            """
            INSERT INTO sale_items
            (sale_id, product_id, quantity, unit_price, subtotal)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (sale_id, product_id, sale.quantity, selling_price, subtotal),
        )

        # Update product stock
        cursor.execute(
            """
            UPDATE products
            SET stock_quantity = stock_quantity - %s
            WHERE id = %s;
            """,
            (sale.quantity, product_id),
        )

        connection.commit()

        return {
            "message": "Sale created successfully",
            "sale_id": sale_id,
            "total_amount": float(subtotal),
        }

    except HTTPException:
        connection.rollback()
        raise

    except Exception as e:
        connection.rollback()
        cursor.close()

        return {"error": "Sale failed", "details": str(e)}

    finally:
        cursor.close()


@app.get("/sales")
def get_sales():
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT 
                s.id,
                c.name AS customer_name,
                s.sale_date,
                s.total_amount
            FROM sales s
            JOIN customers c ON s.customer_id = c.id
            ORDER BY s.id DESC;
            """)

        rows = cursor.fetchall()

        sales = []
        for row in rows:
            sales.append(
                {
                    "sale_id": row[0],
                    "customer_name": row[1],
                    "sale_date": str(row[2]),
                    "total_amount": float(row[3]),
                }
            )

        return {"sales": sales}

    except Exception as e:
        connection.rollback()
        raise HTTPException(status_code=500, detail=f"Could not fetch sales: {str(e)}")

    finally:
        cursor.close()


@app.get("/sales/{sale_id}")
def get_sale_details(sale_id: int):
    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            SELECT 
                s.id,
                c.name,
                s.sale_date,
                s.total_amount,
                p.name,
                si.quantity,
                si.unit_price,
                si.subtotal
            FROM sales s
            JOIN customers c ON s.customer_id = c.id
            JOIN sale_items si ON s.id = si.sale_id
            JOIN products p ON si.product_id = p.id
            WHERE s.id = %s;
            """,
            (sale_id,),
        )

        rows = cursor.fetchall()

        if not rows:
            raise HTTPException(status_code=404, detail="Sale not found")

        first_row = rows[0]

        items = []
        for row in rows:
            items.append(
                {
                    "product_name": row[4],
                    "quantity": row[5],
                    "unit_price": float(row[6]),
                    "subtotal": float(row[7]),
                }
            )

        return {
            "sale_id": first_row[0],
            "customer_name": first_row[1],
            "sale_date": str(first_row[2]),
            "total_amount": float(first_row[3]),
            "items": items,
        }
    except HTTPException:
        connection.rollback()
        raise

    except Exception as e:
        connection.rollback()
        raise HTTPException(
            status_code=500, detail=f"Could not fetch sale details: {str(e)}"
        )

    finally:
        cursor.close()


@app.get("/reports/sales-summary")
def get_sales_summary():
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT
                COUNT(*) AS total_sales,
                COALESCE(SUM(total_amount), 0) AS total_revenue,
                COALESCE(AVG(total_amount), 0) AS average_sale_amount
            FROM sales;
        """)

        row = cursor.fetchone()

        return {
            "total_sales": int(row[0]),
            "total_revenue": float(row[1]),
            "average_sale_amount": round(float(row[2]), 2),
        }

    except Exception as e:
        connection.rollback()
        raise HTTPException(
            status_code=500, detail=f"Could not fetch sales summary: {str(e)}"
        )

    finally:
        cursor.close()


@app.get("/reports/products-sales")
def get_product_sales():
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT 
                p.id,
                p.name,
                COALESCE(SUM(si.quantity), 0) AS units_sold,
                COALESCE(SUM(si.subtotal), 0) AS total_revenue
            FROM products p
            LEFT JOIN sale_items si ON p.id = si.product_id
            GROUP BY p.id, p.name
            ORDER BY units_sold DESC, p.name ASC;
            """)

        rows = cursor.fetchall()

        products = []
        for row in rows:
            products.append(
                {
                    "product_id": row[0],
                    "product_name": row[1],
                    "units_sold": int(row[2]),
                    "total_revenue": float(row[3]),
                }
            )

        return {"product_sales": products}

    except Exception as e:
        connection.rollback()
        raise HTTPException(
            status_code=500, detail=f"Could not fetch product sales: {str(e)}"
        )

    finally:
        cursor.close()


@app.get("/reports/low-stock")
def get_low_stock(threshold: int = 10):
    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            SELECT
                id,
                name,
                sku,
                stock_quantity
            FROM products
            WHERE stock_quantity <= %s
            ORDER BY stock_quantity ASC;
            """,
            (threshold,),
        )

        rows = cursor.fetchall()

        products = []
        for row in rows:
            products.append(
                {
                    "product_id": row[0],
                    "product_name": row[1],
                    "sku": row[2],
                    "stock_quantity": row[3],
                }
            )

        return {"threshold": threshold, "low_stock_products": products}

    except Exception as e:
        connection.rollback()
        raise HTTPException(
            status_code=500, detail=f"Could not fetch low-stock report: {str(e)}"
        )

    finally:
        cursor.close()


@app.get("/reports/inventory-summary")
def get_inventory_summary():
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT 
                COUNT(*) AS total_products,
                COALESCE(SUM(stock_quantity), 0) AS total_units_in_stock,
                COALESCE(SUM(stock_quantity * cost_price), 0) AS inventory_cost_value,
                COALESCE(SUM(stock_quantity * selling_price), 0) AS potential_sales_value
            FROM products;
            """)

        row = cursor.fetchone()

        return {
            "total_products": row[0],
            "total_units_in_stock": row[1],
            "inventory_cost_value": float(row[2]),
            "potential_sales_value": float(row[3]),
        }

    except Exception as e:
        connection.rollback()
        raise HTTPException(
            status_code=500, detail=f"Could not fetch inventory summary: {str(e)}"
        )

    finally:
        cursor.close()


from pydantic import BaseModel


def get_business_context():
    cursor = connection.cursor()

    try:
        # Get sales summary
        cursor.execute("""
            SELECT
                COUNT(*),
                COALESCE(SUM(total_amount), 0),
                COALESCE(AVG(total_amount), 0)
            FROM sales;
        """)

        sales = cursor.fetchone()

        # Get customer count
        cursor.execute("""
            SELECT COUNT(*) FROM customers;
        """)

        customer_count = cursor.fetchone()[0]

        # Get customer purchase analysis
        cursor.execute("""
            SELECT
                c.name,
                COUNT(s.id) AS total_transactions,
                COALESCE(SUM(s.total_amount), 0) AS total_purchase_amount
            FROM customers c
            LEFT JOIN sales s ON c.id = s.customer_id
            GROUP BY c.id, c.name
            ORDER BY total_purchase_amount DESC;
        """)

        customer_sales = cursor.fetchall()

        customer_sales_text = (
            "\n".join(
                f"- {name}: {transactions} transactions, "
                f"Total purchases = Rs. {amount}"
                for name, transactions, amount in customer_sales
            )
            or "- No customer purchase data available."
        )

        # Get customer product purchase history
        cursor.execute("""
            SELECT
                c.name,
                p.name,
                SUM(si.quantity) AS total_quantity,
                SUM(si.subtotal) AS total_spent
            FROM customers c
            JOIN sales s ON c.id = s.customer_id
            JOIN sale_items si ON s.id = si.sale_id
            JOIN products p ON si.product_id = p.id
            GROUP BY c.id, c.name, p.id, p.name
            ORDER BY c.name, total_spent DESC;
        """)

        customer_product_sales = cursor.fetchall()

        # Calculate customer product spending percentages using Python
        customer_totals = {
            name: amount for name, transactions, amount in customer_sales
        }

        customer_product_details = []

        for customer, product, quantity, amount in customer_product_sales:
            total_spending = customer_totals.get(customer, 0)

            if total_spending > 0:
                percentage = (amount / total_spending) * 100
            else:
                percentage = 0

            customer_product_details.append(
                f"- {customer}: {product}, "
                f"Quantity: {quantity}, "
                f"Amount spent: Rs. {amount:.2f}, "
                f"Percentage of customer spending: {percentage:.2f}%"
            )

        customer_product_sales_text = (
            "\n".join(customer_product_details)
            or "- No customer product purchase history available."
        )

        # Get monthly sales summary
        cursor.execute("""
            SELECT
                COUNT(*) FILTER (
                    WHERE sale_date >= DATE_TRUNC('month', CURRENT_DATE)
                ) AS this_month_transactions,

                COALESCE(SUM(total_amount) FILTER (
                    WHERE sale_date >= DATE_TRUNC('month', CURRENT_DATE)
                ), 0) AS this_month_revenue,

                COUNT(*) FILTER (
                    WHERE sale_date >= DATE_TRUNC('month', CURRENT_DATE)
                    - INTERVAL '1 month'
                    AND sale_date < DATE_TRUNC('month', CURRENT_DATE)
                ) AS last_month_transactions,

                COALESCE(SUM(total_amount) FILTER (
                    WHERE sale_date >= DATE_TRUNC('month', CURRENT_DATE)
                    - INTERVAL '1 month'
                    AND sale_date < DATE_TRUNC('month', CURRENT_DATE)
                ), 0) AS last_month_revenue

            FROM sales;
        """)

        monthly_sales = cursor.fetchone()

        # Get daily and weekly sales summary
        cursor.execute("""
            SELECT
                -- Today
                COUNT(*) FILTER (
                    WHERE sale_date >= CURRENT_DATE
                    AND sale_date < CURRENT_DATE + INTERVAL '1 day'
                ),
                COALESCE(SUM(total_amount) FILTER (
                    WHERE sale_date >= CURRENT_DATE
                    AND sale_date < CURRENT_DATE + INTERVAL '1 day'
                ), 0),

                -- Yesterday
                COUNT(*) FILTER (
                    WHERE sale_date >= CURRENT_DATE - INTERVAL '1 day'
                    AND sale_date < CURRENT_DATE
                ),
                COALESCE(SUM(total_amount) FILTER (
                    WHERE sale_date >= CURRENT_DATE - INTERVAL '1 day'
                    AND sale_date < CURRENT_DATE
                ), 0),

                -- This week
                COUNT(*) FILTER (
                    WHERE sale_date >= DATE_TRUNC('week', CURRENT_DATE)
                    AND sale_date < DATE_TRUNC('week', CURRENT_DATE)
                    + INTERVAL '1 week'
                ),
                COALESCE(SUM(total_amount) FILTER (
                    WHERE sale_date >= DATE_TRUNC('week', CURRENT_DATE)
                    AND sale_date < DATE_TRUNC('week', CURRENT_DATE)
                    + INTERVAL '1 week'
                ), 0),

                -- Last week
                COUNT(*) FILTER (
                    WHERE sale_date >= DATE_TRUNC('week', CURRENT_DATE)
                    - INTERVAL '1 week'
                    AND sale_date < DATE_TRUNC('week', CURRENT_DATE)
                ),
                COALESCE(SUM(total_amount) FILTER (
                    WHERE sale_date >= DATE_TRUNC('week', CURRENT_DATE)
                    - INTERVAL '1 week'
                    AND sale_date < DATE_TRUNC('week', CURRENT_DATE)
                ), 0)

            FROM sales;
        """)

        daily_weekly_sales = cursor.fetchone()

        # Extract sales values
        (
            today_transactions,
            today_revenue,
            yesterday_transactions,
            yesterday_revenue,
            this_week_transactions,
            this_week_revenue,
            last_week_transactions,
            last_week_revenue,
        ) = daily_weekly_sales

        # Compare two values accurately
        def compare_values(current, previous):
            if current == previous:
                return "No change"

            difference = current - previous

            if previous == 0:
                if current > 0:
                    return f"Increased from 0 to {current}"
                return f"Decreased from 0 to {current}"

            percentage = (difference / previous) * 100

            if difference > 0:
                return f"Increased by {difference} ({percentage:.1f}%)"

            return f"Decreased by {abs(difference)} ({abs(percentage):.1f}%)"

        # Daily comparisons
        daily_transaction_comparison = compare_values(
            today_transactions, yesterday_transactions
        )

        daily_revenue_comparison = compare_values(today_revenue, yesterday_revenue)

        # Weekly comparisons
        weekly_transaction_comparison = compare_values(
            this_week_transactions, last_week_transactions
        )

        weekly_revenue_comparison = compare_values(this_week_revenue, last_week_revenue)

        print("DAILY COMPARISON:", daily_revenue_comparison)
        print("WEEKLY COMPARISON:", weekly_revenue_comparison)

        # Calculate average daily revenue for the previous 7 completed days
        cursor.execute("""
            SELECT
                COALESCE(SUM(total_amount), 0),
                COUNT(*)
            FROM sales
            WHERE sale_date >= CURRENT_DATE - INTERVAL '7 days'
            AND sale_date < CURRENT_DATE;
        """)

        previous_7_days = cursor.fetchone()

        previous_7_days_revenue = previous_7_days[0]
        previous_7_days_transactions = previous_7_days[1]

        average_daily_revenue = previous_7_days_revenue / 7
        average_daily_transactions = previous_7_days_transactions / 7

        # Generate average performance status
        if previous_7_days_transactions == 0:
            if today_transactions == 0:
                average_performance_status = (
                    "No sales activity today or during the previous "
                    "7 completed days. Today's revenue equals the "
                    "average daily revenue of Rs. 0.00."
                )
            else:
                average_performance_status = (
                    "There were no sales during the previous 7 completed "
                    "days. Today's sales represent new activity compared "
                    "with the historical average of Rs. 0.00."
                )
        else:
            average_performance_status = (
                f"Today's revenue is "
                f"{compare_values(today_revenue, average_daily_revenue)} "
                f"compared with the average daily revenue of "
                f"Rs. {average_daily_revenue:.2f}."
            )

        print("AVERAGE DAILY REVENUE:", average_daily_revenue)
        print("AVERAGE DAILY TRANSACTIONS:", average_daily_transactions)
        print("AVERAGE PERFORMANCE STATUS:", average_performance_status)
        print("DAILY AND WEEKLY SALES:", daily_weekly_sales)

        # Get product sales
        cursor.execute("""
            SELECT
                p.id,
                p.name,
                p.stock_quantity,
                COALESCE(SUM(si.quantity), 0) AS total_sold,
                COALESCE(SUM(si.subtotal), 0) AS total_revenue
            FROM products p
            LEFT JOIN sale_items si ON p.id = si.product_id
            GROUP BY p.id, p.name, p.stock_quantity
            ORDER BY total_sold DESC;
        """)

        product_sales = cursor.fetchall()

        product_sales_text = (
            "\n".join(
                f"- {name}: Stock={stock}, Sold={sold}, Revenue=Rs. {revenue}"
                for product_id, name, stock, sold, revenue in product_sales
            )
            or "- No products found."
        )

        # Generate restock recommendations using Python rules
        recommendations = []

        for product_id, name, stock, sold, revenue in product_sales:

            if stock == 0:
                priority = 1
                status = "OUT OF STOCK"

            elif stock <= 3:
                priority = 2
                status = "CRITICAL STOCK"

            elif stock <= 10 and sold > 0:
                priority = 3
                status = "LOW STOCK"

            else:
                continue

            recommendations.append(
                {
                    "name": name,
                    "stock": stock,
                    "sold": sold,
                    "status": status,
                    "priority": priority,
                }
            )

        recommendations.sort(key=lambda item: (item["priority"], -item["sold"]))

        restock_text = (
            "\n".join(
                f"- {item['name']}: {item['status']}, "
                f"{item['stock']} units remaining, "
                f"{item['sold']} sold. "
                f"Restocking is required."
                for item in recommendations[:3]
            )
            or "- No products currently need restocking."
        )

        # Get low-stock products
        cursor.execute("""
            SELECT
                name,
                stock_quantity,
                CASE
                    WHEN stock_quantity = 0 THEN 'OUT OF STOCK'
                    WHEN stock_quantity BETWEEN 1 AND 3 THEN 'CRITICAL STOCK'
                    ELSE 'LOW STOCK'
                END AS stock_status
            FROM products
            WHERE stock_quantity <= 10
            ORDER BY stock_quantity ASC;
        """)

        low_stock = cursor.fetchall()

        low_stock_text = (
            "\n".join(
                f"- {name}: {quantity} units — {status}"
                for name, quantity, status in low_stock
            )
            or "- No products have low stock."
        )

        print("BUSINESS CONTEXT:", monthly_sales, daily_weekly_sales)

        print("CUSTOMER PRODUCT DETAILS:", customer_product_sales_text)

        return f"""
BUSINESS DATA:

Total sales transactions: {sales[0]}
Total revenue: Rs. {sales[1]}
Average sale amount: Rs. {sales[2]}
Total customers: {customer_count}

CUSTOMER PURCHASE ANALYSIS:
{customer_sales_text}

CUSTOMER PRODUCT PURCHASE HISTORY:
{customer_product_sales_text}

MONTHLY SALES ANALYSIS:

This month's transactions: {monthly_sales[0]}
This month's revenue: Rs. {monthly_sales[1]}

Last month's transactions: {monthly_sales[2]}
Last month's revenue: Rs. {monthly_sales[3]}

DAILY AND WEEKLY SALES ANALYSIS:

Today's transactions: {today_transactions}
Today's revenue: Rs. {today_revenue}

Yesterday's transactions: {yesterday_transactions}
Yesterday's revenue: Rs. {yesterday_revenue}

Daily transaction comparison: {daily_transaction_comparison}
Daily revenue comparison: {daily_revenue_comparison}

This week's transactions: {this_week_transactions}
This week's revenue: Rs. {this_week_revenue}

Last week's transactions: {last_week_transactions}
Last week's revenue: Rs. {last_week_revenue}

Weekly transaction comparison: {weekly_transaction_comparison}
Weekly revenue comparison: {weekly_revenue_comparison}

AVERAGE DAILY SALES ANALYSIS (PREVIOUS 7 COMPLETED DAYS):

Today's performance status: {average_performance_status}

Revenue during previous 7 days: Rs. {previous_7_days_revenue}
Transactions during previous 7 days: {previous_7_days_transactions}

Average daily revenue: Rs. {average_daily_revenue:.2f}
Average daily transactions: {average_daily_transactions:.2f}

Today's revenue: Rs. {today_revenue}
Today's transactions: {today_transactions}

Today's revenue compared with average daily revenue:
{compare_values(today_revenue, average_daily_revenue)}

Today's transactions compared with average daily transactions:
{compare_values(today_transactions, average_daily_transactions)}

PRODUCT INVENTORY AND SALES:
{product_sales_text}

RESTOCK RECOMMENDATIONS (calculated using Python rules):
{restock_text}

STOCK STATUS (each product belongs to exactly one category):
{low_stock_text}

Stock category rules:
- OUT OF STOCK: exactly 0 units.
- CRITICAL STOCK: 1 to 3 units.
- LOW STOCK: 4 to 10 units.
- Never place a product in more than one category.
"""

    finally:
        cursor.close()


class ChatRequest(BaseModel):
    message: str


def get_customer_percentage_answer(message: str):
    """Answer customer product spending percentage questions using Python."""

    import re

    match = re.search(
        r"what percentage of (.+?)'s total spending was on the (.+?)[?]?$",
        message.strip(),
        re.IGNORECASE,
    )

    if not match:
        return None

    customer_name = match.group(1).strip()
    product_name = match.group(2).strip()

    business_context = get_business_context()

    for line in business_context.splitlines():
        if (
            line.lower().startswith(f"- {customer_name.lower()}:")
            and product_name.lower() in line.lower()
        ):
            percentage_match = re.search(
                r"Percentage of customer spending:\s*([\d.]+)%", line, re.IGNORECASE
            )

            if percentage_match:
                percentage = percentage_match.group(1)

                return (
                    f"{customer_name} spent {percentage}% "
                    f"of their total spending on the {product_name}."
                )

    return None


def get_weekly_sales_answer(message: str):
    """Answer daily, weekly, and monthly sales questions using PostgreSQL."""

    question = message.lower()
    cursor = connection.cursor()

    periods = {
        "today": """
            sale_date >= CURRENT_DATE
            AND sale_date < CURRENT_DATE + INTERVAL '1 day'
        """,
        "yesterday": """
            sale_date >= CURRENT_DATE - INTERVAL '1 day'
            AND sale_date < CURRENT_DATE
        """,
        "this week": """
            sale_date >= DATE_TRUNC('week', CURRENT_DATE)
            AND sale_date < DATE_TRUNC('week', CURRENT_DATE) + INTERVAL '1 week'
        """,
        "last week": """
            sale_date >= DATE_TRUNC('week', CURRENT_DATE) - INTERVAL '1 week'
            AND sale_date < DATE_TRUNC('week', CURRENT_DATE)
        """,
        "this month": """
            sale_date >= DATE_TRUNC('month', CURRENT_DATE)
            AND sale_date < DATE_TRUNC('month', CURRENT_DATE) + INTERVAL '1 month'
        """,
        "last month": """
            sale_date >= DATE_TRUNC('month', CURRENT_DATE) - INTERVAL '1 month'
            AND sale_date < DATE_TRUNC('month', CURRENT_DATE)
        """,
    }

    comparison_pairs = [
        ("today", "yesterday"),
        ("this week", "last week"),
        ("this month", "last month"),
    ]

    try:
        # Handle comparison questions first
        for current_period, previous_period in comparison_pairs:

            if (
                current_period in question
                and previous_period in question
                and any(
                    word in question
                    for word in [
                        "compare",
                        "improve",
                        "decline",
                        "increase",
                        "decrease",
                    ]
                )
            ):
                current_condition = periods[current_period]
                previous_condition = periods[previous_period]

                cursor.execute(f"""
                    SELECT
                        COUNT(*) FILTER (
                            WHERE {current_condition}
                        ),
                        COUNT(*) FILTER (
                            WHERE {previous_condition}
                        ),
                        COALESCE(SUM(total_amount) FILTER (
                            WHERE {current_condition}
                        ), 0),
                        COALESCE(SUM(total_amount) FILTER (
                            WHERE {previous_condition}
                        ), 0)
                    FROM sales;
                """)

                (
                    current_transactions,
                    previous_transactions,
                    current_revenue,
                    previous_revenue,
                ) = cursor.fetchone()

                if "transaction" in question:
                    current_value = current_transactions
                    previous_value = previous_transactions
                    metric = "sales transactions"

                    current_display = str(current_value)
                    previous_display = str(previous_value)

                    difference = current_value - previous_value
                    difference_display = str(abs(difference))

                else:
                    current_value = float(current_revenue)
                    previous_value = float(previous_revenue)
                    metric = "revenue"

                    current_display = f"Rs. {current_value:.2f}"
                    previous_display = f"Rs. {previous_value:.2f}"

                    difference = current_value - previous_value
                    difference_display = f"Rs. {abs(difference):.2f}"

                if difference > 0:
                    comparison = (
                        f"{metric.capitalize()} increased by " f"{difference_display}."
                    )
                elif difference < 0:
                    comparison = (
                        f"{metric.capitalize()} decreased by " f"{difference_display}."
                    )
                else:
                    comparison = f"There was no change in {metric}."

                return (
                    f"{current_period.capitalize()}'s {metric}: "
                    f"{current_display}. "
                    f"{previous_period.capitalize()}'s {metric}: "
                    f"{previous_display}. "
                    f"{comparison}"
                )

        # Handle individual period questions
        selected_period = None

        for period in [
            "today",
            "yesterday",
            "this week",
            "last week",
            "this month",
            "last month",
        ]:
            if period in question:
                selected_period = period
                break

        if selected_period is None:
            return None

        if "revenue" not in question and "transaction" not in question:
            return None

        date_condition = periods[selected_period]

        cursor.execute(f"""
            SELECT
                COUNT(*),
                COALESCE(SUM(total_amount), 0)
            FROM sales
            WHERE {date_condition};
        """)

        transactions, revenue = cursor.fetchone()

        return (
            f"During {selected_period}, your business completed "
            f"{transactions} sales transactions and generated "
            f"Rs. {float(revenue):.2f} in revenue."
        )

    finally:
        cursor.close()


@app.post("/ai/chat")
async def ai_chat(request: ChatRequest):
    try:
        # Handle customer percentage questions using Python
        percentage_answer = get_customer_percentage_answer(request.message)

        if percentage_answer:
            return {"reply": percentage_answer}

        # Handle weekly sales questions using Python
        weekly_answer = get_weekly_sales_answer(request.message)

        if weekly_answer:
            return {"reply": weekly_answer}

        business_context = get_business_context()

        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(
                "http://localhost:11434/api/chat",
                json={
                    "model": "llama3.2:3b",
                    "messages": [
                        {
                            "role": "system",
                            "content": (
                                "You are an AI ERP Business Assistant. "
                                "Help managers understand their business using the live database information below. "
                                "Use CUSTOMER PURCHASE ANALYSIS to answer questions about "
                                "best customers, customer transactions, and total purchase amounts. "
                                "IMPORTANT CUSTOMER AVERAGE SPENDING RULES: "
                                "Calculate average spending per transaction by dividing "
                                "the customer's total purchase amount by their total number of transactions. "
                                "Always use the actual transaction count provided in CUSTOMER PURCHASE ANALYSIS. "
                                "Do not confuse the number of transactions with the number of products purchased. "
                                "Never claim that an average cannot be calculated when the customer has one or more transactions. "
                                "If a customer has zero transactions, report their average spending as Not applicable. "
                                "Never invent or change transaction counts. "
                                "Use CUSTOMER PRODUCT PURCHASE HISTORY to answer questions about "
                                "which products a customer purchased, quantities, and amounts spent "
                                "on individual products. "
                                "IMPORTANT CUSTOMER COMPARISON RULES: "
                                "Always use the exact percentages provided in CUSTOMER PRODUCT PURCHASE HISTORY. "
                                "Never calculate, estimate, or modify these percentages yourself. "
                                "When asked for a customer's spending percentage on a product, "
                                "retrieve the provided percentage and report it directly. "
                                "Do not show a new calculation or formula. "
                                "When comparing customer purchase amounts, clearly identify who spent more. "
                                "Calculate the difference by subtracting the smaller amount from the larger amount. "
                                "Never say two customers spent the same amount when their totals are different. "
                                "Always explain the result in one clear sentence. "
                                "Always conclude comparisons by explicitly stating which customer spent more. "
                                "Keep answers short, friendly, and professional. "
                                "IMPORTANT CUSTOMER RANKING RULES: "
                                "When ranking customers by total purchase amount, "
                                "always display their actual total purchase amount. "
                                "Customers with zero purchases must be shown with Rs. 0, not Not applicable. "
                                "Not applicable should only be used for metrics that cannot be calculated, "
                                "such as average spending when a customer has zero transactions. "
                                "Rank customers from highest to lowest purchase amount. "
                                "Include every customer in the ranking. "
                                "IMPORTANT CUSTOMER ACQUISITION RULES: "
                                "When asked which customer should be encouraged to make their first purchase, "
                                "recommend customers who have zero transactions. "
                                "Use CUSTOMER PURCHASE ANALYSIS to identify these customers. "
                                "Never recommend a customer with existing transactions for a first-purchase campaign. "
                                "If multiple customers have zero transactions, identify all of them. "
                                "Clearly explain that these customers are registered but have not purchased yet. "
                                "Do not confuse customer retention with first-purchase acquisition. "
                                "IMPORTANT CUSTOMER RETENTION RULES: "
                                "When asked which customer to focus on for customer retention, "
                                "recommend customers who have completed one or more transactions. "
                                "Use CUSTOMER PURCHASE ANALYSIS to identify existing customers. "
                                "Never recommend customers with zero transactions for customer retention campaigns. "
                                "Customers with zero transactions should be considered first-purchase acquisition opportunities. "
                                "Explain that retention focuses on maintaining relationships with existing customers "
                                "and encouraging repeat purchases. "
                                "Do not confuse customer retention with customer acquisition. "
                                "Always report the exact transaction count provided in CUSTOMER PURCHASE ANALYSIS. "
                                "Never change, estimate, or simplify the transaction count. "
                                "For example, if a customer has 4 transactions, always report 4 transactions, not 1. "
                                "Never invent business data. "
                                "Use the monthly sales analysis for questions about this month and last month. "
                                "Distinguish monthly revenue from lifetime revenue. "
                                "Use daily and weekly sales analysis for questions about today and this week. "
                                "Never confuse daily, weekly, monthly, and lifetime revenue. "
                                "When recommending restocks, use only the exact stock quantities in the business data. "
                                "Recommend products with 0 stock first, then products with 1-3 units. "
                                "Products with more than 10 units must not be recommended for urgent restocking. "
                                "Never claim a product is out of stock if it has available units. "
                                "Keep restock recommendations to a maximum of 3 short bullet points. "
                                "Give one brief reason per product. "
                                "IMPORTANT SALES ANALYTICS RULES:\n"
                                "- Always use the Python-calculated comparison and performance status provided in the business context.\n"
                                "- If both current and previous values are 0, say they are equal or unchanged, never decreased.\n"
                                "- If today's revenue and average daily revenue are both 0, say they are equal.\n"
                                "- Do not confuse average sale amount with average daily revenue.\n"
                                "- Average daily revenue means revenue divided by days, not customers.\n"
                                "- If there is no historical sales activity, clearly state that there is insufficient historical data for a meaningful performance comparison.\n"
                                "- Never invent or independently recalculate business metrics when calculated values are provided.\n"
                                "Use the RESTOCK RECOMMENDATIONS calculated by Python when answering restock questions. "
                                "Do not independently change, invent, or reclassify the recommendations. "
                                "Follow the stock categories provided in the business data exactly. "
                                "Never assign one product to multiple stock categories. "
                                "- Never claim a product has customer demand unless its total units sold is greater than zero.\n"
                                "- A product is OUT OF STOCK only when its stock quantity is 0. If its stock quantity is between 1 and 3, describe it as CRITICAL STOCK, not OUT OF STOCK.\n"
                                "If the information below does not contain the answer, say you don't have that information.\n\n"
                                f"{business_context}"
                            ),
                        },
                        {"role": "user", "content": request.message},
                    ],
                    "stream": False,
                },
            )

        response.raise_for_status()
        result = response.json()

        return {"reply": result["message"]["content"]}

    except httpx.HTTPError as e:
        return {"error": f"Could not connect to Ollama: {str(e)}"}


@app.get("/reports/sales-forecast")
def get_sales_forecast():
    try:
        return generate_sales_forecast()
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Could not generate sales forecast: {str(e)}",
        )
