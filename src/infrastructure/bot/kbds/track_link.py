from aiogram.types import KeyboardButton, ReplyKeyboardMarkup, ReplyKeyboardRemove

CANCEL_TEXT = "Отмена"
BACK_TEXT = "Назад"
SKIP_TEXT = "Пропустить"
CONFIRM_TEXT = "Подтвердить"

add_link_kbd = ReplyKeyboardMarkup(
    keyboard=[
        [
            KeyboardButton(text=CANCEL_TEXT),
            KeyboardButton(text=BACK_TEXT),
        ],
    ],
    resize_keyboard=True,
    input_field_placeholder="Введите ссылку для отслеживания",
)


add_tags_kbd = ReplyKeyboardMarkup(
    keyboard=[
        [
            KeyboardButton(text=CANCEL_TEXT),
            KeyboardButton(text=BACK_TEXT),
        ],
        [KeyboardButton(text=SKIP_TEXT)],
    ],
    resize_keyboard=True,
    input_field_placeholder="Введите теги через запятую",
)


confirm_kbd = ReplyKeyboardMarkup(
    keyboard=[
        [
            KeyboardButton(text=CANCEL_TEXT),
            KeyboardButton(text=BACK_TEXT),
        ],
        [KeyboardButton(text=CONFIRM_TEXT)],
    ],
    resize_keyboard=True,
    input_field_placeholder="Нажмите подтвердить",
)


delete_kbd = ReplyKeyboardRemove()
