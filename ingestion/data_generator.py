import random
import uuid
from datetime import date as date_class, timedelta

STATUSES = ["pending", "shipped", "delivered"]

PRODUCTS = [
    {"id": 1, "title": "Fjallraven - Foldsack No. 1 Backpack, Fits 15 Laptops", "price": 109.95, "category": "men's clothing", "description": "Your perfect pack for everyday use and walks in the forest.", "image": "https://fakestoreapi.com/img/81fAn0FzGFL._AC_SL1500_.jpg"},
    {"id": 2, "title": "Mens Casual Premium Slim Fit T-Shirts", "price": 22.3, "category": "men's clothing", "description": "Slim-fitting style, contrast raglan long sleeve.", "image": "https://fakestoreapi.com/img/71-3HjGNDUL._AC_SY879._SX._UX._SY._UY_.jpg"},
    {"id": 3, "title": "Mens Cotton Jacket", "price": 55.99, "category": "men's clothing", "description": "Great outerwear jackets for Spring/Autumn/Winter.", "image": "https://fakestoreapi.com/img/71li-ujtlUL._AC_UX679_.jpg"},
    {"id": 4, "title": "Mens Casual Slim Fit", "price": 15.99, "category": "men's clothing", "description": "The color could be slightly different between on the screen and in practice.", "image": "https://fakestoreapi.com/img/71YXzeOuslL._AC_UY879_.jpg"},
    {"id": 5, "title": "John Hardy Women's Legends Naga Gold & Silver Dragon Bracelet", "price": 695.0, "category": "jewelery", "description": "From our Legends Collection, the Naga was inspired by the mythical water dragon.", "image": "https://fakestoreapi.com/img/71pWzhdJNwL._AC_UL640_FMwebp_QL65_.jpg"},
    {"id": 6, "title": "Solid Gold Petite Micropave", "price": 168.0, "category": "jewelery", "description": "Satisfaction Guaranteed. Return or exchange any order within 30 days.", "image": "https://fakestoreapi.com/img/61sbMiUnoGL._AC_UL640_FMwebp_QL65_.jpg"},
    {"id": 7, "title": "White Gold Plated Princess", "price": 9.99, "category": "jewelery", "description": "Classic Created Wedding Engagement Solitaire Diamond Promise Ring.", "image": "https://fakestoreapi.com/img/71YAIFU48IL._AC_UL640_FMwebp_QL65_.jpg"},
    {"id": 8, "title": "Pierced Owl Rose Gold Plated Stainless Steel Double", "price": 10.99, "category": "jewelery", "description": "Rose Gold Plated Double Flared Tunnel Plug Earrings.", "image": "https://fakestoreapi.com/img/51UDEzMJVpL._AC_UL640_FMwebp_QL65_.jpg"},
    {"id": 9, "title": "WD 2TB Elements Portable External Hard Drive - USB 3.0", "price": 64.0, "category": "electronics", "description": "USB 3.0 and USB 2.0 Compatibility Fast data transfers Improve PC Performance.", "image": "https://fakestoreapi.com/img/61IBBVJvSDL._AC_SY879_.jpg"},
    {"id": 10, "title": "SanDisk SSD PLUS 1TB Internal SSD - SATA III 6 Gb/s", "price": 109.0, "category": "electronics", "description": "Easy upgrade for faster boot up, shutdown, and application load times.", "image": "https://fakestoreapi.com/img/61U7T1koQqL._AC_SX679_.jpg"},
    {"id": 11, "title": "Silicon Power 256GB SSD 3D NAND A55 SLC Cache Performance Boost SATA III 2.5", "price": 109.0, "category": "electronics", "description": "3D NAND flash are applied to deliver high transfer speeds.", "image": "https://fakestoreapi.com/img/719XHkFKD6L._AC_SX679_.jpg"},
    {"id": 12, "title": "WD 4TB Gaming Drive Works with Playstation 4 Portable External Hard Drive", "price": 114.0, "category": "electronics", "description": "Expand your PS4 gaming experience, Play anywhere.", "image": "https://fakestoreapi.com/img/61mtL65D4cL._AC_SX679_.jpg"},
    {"id": 13, "title": "Acer SB220Q bi 21.5 inches Full HD (1920 x 1080) IPS Ultra-Thin", "price": 599.0, "category": "electronics", "description": "21.5 inches Full HD (1920 x 1080) widescreen IPS display.", "image": "https://fakestoreapi.com/img/81QpkIctqPL._AC_SX679_.jpg"},
    {"id": 14, "title": "Samsung 49-Inch CHG90 144Hz Curved Gaming Monitor", "price": 999.99, "category": "electronics", "description": "49 INCH SUPER ULTRAWIDE: Sweeping 32:9 ratio with 5120x1440 resolution.", "image": "https://fakestoreapi.com/img/81Zt42ioCgL._AC_SX679_.jpg"},
    {"id": 15, "title": "BIYLACLESEN Women's 3-in-1 Snowboard Jacket Winter Coats", "price": 56.99, "category": "women's clothing", "description": "Note: The Jackets is US Standard Size.", "image": "https://fakestoreapi.com/img/51Y5NI-I5jL._AC_UX679_.jpg"},
    {"id": 16, "title": "Lock and Love Women's Removable Hooded Faux Leather Moto Biker Jacket", "price": 29.95, "category": "women's clothing", "description": "100% POLYURETHANE(shell) 100% POLYESTER(lining).", "image": "https://fakestoreapi.com/img/81XH0e8fefL._AC_UY879_.jpg"},
    {"id": 17, "title": "Rain Jacket Women Windbreaker Striped Climbing Raincoats", "price": 39.99, "category": "women's clothing", "description": "Lightweight perfect for trip or casual wear.", "image": "https://fakestoreapi.com/img/71HblAHs1xL._AC_UY879_-2.jpg"},
    {"id": 18, "title": "MBJ Women's Solid Short Sleeve Boat Neck V", "price": 9.85, "category": "women's clothing", "description": "95% RAYON 5% SPANDEX, Made in USA or Imported.", "image": "https://fakestoreapi.com/img/71z3kpMAYsL._AC_UY879_.jpg"},
    {"id": 19, "title": "Opna Women's Short Sleeve Moisture Tunic", "price": 7.95, "category": "women's clothing", "description": "100% Polyester, Machine wash, 100% Polyester.", "image": "https://fakestoreapi.com/img/51eg55uWmdL._AC_UX679_.jpg"},
    {"id": 20, "title": "DANVOUY Womens T Shirt Casual Cotton Short", "price": 12.99, "category": "women's clothing", "description": "95% COTTON 5% POLYESTER, Made in USA or Imported.", "image": "https://fakestoreapi.com/img/61pHAEJ4NML._AC_UX679_.jpg"},
]

