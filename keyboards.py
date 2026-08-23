from aiogram.types import (
    ReplyKeyboardMarkup, KeyboardButton,
    InlineKeyboardMarkup, InlineKeyboardButton
)
from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder
from typing import List, Dict, Any
import database as db

# Main Menu (Reply Keyboard)
def get_main_menu() -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.row(
        KeyboardButton(text="🛍 Каталог")
    )
    builder.row(
        KeyboardButton(text="👗 Аёллар"),
        KeyboardButton(text="👔 Эркаклар")
    )
    builder.row(
        KeyboardButton(text="🤖 AI Стилист"),
        KeyboardButton(text="📏 Ўлчам аниқлаш")
    )
    builder.row(
        KeyboardButton(text="🛒 Саватча"),
        KeyboardButton(text="📦 Буюртмаларим")
    )
    builder.row(
        KeyboardButton(text="ℹ️ Дўкон ҳақида"),
        KeyboardButton(text="📞 Боғланиш")
    )
    return builder.as_markup(resize_keyboard=True)

# Categories Keyboard (Inline)
def get_categories_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    categories = db.get_categories()
    for cat in categories:
        builder.row(InlineKeyboardButton(
            text=cat["name_uz"],
            callback_data=f"cat_{cat['id']}"
        ))
    return builder.as_markup()

# Products List in Category Keyboard (Inline)
def get_products_keyboard(category_id: str, page: int = 0, per_page: int = 6) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    products = db.get_products_by_category(category_id)
    
    start = page * per_page
    end = start + per_page
    current_products = products[start:end]
    
    for p in current_products:
        builder.row(InlineKeyboardButton(
            text=f"{p['name']} — {db.format_price(p['price'])}",
            callback_data=f"prod_{p['id']}"
        ))
        
    nav_buttons = []
    if page > 0:
        nav_buttons.append(InlineKeyboardButton(text="⬅️ Олдинги", callback_data=f"catpage_{category_id}_{page-1}"))
    if end < len(products):
        nav_buttons.append(InlineKeyboardButton(text="Кейинги ➡️", callback_data=f"catpage_{category_id}_{page+1}"))
        
    if nav_buttons:
        builder.row(*nav_buttons)
        
    builder.row(InlineKeyboardButton(text="⬅️ Барча категориялар", callback_data="back_to_categories"))
    return builder.as_markup()

# Single Product Actions Keyboard (Compact callback_data < 64 bytes)
def get_product_detail_keyboard(product: Dict[str, Any], size_idx: int = 0, color_idx: int = 0) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    prod_id = product["id"]
    sizes = product.get("sizes", ["Standart"])
    colors = product.get("colors", ["Asosiy"])
    
    s_idx = max(0, min(size_idx, len(sizes) - 1))
    c_idx = max(0, min(color_idx, len(colors) - 1))
    
    current_size = sizes[s_idx]
    current_color = colors[c_idx]
    
    # Size selector row
    if len(sizes) > 1:
        size_buttons = []
        for i, s in enumerate(sizes):
            label = f"✅ {s}" if i == s_idx else s
            size_buttons.append(InlineKeyboardButton(
                text=label,
                callback_data=f"sz_{prod_id}_{i}_{c_idx}"
            ))
        builder.row(*size_buttons)
        
    # Color selector row
    if len(colors) > 1:
        color_buttons = []
        for j, c in enumerate(colors):
            label = f"🟢 {c}" if j == c_idx else c
            color_buttons.append(InlineKeyboardButton(
                text=label,
                callback_data=f"cl_{prod_id}_{s_idx}_{j}"
            ))
        builder.row(*color_buttons)
        
    # Add to cart button
    builder.row(InlineKeyboardButton(
        text=f"🛒 Саватчага қўшиш ({current_size})",
        callback_data=f"add_{prod_id}_{s_idx}_{c_idx}"
    ))
    
    builder.row(
        InlineKeyboardButton(text="📏 Ўлчам танлашга ёрдам", callback_data=f"sizehelp_{prod_id}"),
        InlineKeyboardButton(text="⬅️ Рўйхатга қайтиш", callback_data=f"cat_{product['category']}")
    )
    return builder.as_markup()

# Cart Keyboard
def get_cart_keyboard(cart_data: Dict[str, Any]) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    items = cart_data.get("items", [])
    
    if not items:
        builder.row(InlineKeyboardButton(text="🛍 Каталогга ўтиш", callback_data="back_to_categories"))
        return builder.as_markup()
        
    for item in items:
        key = item["key"]
        builder.row(
            InlineKeyboardButton(text=f"➖", callback_data=f"cdec_{key}"),
            InlineKeyboardButton(text=f"{item['name'][:16]}.. ({item['quantity']}x)", callback_data=f"cinfo_{key}"),
            InlineKeyboardButton(text=f"➕", callback_data=f"cinc_{key}"),
            InlineKeyboardButton(text=f"❌", callback_data=f"cdel_{key}")
        )
        
    builder.row(
        InlineKeyboardButton(text="🧹 Саватчани тозалаш", callback_data="cart_clear"),
        InlineKeyboardButton(text="🛍 Каталогга қайтиш", callback_data="back_to_categories")
    )
    builder.row(
        InlineKeyboardButton(text="✅ Буюртма бериш (Checkout)", callback_data="checkout_start")
    )
    return builder.as_markup()

# AI Quick Prompts Keyboard
def get_ai_quick_prompts_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="🏛 Old Money услуби", callback_data="ai_prompt_oldmoney"),
        InlineKeyboardButton(text="🌹 Романтик учрашув", callback_data="ai_prompt_date")
    )
    builder.row(
        InlineKeyboardButton(text="👑 Тўй ва базм луки", callback_data="ai_prompt_wedding"),
        InlineKeyboardButton(text="💼 Иш ва офис классикаси", callback_data="ai_prompt_office")
    )
    builder.row(
        InlineKeyboardButton(text="🧢 Streetwear ва худи", callback_data="ai_prompt_casual"),
        InlineKeyboardButton(text="📏 Ўлчамимни аниқла", callback_data="ai_prompt_size")
    )
    return builder.as_markup()

def get_gender_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="👨 Эркаклар учун", callback_data="gender_men"),
        InlineKeyboardButton(text="👩 Аёллар учун", callback_data="gender_women")
    )
    return builder.as_markup()

def get_phone_request_keyboard() -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.row(KeyboardButton(text="📱 Телефон рақамимни юбориш", request_contact=True))
    builder.row(KeyboardButton(text="❌ Буюртмани бекор қилиш"))
    return builder.as_markup(resize_keyboard=True, one_time_keyboard=True)

def get_location_request_keyboard() -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.row(KeyboardButton(text="📍 Локацияни юбориш", request_location=True))
    builder.row(KeyboardButton(text="❌ Буюртмани бекор қилиш"))
    return builder.as_markup(resize_keyboard=True, one_time_keyboard=True)

def get_payment_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="💳 Click орқали", callback_data="pay_click"),
        InlineKeyboardButton(text="💳 Payme орқали", callback_data="pay_payme")
    )
    builder.row(
        InlineKeyboardButton(text="💵 Етказилганда нақд пул", callback_data="pay_cash")
    )
    builder.row(
        InlineKeyboardButton(text="❌ Бекор қилиш", callback_data="checkout_cancel")
    )
    return builder.as_markup()

def get_order_confirm_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="✅ Буюртмани тасдиқлайман", callback_data="order_confirm_final"),
        InlineKeyboardButton(text="❌ Бекор қилиш", callback_data="checkout_cancel")
    )
    return builder.as_markup()