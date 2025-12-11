from __future__ import annotations

from collections import UserDict
from datetime import datetime, date, timedelta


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
    def _validate(value: str) -> bool:   # Перевірка: рівно 10 символів і всі цифри
        return len(value) == 10 and value.isdigit()


class Birthday(Field):
    def __init__(self, value):    # Приймаємо або рядок "DD.MM.YYYY", або date/datetime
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
                self.phones[i] = Phone(new_phone)  # тут відпрацює валідація
                break

    def find_phone(self, phone: str) -> Phone | None:
        for p in self.phones:
            if p.value == phone:
                return p
        return None

    def add_birthday(self, birthday: str):       # дозволяємо тільки один birthday;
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

    def get_upcoming_birthdays(self, days: int = 7) -> list[dict]:     # Повертає список словників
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
            except ValueError:    # кейс 29.02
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

        result.sort(key=lambda x: x["congratulation_date"])    # сортуємо по даті привітання
        return result


