from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)

def get_db():
    conn = sqlite3.connect('store.db')
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def home():
    conn = get_db()
    products = conn.execute('SELECT * FROM products').fetchall()
    conn.close()
    return render_template('index.html', products=products)

@app.route('/add', methods=['GET', 'POST'])
def add_product():
    if request.method == 'POST':
        name = request.form['name']
        size = request.form['size']
        color = request.form['color']
        price = request.form['price']
        stock = request.form['stock']

        conn = get_db()
        conn.execute(
            'INSERT INTO products (name, size, color, price, stock_quantity) VALUES (?, ?, ?, ?, ?)',
            (name, size, color, price, stock)
        )
        conn.commit()
        conn.close()
        return redirect('/')
    return render_template('add_product.html')

@app.route('/order', methods=['GET', 'POST'])
def place_order():
    conn = get_db()

    if request.method == 'POST':
        customer_name = request.form['customer_name']
        product_id = request.form['product_id']
        quantity = int(request.form['quantity'])

        # Step 1: create the order
        conn.execute(
            'INSERT INTO orders (customer_name, order_date, status) VALUES (?, date("now"), "pending")',
            (customer_name,)
        )
        order_id = conn.execute('SELECT last_insert_rowid()').fetchone()[0]

        # Step 2: link the product to this order
        conn.execute(
            'INSERT INTO order_items (order_id, product_id, quantity) VALUES (?, ?, ?)',
            (order_id, product_id, quantity)
        )

        # Step 3: reduce stock
        conn.execute(
            'UPDATE products SET stock_quantity = stock_quantity - ? WHERE id = ?',
            (quantity, product_id)
        )

        conn.commit()
        conn.close()
        return redirect('/')

    products = conn.execute('SELECT * FROM products').fetchall()
    conn.close()
    return render_template('order.html', products=products)    

if __name__ == '__main__':
    app.run(debug=True, port=5001)