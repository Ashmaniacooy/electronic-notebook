import sqlite3

from contact import Contact


class AddressBook:
    def __init__(self, path):
        self.db = sqlite3.connect(path)
        self.db.execute("PRAGMA foreign_keys = ON")
        try:
            self.initialize()
        except sqlite3.Error:
            self.db.close()
            raise

    def initialize(self):
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            columns = {row[1] for row in self.db.execute("PRAGMA table_info(contacts)")}
            legacy = columns == {"id", "name", "phone"}
            if legacy:
                self.db.execute("ALTER TABLE contacts RENAME TO contacts_legacy")
            self.db.execute("""CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY, title TEXT NOT NULL UNIQUE)""")
            self.db.execute("""CREATE TABLE IF NOT EXISTS contacts (
                id INTEGER PRIMARY KEY, name TEXT NOT NULL, phone TEXT NOT NULL,
                email TEXT NOT NULL, category_id INTEGER NOT NULL
                REFERENCES categories(id))""")
            if legacy:
                self.db.execute("INSERT OR IGNORE INTO categories(title) VALUES ('Без категории')")
                self.db.execute("""INSERT INTO contacts(id,name,phone,email,category_id)
                    SELECT id,name,phone,'',(SELECT id FROM categories WHERE title='Без категории')
                    FROM contacts_legacy""")
                self.db.execute("DROP TABLE contacts_legacy")

    def save(self, data, contact_id=None):
        with self.db:
            self.db.execute("INSERT OR IGNORE INTO categories(title) VALUES (?)",
                            (data.category,))
            category_id, = self.db.execute(
                "SELECT id FROM categories WHERE title=?", (data.category,)
            ).fetchone()
            fields = (data.name, data.phone, data.email, category_id)
            if contact_id is None:
                return self.db.execute(
                    "INSERT INTO contacts(name,phone,email,category_id) "
                    "VALUES (?,?,?,?)", fields).lastrowid
            cursor = self.db.execute(
                "UPDATE contacts SET name=?,phone=?,email=?,category_id=? "
                "WHERE id=?", (*fields, contact_id))
            if not cursor.rowcount:
                raise ValueError("Контакт уже удалён.")
            return contact_id

    def delete(self, contact_id):
        with self.db:
            self.db.execute("DELETE FROM contacts WHERE id=?", (contact_id,))

    def entries(self):
        rows = self.db.execute(
            "SELECT c.id,c.name,c.phone,c.email,g.title FROM contacts c "
            "JOIN categories g ON c.category_id=g.id ORDER BY c.id")
        return [(key, Contact(*values)) for key, *values in rows]
