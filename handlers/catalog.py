from aiogram import Router, F
from aiogram.types import CallbackQuery, Message, FSInputFile
from pathlib import Path
import database as db
import keyboards as kb
import logging

logger = logging.getLogger(__name__)
router = Router()
BASE_DIR = Path(__file__).resolve().parent.parent

@router.callback_query(F.data == "back_to_categories")
async def cb_back_to_categories(callback: CallbackQuery):
    text = "🛍 **Кийимлар Каталоги:**\n\nҚуйидаги бўлимлардан бирини танланг:"
    try:
        await callback.message.edit_text(text, reply_markup=kb.get_categories_keyboard())
    except Exception:
        await callback.message.answer(text, reply_markup=kb.get_categories_keyboard())
    await callback.answer()

@router.callback_query(F.data.startswith("cat_"))
async def cb_show_category(callback: CallbackQuery):
    cat_id = callback.data.split("_")[1]
    cat = db.get_category_by_id(cat_id)
    if not cat:
        await callback.answer("Категория топилмади", show_alert=True)
        return
        
    text = f"{cat['name_uz']}\n_{cat.get('description', '')}_\n\n👇 Маҳсулотни танланг:"
    try:
        await callback.message.edit_text(text, reply_markup=kb.get_products_keyboard(cat_id, page=0))
    except Exception:
        await callback.message.answer(text, reply_markup=kb.get_products_keyboard(cat_id, page=0))
    await callback.answer()

@router.callback_query(F.data.startswith("catpage_"))
async def cb_category_page(callback: CallbackQuery):
    parts = callback.data.split("_")
    cat_id = parts[1]
    page = int(parts[2])
    cat = db.get_category_by_id(cat_id)
    
    text = f"{cat['name_uz'] if cat else 'Каталог'}\n\n👇 Маҳсулотни танланг:"
    await callback.message.edit_text(text, reply_markup=kb.get_products_keyboard(cat_id, page=page))
    await callback.answer()

@router.callback_query(F.data.startswith("prod_"))
async def cb_show_product(callback: CallbackQuery):
    prod_id = int(callback.data.split("_")[1])
    product = db.get_product_by_id(prod_id)
    if not product:
        await callback.answer("Маҳсулот топилмади", show_alert=True)
        return
        
    sizes_str = ", ".join(product.get("sizes", []))
    colors_str = ", ".join(product.get("colors", []))
    
    caption = (
        f"🏷 **{product['name']}**\n\n"
        f"💰 **Нархи:** {db.format_price(product['price'])}\n"
        f"📏 **Ўлчамлар:** {sizes_str}\n"
        f"🎨 **Ранглар:** {colors_str}\n\n"
        f"📝 **Тавсиф:** {product.get('description', '')}\n\n"
        f"✨ *Ўзингизга маъқул ўлчам ва рангни танлаб, «Саватчага қўшиш» тугмасини босинг:*"
    )
    
    markup = kb.get_product_detail_keyboard(product, size_idx=0, color_idx=0)
    photo_rel = product.get("photo", "")
    
    # Send photo with caption
    if photo_rel:
        local_path = BASE_DIR / photo_rel
        if local_path.exists():
            try:
                await callback.message.answer_photo(
                    photo=FSInputFile(str(local_path)),
                    caption=caption,
                    reply_markup=markup
                )
                await callback.answer()
                return
            except Exception as e:
                logger.error(f"Error sending photo {local_path}: {e}")
                
    # Fallback to text message if photo missing
    await callback.message.answer(caption, reply_markup=markup)
    await callback.answer()

@router.callback_query(F.data.startswith("sz_"))
async def cb_set_size_compact(callback: CallbackQuery):
    parts = callback.data.split("_")
    prod_id = int(parts[1])
    s_idx = int(parts[2])
    c_idx = int(parts[3])
    
    product = db.get_product_by_id(prod_id)
    if not product:
        await callback.answer()
        return
        
    markup = kb.get_product_detail_keyboard(product, size_idx=s_idx, color_idx=c_idx)
    try:
        await callback.message.edit_reply_markup(reply_markup=markup)
    except Exception:
        pass
    selected_size = product["sizes"][s_idx] if s_idx < len(product["sizes"]) else ""
    await callback.answer(f"Ўлчам: {selected_size}")

@router.callback_query(F.data.startswith("cl_"))
async def cb_set_color_compact(callback: CallbackQuery):
    parts = callback.data.split("_")
    prod_id = int(parts[1])
    s_idx = int(parts[2])
    c_idx = int(parts[3])
    
    product = db.get_product_by_id(prod_id)
    if not product:
        await callback.answer()
        return
        
    markup = kb.get_product_detail_keyboard(product, size_idx=s_idx, color_idx=c_idx)
    try:
        await callback.message.edit_reply_markup(reply_markup=markup)
    except Exception:
        pass
    selected_color = product["colors"][c_idx] if c_idx < len(product.get("colors", [])) else ""
    await callback.answer(f"Ранг: {selected_color}")

@router.callback_query(F.data.startswith("add_"))
async def cb_add_to_cart_compact(callback: CallbackQuery):
    user_id = callback.from_user.id
    parts = callback.data.split("_")
    prod_id = int(parts[1])
    s_idx = int(parts[2])
    c_idx = int(parts[3])
    
    product = db.get_product_by_id(prod_id)
    if not product:
        await callback.answer("Хатолик юз берди", show_alert=True)
        return
        
    sizes = product.get("sizes", ["Standart"])
    colors = product.get("colors", ["Asosiy"])
    size = sizes[s_idx] if s_idx < len(sizes) else sizes[0]
    color = colors[c_idx] if c_idx < len(colors) else colors[0]
    
    db.add_to_cart(user_id, prod_id, size=size, color=color, quantity=1)
    await callback.answer(f"✅ «{product['name']}» ({size}, {color}) саватчага қўшилди!", show_alert=True)