"""PDF-only prose policy and bounded, value-free rejection diagnostics."""
import re
from .common import Failure
from .privacy_patterns import matches, strings
from .pdf_policy import POLICY

CATEGORIES = {'email_pattern', 'telephone_or_identifier', 'contact_credit_keyword'}
LOCATIONS = {'pdf_page', 'document_metadata', 'page_label', 'filename', 'question',
             'answer_point', 'review_fields', 'other_input'}
FIELDS = {'Title', 'Author', 'Subject', 'Keywords', 'Creator', 'Producer',
          'CreationDate', 'ModDate', 'Trapped', 'Order', 'Other'}
MAX_ITEMS = 12
MAX_COUNT = 99

# Preserve the existing standalone, year-prefixed PLAN-ID header exception.
_PLAN_HEADER = re.compile(
    r'^[ \t]*PLAN-ID[ \t]*:[ \t]*(?P<identifier>(?:19|20)[0-9]{6})'
    r'(?=[ \t]*(?:\r?$|SAKSNUMMER[ \t]*:))', re.I | re.M)


class PrivacyPatternFailure(Failure):
    def __init__(self, diagnostics):
        super().__init__('privacy_pattern_flagged')
        self.diagnostics = safe_diagnostics(diagnostics)


def safe_diagnostics(value):
    """Whitelist even internally supplied data at each public boundary."""
    if not isinstance(value, dict) or value.get('version') != 1:
        return None
    raw = value.get('items')
    if not isinstance(raw, list):
        return None
    items = []
    truncated = value.get('truncated') is True or len(raw) > MAX_ITEMS
    for row in raw[:MAX_ITEMS]:
        if not isinstance(row, dict):continue
        category, location, count = row.get('category'), row.get('location'), row.get('count')
        if (not isinstance(category,str) or category not in CATEGORIES or not isinstance(location,str)
                or location not in LOCATIONS or type(count) is not int or count < 1):continue
        item = {'category': category, 'location': location, 'count': min(count, MAX_COUNT)}
        if count > MAX_COUNT:truncated = True
        if location in ('pdf_page', 'page_label'):
            page = row.get('page')
            if type(page) is not int or not 1 <= page <= POLICY['max_pages']:continue
            item['page'] = page
        if location == 'document_metadata':
            field = row.get('field')
            item['field'] = field if isinstance(field, str) and field in FIELDS else 'Other'
        items.append(item)
    return {'version': 1, 'items': items, 'truncated': truncated} if items else None


class Check:
    def __init__(self):self.items = {};self.truncated = False

    def scan(self, value, location, *, prose=False, page=None, field=None):
        for text in strings(value):
            for category in matches(text, pdf_prose=prose):
                key = (category, location, page, field)
                if key not in self.items:
                    if len(self.items) >= MAX_ITEMS:
                        self.truncated = True
                        continue
                    self.items[key] = 0
                if self.items[key] < MAX_COUNT:self.items[key] += 1
                else:self.truncated = True

    def finish(self):
        if self.items:
            rows = [{'category': c, 'location': l, 'count': n,
                     **({'page': p} if p is not None else {}),
                     **({'field': f} if f is not None else {})}
                    for (c,l,p,f),n in self.items.items()]
            raise PrivacyPatternFailure({'version': 1, 'items': rows, 'truncated': self.truncated})


def pdf_input_backstop(value, location='other_input'):
    check = Check();check.scan(value, location);check.finish()


def pdf_prose_backstop(value, location='other_input'):
    check = Check();check.scan(value, location, prose=True);check.finish()


def pdf_privacy_backstop(data):
    check = Check()
    for key, value in data['metadata'].items():
        # Metadata keys never enter the public payload unless recognised.
        if key == 'text_sha256':continue  # Same recursive generic policy.
        field = key[1:] if isinstance(key, str) and key.startswith('/') else key
        check.scan(value, 'document_metadata', field=field if field in FIELDS else 'Other')
    for page in data['pages']:
        number = page['number']
        check.scan(page['printed_label'], 'page_label', page=number)
        def header(match):
            return match.group(0)[:match.start('identifier')-match.start()] + 'x'*len(match.group('identifier'))
        check.scan(_PLAN_HEADER.sub(header, page['text']), 'pdf_page', prose=True, page=number)
    check.finish()
