from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from pathlib import Path
import database as db
import keyboards as kb
import ai_stylist
import memory as mem
import config

router = Router()

def get_stylist_action_keyboard(products: list) -> InlineKeyboardMarkup:
    from aiogram.utils.keyboard import InlineKeyboardBuilder
    builder = InlineKeyboardBuilder()
    
    for p in products:
        builder.row(InlineKeyboardButton(
            text=f"👁 {p['name']} ({db.format_price(p['price'])})",
            callback_data=f"prod_{p['id']}"
        ))
        
    builder.row(
        InlineKeyboardButton(text="🔄 Хотирани тозалаш", callback_data="clear_ai_memory"),
        InlineKeyboardButton(text="🛍 Каталогга ўтиш", callback_data="back_to_categories")
    )
    return builder.as_markup()

@router.message(F.text == "🤖 AI Стилист")
async def cmd_ai_stylist(message: Message):
    text = (
        "🤖 **Сизнинг шахсий профессионал AI Стилистингизга хуш келибсиз!**\n\n"
        "Мен сизнинг ҳар қандай саволингизни диққат билан ўрганиб, шахсий тавсиялар бераман.\n\n"
        "💭 **Сиз менга исталган нарсани ёзишингиз мумкин:**\n"
        "• *«Аввал менга саволлар бер, кейин тавсия қил»*\n"
        "• *«Менда қора шим бор, 500 минг бюджет билан тўйга нима кийсам бўлади?»*\n"
        "• *«Бўйим 180, вазним 75, қиз билан учрашувга образ тузиб бер»*\n\n"
        "👇 Ёки қуйидаги тайёр тугмалардан бирини танланг:"
    )
    await message.answer(text, reply_markup=kb.get_ai_quick_prompts_keyboard())

@router.callback_query(F.data == "clear_ai_memory")
async def cb_clear_memory(callback: CallbackQuery):
    mem.clear_user_history(callback.from_user.id)
    await callback.answer("✅ Диалог хотираси тозаланди! Янги савол беришингиз мумкин.", show_alert=True)

@router.message(F.text == "📏 Ўлчам аниқлаш")
async def cmd_size_help(message: Message):
    text = (
        "📏 **Ўлчамингизни аниқлаш:**\n\n"
        "Илтимос, бўйингиз ва вазнингизни ёзиб юборинг.\n"
        "Масалан: *Бўйим 178, вазним 75*"
    )
    await message.answer(text)

# Handle API Key paste directly
@router.message(F.text.startswith("AIzaSy"))
async def handle_api_key_submission(message: Message):
    new_key = message.text.strip()
    config.GEMINI_API_KEY = new_key
    
    # Save to .env
    env_file = Path(__file__).resolve().parent.parent / ".env"
    lines = []
    if env_file.exists():
        with open(env_file, "r", encoding="utf-8") as f:
            lines = f.readlines()
            
    updated = False
    new_lines = []
    for line in lines:
        if line.startswith("GEMINI_API_KEY="):
            new_lines.append(f"GEMINI_API_KEY={new_key}\n")
            updated = True
        else:
            new_lines.append(line)
            
    if not updated:
        new_lines.append(f"\nGEMINI_API_KEY={new_key}\n")
        
    with open(env_file, "w", encoding="utf-8") as f:
        f.writelines(new_lines)
        
    await message.answer(
        "🎉 **Google Gemini API Key муваффақиятли уланди!**\n\n"
        "Энди бот ҳақиқий Google Gemini 1.5/2.0 сунъий интеллекти ва тўлиқ хотира билан ишлайди.\n"
        "Бемалол исталган саволингизни ёзиб синаб кўришингиз мумкин!"
    )

# Handle all incoming stylist messages
@router.message(F.text)
async def handle_ai_message(message: Message):
    # Ignore standard menu commands
    if message.text in ["🛍 Каталог", "👗 Аёллар", "👔 Эркаклар", "🛒 Саватча", "📦 Буюртмаларим", "ℹ️ Дўкон ҳақида", "📞 Боғланиш", "❌ Буюртмани бекор қилиш"]:
        return
        
    user_id = message.from_user.id
    user_text = message.text.strip()
    
    # Send typing status while AI processes
    await message.bot.send_chat_action(chat_id=message.chat.id, action="typing")
    
    result = ai_stylist.get_style_advice(user_text, user_id=user_id)
    reply_text = result.get("text", "")
    products = result.get("products", [])
    
    if products:
        markup = get_stylist_action_keyboard(products)
        await message.answer(reply_text, reply_markup=markup)
    else:
        await message.answer(reply_text)