from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery, ReplyKeyboardRemove
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
import database as db
import keyboards as kb
import config

router = Router()

class CheckoutStates(StatesGroup):
    waiting_for_name = State()
    waiting_for_phone = State()
    waiting_for_address = State()
    waiting_for_payment = State()
    waiting_for_confirmation = State()

def render_cart_message(user_id: int) -> tuple[str, any]:
    cart_data = db.calculate_cart_total(user_id)
    items = cart_data["items"]
    subtotal = cart_data["subtotal"]
    delivery = cart_data["delivery"]
    total = cart_data["total"]
    
    if not items:
        text = (
            "🛒 **Сизнинг саватчангиз бўш.**\n\n"
            "Каталогга ўтиб, ўзингизга ёққан замонавий либосларни саватчага қўшинг!"
        )
        return text, kb.get_cart_keyboard(cart_data)
        
    text = "🛒 **Сизнинг саватчангиз:**\n\n"
    for i, item in enumerate(items, 1):
        text += (
            f"{i}. **{item['name']}**\n"
            f"   • Ўлчам: `{item['size']}` | Ранг: `{item['color']}`\n"
            f"   • {item['quantity']} х {db.format_price(item['price'])} = **{db.format_price(item['total'])}**\n\n"
        )
        
    text += f"━━━━━━━━━━━━━━━━━━━━\n"
    text += f"🛍 **Товарлар суммаси:** {db.format_price(subtotal)}\n"
    
    if delivery == 0:
        text += f"🚚 **Етказиб бериш:** 0 сўм (**БЕПУЛ 🎉** — 500 000 сўмдан ошгани учун)\n"
    else:
        remaining = config.FREE_DELIVERY_THRESHOLD - subtotal
        text += (
            f"🚚 **Етказиб бериш:** {db.format_price(delivery)}\n"
            f"💡 *(Яна {db.format_price(remaining)}лик харид қилсангиз, етказиб бериш БЕПУЛ бўлади!)*\n"
        )
        
    text += f"\n💰 **ЖАМИ ТЎЛОВ:** **{db.format_price(total)}**\n"
    return text, kb.get_cart_keyboard(cart_data)

@router.message(F.text == "🛒 Саватча")
async def show_cart_message(message: Message):
    text, markup = render_cart_message(message.from_user.id)
    await message.answer(text, reply_markup=markup)

@router.callback_query(F.data.startswith("cinc_"))
async def cb_cart_inc(callback: CallbackQuery):
    key = callback.data.replace("cinc_", "")
    db.update_cart_quantity(callback.from_user.id, key, 1)
    text, markup = render_cart_message(callback.from_user.id)
    try:
        await callback.message.edit_text(text, reply_markup=markup)
    except Exception:
        pass
    await callback.answer()

@router.callback_query(F.data.startswith("cdec_"))
async def cb_cart_dec(callback: CallbackQuery):
    key = callback.data.replace("cdec_", "")
    db.update_cart_quantity(callback.from_user.id, key, -1)
    text, markup = render_cart_message(callback.from_user.id)
    try:
        await callback.message.edit_text(text, reply_markup=markup)
    except Exception:
        pass
    await callback.answer()

@router.callback_query(F.data.startswith("cdel_"))
async def cb_cart_del(callback: CallbackQuery):
    key = callback.data.replace("cdel_", "")
    db.remove_from_cart(callback.from_user.id, key)
    text, markup = render_cart_message(callback.from_user.id)
    try:
        await callback.message.edit_text(text, reply_markup=markup)
    except Exception:
        pass
    await callback.answer("Маҳсулот саватчадан олиб ташланди")

@router.callback_query(F.data == "cart_clear")
async def cb_cart_clear(callback: CallbackQuery):
    db.clear_user_cart(callback.from_user.id)
    text, markup = render_cart_message(callback.from_user.id)
    try:
        await callback.message.edit_text(text, reply_markup=markup)
    except Exception:
        pass
    await callback.answer("Саватча тозаланди")

