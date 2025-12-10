"""Скрипт проверки email-адресов."""

import argparse
from dns.resolver import Resolver, NXDOMAIN, NoAnswer
from dns.exception import Timeout
from email.utils import parseaddr
from concurrent.futures import ThreadPoolExecutor, as_completed


resolver = Resolver()
resolver.timeout = 3
resolver.lifetime = 5
domain_cache = {}


def extract_domain(email: str) -> str | None:
    """
    Извлекает домен из email-адреса.

    :param email: Email-адрес.
    :return: Доменная часть email или None.
    """
    name, addr = parseaddr(email)
    if "@" not in addr:
        return None
    domain = addr.split("@")[-1].strip()
    if not domain:
        return None
    return domain


def _has_valid_mx(domain: str) -> bool:
    """
    Проверяет, есть ли валидные MX-записи у домена.

    :param domain: Домен для проверки.
    :return: True, если есть хотя бы одна валидная MX-запись, иначе False.
    """
    try:
        answers = resolver.resolve(domain, "MX")
        for i_answer in answers:
            if i_answer.exchange.to_text() != ".":
                return True
        return False
    except (NXDOMAIN, NoAnswer, Timeout, Exception):
        return False


def check_domain(domain: str) -> str:
    """
    Проверяет наличие MX-записей для домена и возвращает статус.

    :param domain: Домен для проверки.
    :return: Статус домена.
    """
    if domain in domain_cache:
        return domain_cache.get(domain)

    try:
        resolver.resolve(domain, "A")
        if _has_valid_mx(domain):
            status = "домен валиден"
        else:
            status = "MX-записи отсутствуют или некорректны"
    except NXDOMAIN:
        status = "домен отсутствует"
    except (NoAnswer, Timeout, Exception):
        status = "MX-записи отсутствуют или некорректны"

    domain_cache[domain] = status
    return status


def check_email(email: str) -> str:
    """
    Проверяет email-адрес, определяя статус его домена.

    :param email: Email-адрес для проверки.
    :return: Строка с email и статусом домена.
    """
    domain = extract_domain(email)
    if domain is None:
        return f"{email}: домен отсутствует"
    status = check_domain(domain)
    return f"{email}: {status}"


def main(emails: list) -> None:
    """
    Проверяет email-адреса и выводит результаты проверки.

    :param emails: Список email-адресов для проверки.
    :type emails: List[str]
    :return: None.
    """
    results_list = []
    with ThreadPoolExecutor(max_workers=10) as executor:
        futures = {}
        for i_email in emails:
            future = executor.submit(check_email, i_email)
            futures[future] = i_email
        for i_future in as_completed(futures):
            results_list.append(i_future.result())

    print("\nРезультаты проверки:\n")
    for i_result in results_list:
        print(i_result)


if __name__ == "__main__":

    parser = argparse.ArgumentParser(description="Проверка email-доменов")
    parser.add_argument(
        "emails",
        nargs="+",
        help="Список email-адресов для проверки через пробел"
    )
    args = parser.parse_args()

    main(emails=args.emails)

