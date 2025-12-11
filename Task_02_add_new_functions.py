from __future__ import annotations

from collections import UserDict
from datetime import datetime, date, timedelta
from functools import wraps


def input_error(func):    # Decorator
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except IndexError:
            return "Not enough arguments for this command."
        except KeyError:
            return "Contact not found."
        except ValueError as e:
            return str(e)
        except Exception:
            return "Something went wrong. Please try again."
    return wrapper


class Field:
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return str(self.value)


class Name(Field):
    pass


class Phone(Field):
    def __init__(self, value):
        value_str = str(value)
        if not self._validate(value_str):
            raise ValueError("Phone number must contain exactly 10 digits.")
        super().__init__(value_str)

    @staticmethod
    def _validate(value: str) -> bool:
        return len(value) == 10 and value.isdigit()


class Birthday(Field):
    def __init__(self, value):
        try:
            if isinstance(value, datetime):
                bday = value.date()
            elif isinstance(value, date):
                bday = value
            elif isinstance(value, str):
                bday = datetime.strptime(value, "%d.%m.%Y").date()
            else:
                raise ValueError
        except ValueError:
            raise ValueError("Invalid date format. Use DD.MM.YYYY")

        super().__init__(bday)

    def __str__(self):
        return self.value.strftime("%d.%m.%Y")


class Record:
    def __init__(self, name: str):
        self.name = Name(name)
        self.phones: list[Phone] = []
        self.birthday: Birthday | None = None

    def add_phone(self, phone: str):
        self.phones.append(Phone(phone))

    def remove_phone(self, phone: str):
        for p in self.phones:
            if p.value == phone:
                self.phones.remove(p)
                break

    def edit_phone(self, old_phone: str, new_phone: str):
        for i, p in enumerate(self.phones):
            if p.value == old_phone:
                self.phones[i] = Phone(new_phone)
                return
        raise ValueError("Old phone number not found.")

    def find_phone(self, phone: str) -> Phone | None:
        for p in self.phones:
            if p.value == phone:
                return p
        return None

    def add_birthday(self, birthday: str):
        self.birthday = Birthday(birthday)

    def __str__(self):
        phones_str = "; ".join(p.value for p in self.phones) if self.phones else "—"
        bday_str = str(self.birthday) if self.birthday else "—"
        return f"Contact name: {self.name.value}, phones: {phones_str}, birthday: {bday_str}"


class AddressBook(UserDict):
    def add_record(self, record: Record):
        self.data[record.name.value] = record

    def find(self, name: str) -> Record | None:
        return self.data.get(name)

    def delete(self, name: str):
        if name in self.data:
            del self.data[name]

    def get_upcoming_birthdays(self, days: int = 7) -> list[dict]:
        today = date.today()
        end_date = today + timedelta(days=days)

        result: list[dict] = []

        for record in self.data.values():
            if record.birthday is None:
                continue

            bday: date = record.birthday.value

            # наступний ДН
            try:
                next_bday = bday.replace(year=today.year)
            except ValueError:    # 29.02 -> 28.02
                next_bday = date(today.year, 2, 28)

            if next_bday < today:
                try:
                    next_bday = bday.replace(year=today.year + 1)
                except ValueError:
                    next_bday = date(today.year + 1, 2, 28)

            congrat_date = next_bday

            # перенос з вихідних на понеділок
            if congrat_date.weekday() == 5:      
                congrat_date += timedelta(days=2)
            elif congrat_date.weekday() == 6:    
                congrat_date += timedelta(days=1)

            if today <= congrat_date < end_date:
                result.append({
                    "name": record.name.value,
                    "congratulation_date": congrat_date.strftime("%Y.%m.%d")
                })

        result.sort(key=lambda x: x["congratulation_date"])
        return result


def parse_input(user_input: str):    # Parser
    parts = user_input.strip().split()
    if not parts:
        return "", []
    command = parts[0].lower()
    args = parts[1:]
    return command, args


@input_error
def add_contact(args, book: AddressBook):     # Handlers
    name, phone, *_ = args
    record = book.find(name)
    message = "Contact updated."
    if record is None:
        record = Record(name)
        book.add_record(record)
        message = "Contact added."
    record.add_phone(phone)
    return message


@input_error
def change_contact(args, book: AddressBook):
    name, old_phone, new_phone, *_ = args
    record = book.find(name)
    if record is None:
        raise KeyError
    record.edit_phone(old_phone, new_phone)
    return "Contact updated."


@input_error
def show_phone(args, book: AddressBook):
    name, *_ = args
    record = book.find(name)
    if record is None:
        raise KeyError
    if not record.phones:
        return "No phones for this contact."
    return "; ".join(p.value for p in record.phones)


@input_error
def show_all(book: AddressBook):
    if not book.data:
        return "Address book is empty."
    return "\n".join(str(record) for record in book.data.values())


@input_error
def add_birthday(args, book: AddressBook):
    name, bday, *_ = args
    record = book.find(name)
    if record is None:
        raise KeyError
    record.add_birthday(bday)    # валідація формату DD.MM.YYYY
    return "Birthday added."


@input_error
def show_birthday(args, book: AddressBook):
    name, *_ = args
    record = book.find(name)
    if record is None:
        raise KeyError
    if record.birthday is None:
        return "Birthday not set for this contact."
    return str(record.birthday)      # "DD.MM.YYYY"


@input_error
def birthdays(args, book: AddressBook):
    upcoming = book.get_upcoming_birthdays(days=7)
    if not upcoming:
        return "No upcoming birthdays in the next 7 days."

    # згрупуємо по даті, щоб було зручно читати
    grouped: dict[str, list[str]] = {}
    for item in upcoming:
        grouped.setdefault(item["congratulation_date"], []).append(item["name"])

    lines = []
    for d in sorted(grouped.keys()):
        lines.append(f"{d}: {', '.join(grouped[d])}")
    return "\n".join(lines)


def main():      # Main
    book = AddressBook()
    print("Welcome to the assistant bot!")
    while True:
        user_input = input("Enter a command: ")
        command, args = parse_input(user_input)

        if command in ["close", "exit"]:
            print("Good bye!")
            break

        elif command == "hello":
            print("How can I help you?")

        elif command == "add":
            print(add_contact(args, book))

        elif command == "change":
            print(change_contact(args, book))

        elif command == "phone":
            print(show_phone(args, book))

        elif command == "all":
            print(show_all(book))

        elif command == "add-birthday":
            print(add_birthday(args, book))

        elif command == "show-birthday":
            print(show_birthday(args, book))

        elif command == "birthdays":
            print(birthdays(args, book))

        else:
            print("Invalid command.")


if __name__ == "__main__":
    main()