# Checkout flow
@router.callback_query(F.data == "checkout_start")
async def cb_checkout_start(callback: CallbackQuery, state: FSMContext):
    cart_data = db.calculate_cart_total(callback.from_user.id)
    if not cart_data["items"]:
        await callback.answer("Саватчангиз бўш!", show_alert=True)
        return
        
    await state.set_state(CheckoutStates.waiting_for_name)
    await state.update_data(cart_data=cart_data)
    
    await callback.message.answer(
        "📝 **Буюртмани расмийлаштириш (1/4):**\n\nИлтимос, исм ва фамилиянгизни ёзинг:",
        reply_markup=ReplyKeyboardRemove()
    )
    await callback.answer()

@router.message(CheckoutStates.waiting_for_name)
async def process_checkout_name(message: Message, state: FSMContext):
    if message.text == "❌ Буюртмани бекор қилиш":
        await state.clear()
        await message.answer("Буюртма бекор қилинди.", reply_markup=kb.get_main_menu())
        return
        
    await state.update_data(customer_name=message.text.strip())
    await state.set_state(CheckoutStates.waiting_for_phone)
    
    await message.answer(
        "📱 **Телефон рақамингиз (2/4):**\n\n"
        "Қуйидаги «Телефон рақамимни юбориш» тугмасини босинг ёки рақамингизни ёзиб юборинг (Масалан: +998 90 123 45 67):",
        reply_markup=kb.get_phone_request_keyboard()
    )

@router.message(CheckoutStates.waiting_for_phone, F.contact)
async def process_checkout_contact(message: Message, state: FSMContext):
    phone = message.contact.phone_number
    await state.update_data(customer_phone=phone)
    await state.set_state(CheckoutStates.waiting_for_address)
    
    await message.answer(
        "📍 **Етказиб бериш манзили (3/4):**\n\n"
        "Манзилингизни ёзинг (Шаҳар, туман, кўча, уй) ёки «Локацияни юбориш» тугмасини босинг:",
        reply_markup=kb.get_location_request_keyboard()
    )

@router.message(CheckoutStates.waiting_for_phone, F.text)
async def process_checkout_phone_text(message: Message, state: FSMContext):
    if message.text == "❌ Буюртмани бекор қилиш":
        await state.clear()
        await message.answer("Буюртма бекор қилинди.", reply_markup=kb.get_main_menu())
        return
        
    await state.update_data(customer_phone=message.text.strip())
    await state.set_state(CheckoutStates.waiting_for_address)
    
    await message.answer(
        "📍 **Етказиб бериш манзили (3/4):**\n\n"
        "Манзилингизни ёзинг (Шаҳар, туман, кўча, уй) ёки «Локацияни юбориш» тугмасини босинг:",
        reply_markup=kb.get_location_request_keyboard()
    )

@router.message(CheckoutStates.waiting_for_address, F.location)
async def process_checkout_location(message: Message, state: FSMContext):
    loc = f"Геолокация: {message.location.latitude}, {message.location.longitude}"
    await state.update_data(customer_address=loc)
    await state.set_state(CheckoutStates.waiting_for_payment)
    
    await message.answer(
        "💳 **Тўлов усулини танланг (4/4):**",
        reply_markup=kb.get_payment_keyboard()
    )

@router.message(CheckoutStates.waiting_for_address, F.text)
async def process_checkout_address_text(message: Message, state: FSMContext):
    if message.text == "❌ Буюртмани бекор қилиш":
        await state.clear()
        await message.answer("Буюртма бекор қилинди.", reply_markup=kb.get_main_menu())
        return
        
    await state.update_data(customer_address=message.text.strip())
    await state.set_state(CheckoutStates.waiting_for_payment)
    
    await message.answer(
        "💳 **Тўлов усулини танланг (4/4):**",
        reply_markup=kb.get_payment_keyboard()
    )

