import json
import os
from pathlib import Path
from typing import List, Dict, Optional, Any
from datetime import datetime
import config

DATA_DIR = Path(__file__).resolve().parent / "data"
PRODUCTS_FILE = DATA_DIR / "products.json"
ORDERS_FILE = DATA_DIR / "orders.json"
USERS_FILE = DATA_DIR / "users.json"

# In-memory carts: { user_id: { product_id: { "product": dict, "size": str, "color": str, "quantity": int } } }
CARTS: Dict[int, Dict[str, Dict[str, Any]]] = {}

def init_db():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not ORDERS_FILE.exists():
        with open(ORDERS_FILE, "w", encoding="utf-8") as f:
            json.dump([], f, ensure_ascii=False, indent=2)
    if not USERS_FILE.exists():
        with open(USERS_FILE, "w", encoding="utf-8") as f:
            json.dump({}, f, ensure_ascii=False, indent=2)

def load_products_data() -> Dict[str, Any]:
    if not PRODUCTS_FILE.exists():
        return {"categories": [], "products": []}
    with open(PRODUCTS_FILE, "r", encoding="utf-8-sig") as f:
        return json.load(f)

def get_categories() -> List[Dict[str, Any]]:
    data = load_products_data()
    return data.get("categories", [])

def get_category_by_id(cat_id: str) -> Optional[Dict[str, Any]]:
    for cat in get_categories():
        if cat["id"] == cat_id:
            return cat
    return None

def get_all_products() -> List[Dict[str, Any]]:
    data = load_products_data()
    return data.get("products", [])

def get_product_by_id(prod_id: int) -> Optional[Dict[str, Any]]:
    for p in get_all_products():
        if p["id"] == prod_id:
            return p
    return None

def get_products_by_category(cat_id: str) -> List[Dict[str, Any]]:
    return [p for p in get_all_products() if p.get("category") == cat_id]

def search_products(query: str) -> List[Dict[str, Any]]:
    q = query.lower().strip()
    words = q.split()
    results = []
    for p in get_all_products():
        text = f"{p['name']} {p.get('description', '')} {' '.join(p.get('tags', []))} {p.get('category', '')}".lower()
        if any(w in text for w in words):
            results.append(p)
    return results

# Cart operations
def get_user_cart(user_id: int) -> Dict[str, Dict[str, Any]]:
    if user_id not in CARTS:
        CARTS[user_id] = {}
    return CARTS[user_id]

def add_to_cart(user_id: int, product_id: int, size: str = "", color: str = "", quantity: int = 1) -> bool:
    product = get_product_by_id(product_id)
    if not product:
        return False
    cart = get_user_cart(user_id)
    cart_key = f"{product_id}_{size}_{color}"
    if cart_key in cart:
        cart[cart_key]["quantity"] += quantity
    else:
        cart[cart_key] = {
            "product_id": product_id,
            "product": product,
            "size": size or (product["sizes"][0] if product["sizes"] else "Standart"),
            "color": color or (product["colors"][0] if product.get("colors") else "Asosiy"),
            "quantity": quantity
        }
    return True

def remove_from_cart(user_id: int, cart_key: str) -> bool:
    cart = get_user_cart(user_id)
    if cart_key in cart:
        del cart[cart_key]
        return True
    return False

def update_cart_quantity(user_id: int, cart_key: str, change: int) -> bool:
    cart = get_user_cart(user_id)
    if cart_key in cart:
        cart[cart_key]["quantity"] += change
        if cart[cart_key]["quantity"] <= 0:
            del cart[cart_key]
        return True
    return False

def clear_user_cart(user_id: int):
    if user_id in CARTS:
        CARTS[user_id] = {}

def calculate_cart_total(user_id: int) -> Dict[str, Any]:
    cart = get_user_cart(user_id)
    subtotal = 0
    total_items = 0
    items_list = []
    for key, item in cart.items():
        p = item["product"]
        qty = item["quantity"]
        item_total = p["price"] * qty
        subtotal += item_total
        total_items += qty
        items_list.append({
            "key": key,
            "product_id": item["product_id"],
            "name": p["name"],
            "price": p["price"],
            "size": item["size"],
            "color": item["color"],
            "quantity": qty,
            "total": item_total
        })
        
    delivery_fee = 0 if (subtotal >= config.FREE_DELIVERY_THRESHOLD or subtotal == 0) else config.DELIVERY_PRICE
    total = subtotal + delivery_fee
    
    return {
        "items": items_list,
        "total_items": total_items,
        "subtotal": subtotal,
        "delivery": delivery_fee,
        "total": total,
        "is_free_delivery": (subtotal >= config.FREE_DELIVERY_THRESHOLD and subtotal > 0)
    }

# Order operations
def save_order(order_data: Dict[str, Any]) -> str:
    init_db()
    order_id = f"ORD-{datetime.now().strftime('%Y%m%d%H%M%S')}-{order_data.get('user_id', 0) % 1000}"
    order_data["order_id"] = order_id
    order_data["created_at"] = datetime.now().isoformat()
    order_data["status"] = "Янги"
    
    orders = []
    try:
        if ORDERS_FILE.exists():
            with open(ORDERS_FILE, "r", encoding="utf-8-sig") as f:
                orders = json.load(f)
    except Exception:
        orders = []
    
    orders.append(order_data)
    with open(ORDERS_FILE, "w", encoding="utf-8") as f:
        json.dump(orders, f, ensure_ascii=False, indent=2)
        
    return order_id

def save_user(user_id: int, user_data: Dict[str, Any]):
    init_db()
    users = {}
    try:
        if USERS_FILE.exists():
            with open(USERS_FILE, "r", encoding="utf-8-sig") as f:
                users = json.load(f)
    except Exception:
        users = {}
    
    users[str(user_id)] = {
        **users.get(str(user_id), {}),
        **user_data,
        "last_active": datetime.now().isoformat()
    }
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, ensure_ascii=False, indent=2)

def format_price(amount: int) -> str:
    return f"{amount:,}".replace(",", " ") + " сўм"