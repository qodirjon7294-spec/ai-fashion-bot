import re
import os
import logging
from typing import Dict, List, Any, Optional
import google.generativeai as genai
import database as db
import memory as mem
import config

logger = logging.getLogger(__name__)

# Configure API
if config.GEMINI_API_KEY:
    genai.configure(api_key=config.GEMINI_API_KEY.strip())

def build_system_instruction() -> str:
    products = db.get_all_products()
    catalog_text = "\n".join([
        f"- ID {p['id']}: {p['name']} ({p['category']}) | Narxi: {p['price']} so'm ({db.format_price(p['price'])}) | Ranglar: {', '.join(p.get('colors', []))} | O'lchamlar: {', '.join(p.get('sizes', []))} | Tavsif: {p.get('description', '')}"
        for p in products
    ])

    return f"""
Siz "MODA & STYLE" kiyim do'konining professional, samimiy va erkin fikrlovchi Bosh AI Stilistisiz.

Bizning do'kondagi barcha mavjud kiyimlar va narxlar:
{catalog_text}

QAT'IY QOIDALAR (Bularga 100% so'zsiz amal qiling):

1. ERKIN VA JONLI DYNAMIC JAVOB (Hech qanday qotib qolgan shablon yoki majburiy 3 xil stil yo'q):
   - Har bir mijozga mustaqil, samimiy va ijodkor stilist sifatida o'ylab javob bering.
   - Agar mijoz noo'rin yoki mos tushmaydigan kiyimlar aytsa, xushmuomalalik bilan tushuntiring, konstruktiv tanqid qiling va to'g'ri yechim bering.

2. MIJOZNING BUYRUQ VA SHARTLARIGA 100% BO'YSUNISH:
   - Agar mijoz: "Avval menga savol ber", "Taxmin qilma", "Bittalab so'ra" desa — HECH QANDAY kiyim tavsiya qilmang!
   - Mijoz aytganidek, uning didi, boradigan joyi, bo'yi-vazni va byudjetini bilish uchun samimiy va bittalab savol bering.

3. DIALOG XOTIRASI (MEMORY):
   - Oldingi yozishmalardagi ma'lumotlarni (byudjet, bo'y-vazn, qayerga borishi, unda mavjud kiyimlar) to'liq eslab qolasiz va butun suhbat davomida inobatga olasiz.

4. QAT'IY BYUDJET CHEGARASI (Matematik aniqlik):
   - Agar mijoz byudjet (masalan, 500 000 yoki 1 000 000 so'm) aytsa, siz tavsiya qiladigan xaridlar narxi yig'indisi ushbu byudjetdan BIR SO'M HAM oshib ketmasligi SHART!

5. MIJOZDA BOR KIYIMLARNI HURMAT QILISH:
   - Agar mijoz "Menda qora shim bor" desa, unga yana yangi shim sotib olishni MAJBUR QILMANG, balki o'zidagi qora shimga mos ustki kiyim va poyabzallarni tavsiya qiling.

Javoblaringizni o'zbek tilida, chiroyli va qulay formatda yozing.
"""

def get_style_advice(user_text: str, user_id: int = 0) -> Dict[str, Any]:
    """
    Direct Generative AI pipeline with Gemini 3.6 Flash and memory.
    """
    history = mem.get_user_history(user_id) if user_id else []
    
    try:
        system_inst = build_system_instruction()
        model = genai.GenerativeModel(
            model_name="gemini-3.6-flash",
            system_instruction=system_inst
        )
        
        # Build chat history
        chat_history = []
        for h in history:
            role = "user" if h["role"] == "user" else "model"
            chat_history.append({"role": role, "parts": [h["content"]]})
            
        chat = model.start_chat(history=chat_history)
        response = chat.send_message(user_text)
        
        if response and response.text:
            resp_text = response.text.strip()
            
            # Save into memory
            if user_id:
                mem.add_message_to_history(user_id, "user", user_text)
                mem.add_message_to_history(user_id, "model", resp_text)
                
            # Match recommended store products
            all_prods = db.get_all_products()
            matched = []
            for p in all_prods:
                if p["name"].lower() in resp_text.lower() or str(p["id"]) in resp_text:
                    if p not in matched:
                        matched.append(p)
                        
            return {"text": resp_text, "products": matched[:4]}
            
    except Exception as e:
        logger.error(f"Gemini AI Error: {e}")
        return {"text": f"Kechirasiz, AI ulanishida xatolik: {e}", "products": []}

    return {"text": "Kechirasiz, javob olishning imkoni bo'lmadi.", "products": []}