from app.core.utils import check_email


def test_check_email_for_valid_email():
    email = "brigante2004@yandex.ru"
    assert check_email(email)


def test_check_email_for_invalid_email():
    email = "brigante2004yandex.ru"
    assert check_email(email) is None
