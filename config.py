# Конфигурация бота

# Токен бота Discord (получить на https://discord.com/developers/applications)
BOT_TOKEN = "ВАШ_ТОКЕН_ЗДЕСЬ"

# Настройки принтера
PRINTER_NAME = "Microsoft Print to PDF"  # Пример для Windows

# Настройки разрешений (оставить пустыми для всех)
ALLOWED_CHANNELS = [
    # 123456789012345678,  # ID канала 1
    # 987654321098765432,  # ID канала 2
]

ALLOWED_USERS = [
    # 123456789012345678,  # ID пользователя 1
    # 987654321098765432,  # ID пользователя 2
]

# Дополнительные настройки
MAX_FILE_SIZE = 25 * 1024 * 1024  # 25 MB максимум
DELETE_AFTER_PRINT = True  # Удалять файлы после печати
