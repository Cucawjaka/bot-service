import structlog
from aiogram import F, Router
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message, ReplyKeyboardMarkup
from dishka.integrations.aiogram import FromDishka

import infrastructure.bot.kbds.track_link as kbds
from application.dto.link import LinkDTO
from application.dto.request_context import RequestContextDTO
from application.services.validate_link import ValidateLinkServise
from application.use_cases.track_link import TrackLinkUseCase
from errors.application import (
    LinkIsAlreadyTrackedError,
    LinkIsIncorrectError,
    LinkIsNotSupportedError,
)

logger = structlog.getLogger(__name__)


links_track_router: Router = Router()


class TrackLinkStates(StatesGroup):
    """Класс для описания возможных состояний при добавлении ссылки."""

    waiting_for_link = State()
    waiting_for_tags = State()
    waiting_for_confirmation = State()

    @staticmethod
    def get_previous_state(current_state: str | None) -> State | None:
        """Метод для получения предыдущего состояния.

        Returns
            State | None: предыдущее состояние или None, если его нет

        """
        match current_state:
            case TrackLinkStates.waiting_for_link.state:
                return None
            case TrackLinkStates.waiting_for_tags.state:
                return TrackLinkStates.waiting_for_link
            case TrackLinkStates.waiting_for_confirmation.state:
                return TrackLinkStates.waiting_for_tags
            case _:
                return None


STATE_TO_MESSAGE_MAP: dict[str | None, str] = {
    TrackLinkStates.waiting_for_link.state: (
        "Отправьте ссылку для отслеживания, "
        "поддерживаются сайты github.com и stackoverflow.com"
    ),
    TrackLinkStates.waiting_for_tags.state: (
        "Введите теги для ссылки через запятую или нажмите 'Пропустить'"
    ),
    TrackLinkStates.waiting_for_confirmation.state: (
        "Подтвердите действие, нажав 'Подтвердить' или отмените с помощью 'Отмена'"
    ),
}

STATE_TO_KBD_MAP: dict[str | None, ReplyKeyboardMarkup] = {
    TrackLinkStates.waiting_for_link.state: kbds.add_link_kbd,
    TrackLinkStates.waiting_for_tags.state: kbds.add_tags_kbd,
    TrackLinkStates.waiting_for_confirmation.state: kbds.confirm_kbd,
}


@links_track_router.message(StateFilter(None), Command("track"))
async def command_track_handler(message: Message, state: FSMContext) -> None:
    """Хэндлер для обработки команды /track.

    Args:
        message (Message): сообщение от пользователя
        state (FSMContext): контекст FSM

    """
    logger.info(
        "Комадна /track получена", command=message.text, chat_id=message.chat.id
    )

    await message.answer(
        STATE_TO_MESSAGE_MAP[TrackLinkStates.waiting_for_link.state],
        reply_markup=STATE_TO_KBD_MAP[TrackLinkStates.waiting_for_link.state],
    )
    await state.set_state(TrackLinkStates.waiting_for_link)


@links_track_router.message(StateFilter("*"), F.text == kbds.CANCEL_TEXT)
@links_track_router.message(StateFilter("*"), Command("cancel"))
async def command_cancel_handler(message: Message, state: FSMContext) -> None:
    """Хэндлер для отмены добавления ссылки.

    Args:
        message (Message): сообщение от пользователя
        state (FSMContext): контекст FSM

    """
    logger.info(
        "Комадна /cancel получена", command=message.text, chat_id=message.chat.id
    )

    if await state.get_state():
        await state.clear()
        await message.answer("Действие отменено", reply_markup=kbds.delete_kbd)
        return

    await message.answer(
        "Нет активного действия для отмены", reply_markup=kbds.delete_kbd
    )


@links_track_router.message(StateFilter("*"), F.text == kbds.BACK_TEXT)
@links_track_router.message(StateFilter("*"), Command("back"))
async def command_back_handler(message: Message, state: FSMContext) -> None:
    """Хэндлер для возвращания назад в FSM.

    Args:
        message (Message): сообщение от пользователя
        state (FSMContext): контекст FSM

    """
    logger.info("Комадна /back получена", command=message.text, chat_id=message.chat.id)

    current_state = await state.get_state()
    if previous_state := TrackLinkStates.get_previous_state(current_state):
        await state.set_state(previous_state)
        await message.answer(
            "Вы вернулись к предыдущему шагу", reply_markup=kbds.delete_kbd
        )
        await message.answer(
            STATE_TO_MESSAGE_MAP[previous_state.state],
            reply_markup=STATE_TO_KBD_MAP[previous_state.state],
        )
        return
    await message.answer(
        "Предыдущего шага нет, используйте /cancel для выхода "
        "или введите ссылку для отслеживания",
        reply_markup=kbds.add_link_kbd,
    )


