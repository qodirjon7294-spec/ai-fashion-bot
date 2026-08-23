from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import CommandStart, Command
import database as db
import keyboards as kb
import config

router = Router()

@router.message(CommandStart())
async def cmd_start(message: Message):
    user_id = message.from_user.id
    user_name = message.from_user.full_name or "Ҳурматли мижоз"
    safe_name = user_name.replace("*", "").replace("_", "").replace("`", "")
    
    db.save_user(user_id, {
        "full_name": user_name,
        "username": message.from_user.username
    })
    
    welcome_text = (
        f"👋 **Ассалому алайкум, {safe_name}!**\n\n"
        f"🌟 **{config.STORE_NAME}** расмий ботига хуш келибсиз!\n\n"
        f"👗 Дўконимизда энг сўнгги урфдаги эркаклар ва аёллар кийимлари, поябзаллар мавжуд.\n\n"
        f"🤖 **Сунъий Интеллект (AI Стилист):**\n"
        f"Сизга тўй, офис ёки кундалик учун идеал кийим танлашда, бўй-вазнингизга қараб аниқ ўлчам аниқлашда ёрдам беради.\n\n"
        f"👇 Қуйидаги бўлимлардан бирини танланг ёки тўғридан-тўғри саволингизни ёзинг:"
    )
    
    await message.answer(welcome_text, reply_markup=kb.get_main_menu())

@router.message(F.text == "🛍 Каталог")
async def show_catalog(message: Message):
    text = "🛍 **Кийимлар Каталоги:**\n\nҚуйидаги бўлимлардан бирини танланг:"
    await message.answer(text, reply_markup=kb.get_categories_keyboard())

@router.message(F.text == "👗 Аёллар")
async def show_women_category(message: Message):
    text = "👗 **Аёллар кийимлари бўлими:**\n\nМаҳсулотни кўриш учун танланг:"
    await message.answer(text, reply_markup=kb.get_products_keyboard("women"))

@router.message(F.text == "👔 Эркаклар")
async def show_men_category(message: Message):
    text = "👔 **Эркаклар кийимлари бўлими:**\n\nМаҳсулотни кўриш учун танланг:"
    await message.answer(text, reply_markup=kb.get_products_keyboard("men"))

@router.message(F.text == "ℹ️ Дўкон ҳақида")
async def show_about(message: Message):
    about_text = (
        f"✨ **{config.STORE_NAME}**\n\n"
        f"🌟 Бизнинг мақсадимиз — сифатли, замонавий ва қулай кийимларни сизга ҳамёнбоп нархларда тақдим этиш.\n\n"
        f"🚚 **Етказиб бериш:**\n"
        f"• Тошкент шаҳри бўйлаб — 25 000 сўм (1 кунда)\n"
        f"• 500 000 сўмдан ортиқ буюртмаларга — **БЕПУЛ** етказиб берилади!\n"
        f"• Ўзбекистон бўйлаб почта орқали етказиш — 2-3 кун\n\n"
        f"📍 **Манзил:** {config.STORE_ADDRESS}\n"
        f"⏰ **Иш вақти:** Ҳар куни 09:00 дан 21:00 гача"
    )
    await message.answer(about_text)

@router.message(F.text == "📞 Боғланиш")
async def show_contacts(message: Message):
    contact_text = (
        "📞 **Биз билан боғланиш:**\n\n"
        f"📱 **Телефон:** {config.STORE_PHONE}\n"
        f"💬 **Телеграм:** {config.STORE_TELEGRAM}\n"
        "📸 **Инстаграм:** @moda\\_style\\_uz\n\n"
        "Саволларингиз ёки таклифларингиз бўлса, менеджерларимиз сизга ёрдам беришдан мамнун!"
    )
    await message.answer(contact_text)

@router.message(F.text == "📦 Буюртмаларим")
async def show_my_orders(message: Message):
    user_id = message.from_user.id
    
    import json
    orders_list = []
    if db.ORDERS_FILE.exists():
        try:
            with open(db.ORDERS_FILE, "r", encoding="utf-8") as f:
                all_orders = json.load(f)
                orders_list = [o for o in all_orders if o.get("user_id") == user_id]
        except Exception:
            pass
            
    if not orders_list:
        await message.answer("📦 Сизда ҳали амалга оширилган буюртмалар мавжуд эмас.\n\nКаталогга кириб ўзингизга ёққан кийимни танланг! 👇", reply_markup=kb.get_categories_keyboard())
        return
        
    text = "📦 **Сизнинг буюртмаларингиз:**\n\n"
    for o in orders_list[-5:]:
        created = o.get("created_at", "")[:10]
        text += f"🔹 **Буюртма:** `{o.get('order_id')}`\n"
        text += f"📅 Сана: {created} | Ҳолати: **{o.get('status', 'Қабул қилинди')}**\n"
        text += f"💰 Сумма: **{db.format_price(o.get('total', 0))}**\n"
        text += f"-------------------------\n"
        
    await message.answer(text)