@router.callback_query(CheckoutStates.waiting_for_payment, F.data.startswith("pay_"))
async def process_checkout_payment(callback: CallbackQuery, state: FSMContext):
    pay_type = {
        "pay_click": "Click",
        "pay_payme": "Payme",
        "pay_cash": "Етказилганда нақд пул"
    }.get(callback.data, "Бошқа")
    
    await state.update_data(payment_method=pay_type)
    data = await state.get_data()
    cart_data = data["cart_data"]
    
    confirm_text = (
        "📋 **Буюртмани тасдиқлаш:**\n\n"
        f"👤 **Мижоз:** {data.get('customer_name')}\n"
        f"📱 **Телефон:** {data.get('customer_phone')}\n"
        f"📍 **Манзил:** {data.get('customer_address')}\n"
        f"💳 **Тўлов тури:** {pay_type}\n\n"
        f"🛍 **Товарлар:**\n"
    )
    
    for item in cart_data["items"]:
        confirm_text += f"• {item['name']} ({item['size']}, {item['color']}) — {item['quantity']} дона\n"
        
    confirm_text += f"\n💰 **Умумий тўлов:** **{db.format_price(cart_data['total'])}**\n\n"
    confirm_text += "Буюртмани тасдиқлайсизми?"
    
    await state.set_state(CheckoutStates.waiting_for_confirmation)
    await callback.message.edit_text(confirm_text, reply_markup=kb.get_order_confirm_keyboard())
    await callback.answer()

@router.callback_query(F.data == "checkout_cancel")
async def cb_checkout_cancel(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.answer("Буюртма бекор қилинди.", reply_markup=kb.get_main_menu())
    await callback.answer()

@router.callback_query(CheckoutStates.waiting_for_confirmation, F.data == "order_confirm_final")
async def cb_order_confirm_final(callback: CallbackQuery, state: FSMContext, bot: Bot):
    user_id = callback.from_user.id
    data = await state.get_data()
    cart_data = data["cart_data"]
    
    order_data = {
        "user_id": user_id,
        "customer_name": data.get("customer_name"),
        "customer_phone": data.get("customer_phone"),
        "customer_address": data.get("customer_address"),
        "payment_method": data.get("payment_method"),
        "items": cart_data["items"],
        "subtotal": cart_data["subtotal"],
        "delivery": cart_data["delivery"],
        "total": cart_data["total"]
    }
    
    order_id = db.save_order(order_data)
    db.clear_user_cart(user_id)
    await state.clear()
    
    success_text = (
        f"🎉 **Табриклаймиз! Буюртмангиз қабул қилинди!**\n\n"
        f"🔢 **Буюртма рақами:** `{order_id}`\n"
        f"💰 **Жами сумма:** {db.format_price(order_data['total'])}\n\n"
        f"📞 Менеджеримиз тез орада сиз билан боғланиб, буюртмани тасдиқлайди.\n"
        f"Харидингиз учун ташаккур!"
    )
    
    await callback.message.answer(success_text, reply_markup=kb.get_main_menu())
    await callback.answer("Буюртма муваффақиятли юборилди!")
    
    # Notify admin
    admin_text = (
        f"🔔 **ЯНГИ БУЮРТМА КЕЛДИ!**\n\n"
        f"🔢 **Рақам:** `{order_id}`\n"
        f"👤 **Мижоз:** {order_data['customer_name']}\n"
        f"📱 **Тел:** {order_data['customer_phone']}\n"
        f"📍 **Манзил:** {order_data['customer_address']}\n"
        f"💳 **Тўлов:** {order_data['payment_method']}\n\n"
        f"🛍 **Товарлар:**\n"
    )
    for it in order_data["items"]:
        admin_text += f"• {it['name']} ({it['size']}, {it['color']}) x {it['quantity']} = {db.format_price(it['total'])}\n"
    admin_text += f"\n💰 **Жами сумма:** **{db.format_price(order_data['total'])}**"
    
    for admin_id in config.ADMIN_IDS:
        try:
            await bot.send_message(admin_id, admin_text)
        except Exception:
            pass