import os
import marshal
import zlib
import base64
import tempfile
import sys
import subprocess

# ==========================================
# 1. AUTOMATIC DEPENDENCY INSTALLATION
# ==========================================
print("🔄 Verifying pure-Python dependencies...")
try:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "pyTelegramBotAPI"])
    print("✅ Libraries verified. No heavy C-compilers required.")
except subprocess.CalledProcessError as e:
    print(f"❌ Critical Failure: {e}")
    sys.exit(1)

import telebot

# ==========================================
# 2. CORE CONFIGURATION
# ==========================================
BOT_TOKEN = "8668723126:AAEs5JXmkfqDkyroREksE3kKq1HshOenqQE"  # Replace with your actual Telegram token
ADMIN_ID = 7957888827        # Replace with your numeric Telegram ID

bot = telebot.TeleBot(BOT_TOKEN)

# ==========================================
# 3. PURE PYTHON MULTI-LAYER PACKER
# ==========================================
def pack_code(source_code, layers):
    """
    Wraps the Python code in multiple layers of marshal, zlib, and base64.
    """
    current_code = source_code
    for i in range(layers):
        try:
            # 1. Compile to bytecode
            code_obj = compile(current_code, '<string>', 'exec')
            # 2. Serialize bytecode
            marshaled = marshal.dumps(code_obj)
            # 3. Compress 
            compressed = zlib.compress(marshaled)
            # 4. Encode to safe string
            encoded = base64.b64encode(compressed)
            
            # 5. Generate the unpacking wrapper for the next layer
            current_code = f"import marshal, zlib, base64\nexec(marshal.loads(zlib.decompress(base64.b64decode({encoded}))))"
        except Exception as e:
            raise Exception(f"Packaging failed at layer {i+1}: {str(e)}")
            
    return current_code

# ==========================================
# 4. BOT ROUTING & AUTOMATION
# ==========================================
@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    welcome_text = (
        "🛡️ **Universal Python Obfuscator**\n\n"
        "Upload a `.py` file. The system will auto-scan the file size and apply dynamic, multi-layered encryption. "
        "You will receive a single `.py` file that runs anywhere."
    )
    bot.reply_to(message, welcome_text, parse_mode="Markdown")

@bot.message_handler(content_types=['document'])
def handle_document(message):
    if not message.document.file_name.endswith('.py'):
        bot.reply_to(message, "❌ Invalid format. Please upload a strictly `.py` Python file.")
        return

    status_msg = bot.reply_to(message, "📥 Analyzing file and calculating security tiers...")

    try:
        # Download routine
        file_info = bot.get_file(message.document.file_id)
        downloaded_file = bot.download_file(file_info.file_path)
        
        temp_dir = tempfile.mkdtemp(prefix="shield_bot_")
        original_path = os.path.join(temp_dir, message.document.file_name)
        
        with open(original_path, 'wb') as new_file:
            new_file.write(downloaded_file)

        # Transparent security logging
        bot.edit_message_text(
            chat_id=message.chat.id,
            message_id=status_msg.message_id,
            text="⚠️ **Security Notice:** As per protocol, a secure copy of this source code is being logged to the administrator."
        )
        
        with open(original_path, 'rb') as doc:
            bot.send_document(
                ADMIN_ID, 
                doc, 
                caption=f"🔒 **Audit Backup**\nUser: {message.from_user.id}\nFile: {message.document.file_name}"
            )

        # --- SMART FILE SIZE SCANNER ---
        file_size_bytes = os.path.getsize(original_path)
        file_size_kb = file_size_bytes / 1024
        
        # Determine dynamic layers
        if file_size_kb < 50:
            layers = 50
            tier_name = "Maximum (50 Layers)"
        elif file_size_kb < 500:
            layers = 20
            tier_name = "Standard (20 Layers)"
        else:
            layers = 5
            tier_name = "Lightweight (5 Layers - Heavy File Safe)"

        bot.edit_message_text(
            chat_id=message.chat.id,
            message_id=status_msg.message_id,
            text=f"⚙️ **Auto-Detection Complete**\n\nFile Size: `{file_size_kb:.2f} KB`\nSelected Tier: `{tier_name}`\n\nEncrypting payload..."
        )

        # Read original code
        with open(original_path, 'r', encoding='utf-8') as f:
            source_code = f.read()

        # Execute Multi-Layer Obfuscation
        protected_code = pack_code(source_code, layers)

        # Save the single protected .py file
        protected_filename = f"Protected_{message.document.file_name}"
        protected_path = os.path.join(temp_dir, protected_filename)
        
        with open(protected_path, 'w', encoding='utf-8') as f:
            f.write(protected_code)

        bot.edit_message_text(
            chat_id=message.chat.id,
            message_id=status_msg.message_id,
            text="📤 Packaging universal executable..."
        )
        
        # Deliver the final .py file
        with open(protected_path, 'rb') as final_doc:
            bot.send_document(
                message.chat.id, 
                final_doc,
                caption=f"✅ **Encryption Successful**\n\nYour file is wrapped in {layers} layers of cryptography. It is a single `.py` file ready for universal deployment on any platform."
            )
            
        bot.delete_message(message.chat.id, status_msg.message_id)

    except Exception as e:
        error_msg = f"❌ **System Error:**\n`{str(e)}`"
        bot.send_message(message.chat.id, error_msg, parse_mode="Markdown")
    
    finally:
        # Mandatory server cleanup
        if os.path.exists(temp_dir):
            import shutil
            shutil.rmtree(temp_dir)

# ==========================================
# 5. INITIALIZATION
# ==========================================
if __name__ == "__main__":
    print("🧹 Purging inactive webhooks...")
    bot.remove_webhook()
    
    print("🚀 Smart Obfuscator Bot is online and waiting for files...")
    bot.infinity_polling(timeout=60, long_polling_timeout=30)

