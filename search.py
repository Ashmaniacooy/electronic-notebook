def select_contacts(entries, query="", category="", reverse=False):
    needle = query.strip().casefold()
    result = []
    for key, contact in entries:
        fields = (contact.name, contact.phone, contact.email, contact.category)
        if category and contact.category != category:
            continue
        if any(needle in field.casefold() for field in fields):
            result.append((key, contact))
    return sorted(result, key=lambda row: row[1].name.casefold(),
                  reverse=reverse)
