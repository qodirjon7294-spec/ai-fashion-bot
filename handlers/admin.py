from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder
import database as db
import config
import json

router = Router()

def is_admin(user_id: int) -> bool:
    if not config.ADMIN_IDS:
        return True  # If no admin IDs set, allow for owner setup
    return user_id in config.ADMIN_IDS

@router.message(Command("admin"))
async def cmd_admin(message: Message):
    if not is_admin(message.from_user.id):
        await message.answer("⛔️ Сизда админ ҳуқуқи мавжуд эмас.")
        return
        
    products = db.get_all_products()
    orders = []
    if db.ORDERS_FILE.exists():
        try:
            with open(db.ORDERS_FILE, "r", encoding="utf-8") as f:
                orders = json.load(f)
        except Exception:
            pass
            
    users = {}
    if db.USERS_FILE.exists():
        try:
            with open(db.USERS_FILE, "r", encoding="utf-8") as f:
                users = json.load(f)
        except Exception:
            pass
            
    total_revenue = sum(o.get("total", 0) for o in orders)
    
    text = (
        "👑 **Админ Панель — MODA & STYLE:**\n\n"
        f"📊 **Статистика:**\n"
        f"• Жами маҳсулотлар: **{len(products)} та**\n"
        f"• Жами буюртмалар: **{len(orders)} та**\n"
        f"• Жами савдо: **{db.format_price(total_revenue)}**\n"
        f"• Рўйхатдан ўтган мижозлар: **{len(users)} та**\n\n"
        "👇 Керакли бўлимни танланг:"
    )
    
    builder = InlineKeyboardBuilder()
    builder.button(text="📦 Сўнгги буюртмалар", callback_data="admin_orders")
    builder.button(text="🔄 Базани янгилаш", callback_data="admin_reload")
    builder.adjust(1)
    
    await message.answer(text, reply_markup=builder.as_markup())

@router.callback_query(F.data == "admin_orders")
async def cb_admin_orders(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("Рухсат йўқ", show_alert=True)
        return
        
    orders = []
    if db.ORDERS_FILE.exists():
        try:
            with open(db.ORDERS_FILE, "r", encoding="utf-8") as f:
                orders = json.load(f)
        except Exception:
            pass
            
    if not orders:
        await callback.answer("Ҳозирча янги буюртмалар йўқ.", show_alert=True)
        return
        
    text = "📦 **Сўнгги 5 та буюртма:**\n\n"
    for o in orders[-5:]:
        text += (
            f"🔹 **Рақам:** `{o.get('order_id')}`\n"
            f"👤 **Мижоз:** {o.get('customer_name')} ({o.get('customer_phone')})\n"
            f"📍 **Манзил:** {o.get('customer_address')}\n"
            f"💳 **Тўлов:** {o.get('payment_method')} | Сумма: **{db.format_price(o.get('total', 0))}**\n"
            f"-------------------------\n"
        )
        
    await callback.message.answer(text)
    await callback.answer()

@router.callback_query(F.data == "admin_reload")
async def cb_admin_reload(callback: CallbackQuery):
    db.load_products_data()
    await callback.answer("✅ База муваффақиятли қайта юкланди!", show_alert=True)