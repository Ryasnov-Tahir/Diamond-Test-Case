"""Скрипт отправки сообщения в чат."""

import os
import time
from dotenv import load_dotenv
import requests
from requests.exceptions import RequestException, Timeout

load_dotenv()

bot_token = os.getenv("BOT_TOKEN")
chat_id = os.getenv("CHAT_ID")


def send_message(message: str) -> None:
    """
    Отправляет текстовое сообщение в чат через API.

    :param message: Сообщение для отправки.
    :raises requests.exceptions.RequestException: Ошибка отправки.
    :raises requests.exceptions.Timeout: Если запрос превысил таймаут.
    :return: None
    """
    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    try:
        request = requests.post(
            url,
            data={"chat_id": chat_id, "text": message},
            timeout=10
        )
        request.raise_for_status()
        print("Сообщение отправлено")
    except Timeout:
        print("Ошибка: запрос к Telegram превысил таймаут")
    except RequestException as error:
        print("Ошибка при отправке сообщения:", error)
        raise


def send_long_message(text: str, chunk_size=4000) -> None:
    """
    Отправляет длинное сообщение, разбивая его на части.

    Использует функцию send_message для отправки каждой части и делает паузу
    между отправками, чтобы избежать ограничения по частоте запросов Telegram.

    :param text: Полное сообщение для отправки.
    :param chunk_size: Размер одной части сообщения.
    :type chunk_size: int, optional
    :return: None
    """
    for i_part in range(0, len(text), chunk_size):
        send_message(text[i_part: i_part + chunk_size])
        time.sleep(0.5)


def send_message_with_retry(text: str, retries=3) -> None:
    """
    Отправляет сообщение в Telegram с повторными попытками в случае ошибки.

    Использует функцию send_long_message для отправки сообщения.
    При RequestException повторяет отправку с задержкой.

    :param text: Сообщение для отправки.
    :param retries: Количество попыток отправки в случае ошибки.
    :type retries: int, optional
    :return: None
    """
    for attempt in range(1, retries + 1):
        try:
            send_long_message(text)
            break
        except RequestException:
            wait_time = 2 ** attempt
            print(f"Попытка {attempt} не удалась, жду {wait_time} сек...")
            time.sleep(2**attempt)


if __name__ == "__main__":
    with open("message.txt", encoding="utf-8") as message_file:
        text = message_file.read()
    send_message_with_retry(text)
