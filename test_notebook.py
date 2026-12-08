import csv
import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from contact import Contact
from database import AddressBook
from export_csv import export_contacts
from search import select_contacts


class NotebookTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "test.sqlite3"
        self.book = AddressBook(self.path)
        self.addCleanup(self.book.db.close)
        self.first = Contact.from_fields(" Яна ", "+7 999 1234567", "", "Семья")
        self.key = self.book.save(self.first)
        self.second = Contact.from_fields("Анна", "", "a@example.org", "Работа")
        self.book.save(self.second)

    def test_legacy_contacts_survive_upgrade_and_restart(self):
        path = self.path.with_name("legacy.sqlite3")
        db = sqlite3.connect(path)
        db.execute("CREATE TABLE contacts (id INTEGER PRIMARY KEY, name TEXT, phone TEXT)")
        db.execute("INSERT INTO contacts VALUES (7, 'Ян', '00123')")
        db.commit()
        db.close()
        for _ in range(2):
            book = AddressBook(path)
            try:
                self.assertEqual(book.entries(), [(7, Contact("Ян", "00123", "", "Без категории"))])
            finally:
                book.db.close()

    def test_persistence(self):
        fresh = AddressBook(self.path)
        try:
            self.assertEqual(fresh.entries()[0], (self.key, self.first))
        finally:
            fresh.db.close()

    def test_edit(self):
        self.book.save(self.second, self.key)
        self.assertEqual(self.book.entries()[0], (self.key, self.second))

    def test_delete(self):
        self.book.delete(self.key)
        self.assertEqual([c for _, c in self.book.entries()], [self.second])

    def test_search(self):
        self.assertEqual(select_contacts(self.book.entries(), "яНА"),
                         [(self.key, self.first)])

    def test_filter(self):
        self.assertEqual(select_contacts(self.book.entries(), category="Семья"),
                         [(self.key, self.first)])

    def test_sort(self):
        self.assertEqual(select_contacts(self.book.entries())[0][1], self.second)
        self.assertEqual(select_contacts(self.book.entries(), reverse=True)[0][1],
                         self.first)

    def test_required_name(self):
        with self.assertRaises(ValueError):
            Contact.from_fields(" ", "12345", "", "")

    def test_required_channel(self):
        with self.assertRaises(ValueError):
            Contact.from_fields("А", "", "", "")

    def test_invalid_phone(self):
        with self.assertRaises(ValueError):
            Contact.from_fields("А", "ошибка", "", "")

    def test_invalid_email(self):
        with self.assertRaises(ValueError):
            Contact.from_fields("А", "", "a@", "")

    def test_export(self):
        path = self.path.with_suffix(".csv")
        export_contacts(path, select_contacts(self.book.entries(), "яна"))
        with path.open(encoding="utf-8-sig", newline="") as stream:
            rows = list(csv.reader(stream, delimiter=";"))
        self.assertEqual(rows[1:], [["Яна", "+7 999 1234567", "", "Семья"]])