USERS = [
    {"id": 1, "email": "john@gmail.com", "username": "johnd", "name": {"firstname": "john", "lastname": "doe"}, "phone": "1-570-236-7033", "address": {"city": "kilsyth", "street": "7835 new road", "number": 3, "zipcode": "12926-3874"}},
    {"id": 2, "email": "morrison@gmail.com", "username": "mor_2314", "name": {"firstname": "david", "lastname": "morrison"}, "phone": "1-570-236-7033", "address": {"city": "killsyth", "street": "567 park way", "number": 7, "zipcode": "12926-3874"}},
    {"id": 3, "email": "kevin@gmail.com", "username": "kevinryan", "name": {"firstname": "kevin", "lastname": "ryan"}, "phone": "1-570-236-7033", "address": {"city": "Cullman", "street": "Frances Ct", "number": 86, "zipcode": "29567-1452"}},
    {"id": 4, "email": "don@gmail.com", "username": "donero", "name": {"firstname": "don", "lastname": "romer"}, "phone": "1-570-236-7033", "address": {"city": "El Cajon", "street": "7th Ave", "number": 7, "zipcode": "29567-1452"}},
    {"id": 5, "email": "derek@gmail.com", "username": "derek", "name": {"firstname": "derek", "lastname": "powell"}, "phone": "1-570-236-7033", "address": {"city": "San Antonio", "street": "Hunters Creek Dr", "number": 7835, "zipcode": "98234-1203"}},
    {"id": 6, "email": "david_42@gmail.com", "username": "david_42", "name": {"firstname": "david", "lastname": "morrison"}, "phone": "1-570-236-7033", "address": {"city": "kilsyth", "street": "new road", "number": 7835, "zipcode": "12926-3874"}},
    {"id": 7, "email": "snyder@gmail.com", "username": "snyder", "name": {"firstname": "roberta", "lastname": "snyder"}, "phone": "1-570-236-7033", "address": {"city": "Cullman", "street": "Frances Ct", "number": 86, "zipcode": "29567-1452"}},
    {"id": 8, "email": "william@gmail.com", "username": "william", "name": {"firstname": "william", "lastname": "hopkins"}, "phone": "1-570-236-7033", "address": {"city": "San Antonio", "street": "Hunters Creek Dr", "number": 7835, "zipcode": "98234-1203"}},
    {"id": 9, "email": "jimmie@gmail.com", "username": "jimmie_k", "name": {"firstname": "jimmie", "lastname": "kiehn"}, "phone": "1-570-236-7033", "address": {"city": "Cullman", "street": "Frances Ct", "number": 86, "zipcode": "29567-1452"}},
    {"id": 10, "email": "kate@gmail.com", "username": "kate_h", "name": {"firstname": "kate", "lastname": "holt"}, "phone": "1-570-236-7033", "address": {"city": "El Cajon", "street": "7th Ave", "number": 7, "zipcode": "29567-1452"}},
]

def generate_orders(num_orders=None, date=None):
    if num_orders is None:
        num_orders = random.randint(20, 50)

    if date is None:
        order_date = date_class.today() - timedelta(days=1)
    else:
        order_date = date

    orders = []
    for _ in range(num_orders):
        product = random.choice(PRODUCTS)
        user = random.choice(USERS)

        order = {
            "order_id": str(uuid.uuid4()),
            "user_id": user["id"],
            "product_id": product["id"],
            "quantity": random.randint(1, 5),
            "unit_price": product["price"],
            "discount": round(random.uniform(0, 0.2), 2),
            "status": random.choice(STATUSES),
            "created_at": order_date.isoformat() if hasattr(order_date, 'isoformat') else order_date.strftime('%Y-%m-%d')
        }
        orders.append(order)

    return orders

if __name__ == "__main__":
    orders = generate_orders()
    print(f"Orders generated: {len(orders)}")
    print(f"Sample order: {orders[0]}")