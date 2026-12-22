INSERT INTO products (id, name, price, stock)
VALUES
    (1, 'Wireless Headphones', 49.99, 25),
    (2, 'Smartwatch', 79.99, 15),
    (3, 'Laptop Backpack', 39.99, 30),
    (4, 'Bluetooth Speaker', 29.99, 20)
ON CONFLICT (id) DO NOTHING;
