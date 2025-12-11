if __name__ == "__main__":    # Як у прикладі
    book = AddressBook()

    john = Record("John")
    john.add_phone("0123456789")
    john.add_birthday("15.12.1990")

    anna = Record("Anna")
    anna.add_phone("0987654321")
    anna.add_birthday("16.12.1988")

    book.add_record(john)
    book.add_record(anna)

    print(book.get_upcoming_birthdays())