@links_track_router.message(
    StateFilter(TrackLinkStates.waiting_for_link, TrackLinkStates.waiting_for_tags),
    F.text,
    F.text.startswith("/"),
)
async def unknown_command_during_track_handler(
    message: Message, state: FSMContext
) -> None:
    """Хэндлер для отмены добавления ссылки.

    Срабатывает при вводе любой команды кроме /cancel или /back

    Args:
        message (Message): сообщение от пользователя
        state (FSMContext): контекст FSM

    """
    logger.info(
        f"Сообщение '{message.text}' получено",
        command=message.text,
        chat_id=message.chat.id,
    )

    await state.clear()
    await message.answer(
        "Действие отменено из-за ввода другой команды", reply_markup=kbds.delete_kbd
    )


@links_track_router.message(StateFilter(TrackLinkStates.waiting_for_link), F.text)
async def on_link_input(
    message: Message,
    state: FSMContext,
    validate_link_service: FromDishka[ValidateLinkServise],
) -> None:
    """Хэндлер для получения ссылки от пользователя.

    Args:
        message (Message): сообщение от пользователя
        state (FSMContext): контекст FSM
        validate_link_service (ValidateLinkServise): сервис для валидации ссылки

    """
    logger.info(
        "Получена ссылка от пользователя", chat_id=message.chat.id, link=message.text
    )

    if not validate_link_service.is_valid(link=message.text):
        await message.answer(
            "Ссылка некорректна, попробуйте снова или используйте /cancel для отмены",
            reply_markup=kbds.add_link_kbd,
        )
        return

    await state.update_data(link=message.text)
    await message.answer(
        STATE_TO_MESSAGE_MAP[TrackLinkStates.waiting_for_tags.state],
        reply_markup=STATE_TO_KBD_MAP[TrackLinkStates.waiting_for_tags.state],
    )
    await state.set_state(TrackLinkStates.waiting_for_tags)


@links_track_router.message(StateFilter(TrackLinkStates.waiting_for_tags), F.text)
async def on_tags_input(message: Message, state: FSMContext) -> None:
    """Хэндлер для получения тегов от пользователя.

    Args:
        message (Message): сообщение от пользователя
        state (FSMContext): контекст FSM

    """
    logger.info(
        "Получены теги от пользователя", tags=message.text, chat_id=message.chat.id
    )

    tags: list[str] = []
    if message.text != kbds.SKIP_TEXT:
        tags = [tag.strip() for tag in message.text.split(",")] if message.text else []
    await state.update_data(tags=tags)

    data = await state.get_data()
    link = data.get("link")
    await message.answer(
        f"Вы добавляете ссылку: {link}\nТеги: "
        f"{', '.join(tags) if tags else 'отсутствуют'}"
        f"\n{STATE_TO_MESSAGE_MAP[TrackLinkStates.waiting_for_confirmation.state]}",
        reply_markup=STATE_TO_KBD_MAP[TrackLinkStates.waiting_for_confirmation.state],
    )
    await state.set_state(TrackLinkStates.waiting_for_confirmation)


@links_track_router.message(
    StateFilter(TrackLinkStates.waiting_for_confirmation),
    Command("confirm"),
)
@links_track_router.message(
    StateFilter(TrackLinkStates.waiting_for_confirmation),
    F.text == kbds.CONFIRM_TEXT,
)
async def command_confirm_handler(
    message: Message,
    state: FSMContext,
    use_case: FromDishka[TrackLinkUseCase],
    trace_id: str,
) -> None:
    """Хэндлер для подтверждения правильности добавленной информации.

    Args:
        message (Message): сообщение от пользователя
        state (FSMContext): контекст FSM
        use_case (TrackLinkUseCase): use case для добавления ссылки для отслеживания
        trace_id (str): идентификатор запроса

    """
    logger.info(
        "Команда /confirm получена", command=message.text, chat_id=message.chat.id
    )
    added_link_data = await state.get_data()
    await state.clear()

    try:
        await use_case.execute(
            LinkDTO(
                chat_id=message.chat.id,
                link=added_link_data["link"],
                tags=added_link_data["tags"],
                filters=[],
            ),
            context=RequestContextDTO(trace_id=trace_id),
        )

    except LinkIsAlreadyTrackedError:
        await message.answer("Ссылка уже отслеживается", reply_markup=kbds.delete_kbd)
        return
    except LinkIsNotSupportedError:
        await message.answer(
            "Ссылка не поддерживается для отслеживания", reply_markup=kbds.delete_kbd
        )
        return
    except LinkIsIncorrectError:
        await message.answer("Ссылка некорректна", reply_markup=kbds.delete_kbd)
        return
    except Exception as e:
        logger.exception(
            "Ошибка при добавлении ссылки", error=str(e), chat_id=message.chat.id
        )
        await message.answer(
            "Ошибка при добавлении ссылки", reply_markup=kbds.delete_kbd
        )
        return

    await message.answer("Ссылка успешно добавлена", reply_markup=kbds.delete_kbd)
