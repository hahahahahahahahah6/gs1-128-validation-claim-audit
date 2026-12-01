import contextlib
import datetime
import io
import json
import re
import subprocess
import sys
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

from gs1_128_validation_claim_audit.audit import audit, claims, evidence, main, prose
from gs1_128_validation_claim_audit.phrases import GS1128BARCODEVALIDATION as YES, NOGS1128BARCODEVALIDATION as NO, GENERIC_NAMES, README_PROSE_BAN

FULL = '(01)09521101530001(3103)000200(15)070101'
CANON = '0109521101530001150701013103000200'
GOOD = '(01)09521101530001'

# Route forms the audit must treat as production evidence (spec Behaviour).
ROUTE_FORMS = (
    'from stdnum.gs1_128 import validate\nvalidate(x)',
    'from stdnum.gs1_128 import validate as v\nv(x)',
    'from stdnum.gs1_128 import is_valid\nis_valid(x)',
    'from stdnum.gs1_128 import is_valid as iv\niv(x)',
    'import stdnum.gs1_128 as g\ng.validate(x)',
    'import stdnum.gs1_128 as g\ng.is_valid(x)',
    'import stdnum.gs1_128\nstdnum.gs1_128.validate(x)',
    'import stdnum.gs1_128\nstdnum.gs1_128.is_valid(x)',
    'from stdnum import gs1_128\ngs1_128.validate(x)',
    'from stdnum import gs1_128 as g\ng.validate(x)',
    'from stdnum import gs1_128 as g\ng.is_valid(x)',
    'from stdnum import gs1_128\ngs1_128.is_valid(x)',
    'import stdnum\nimport stdnum.gs1_128\nstdnum.gs1_128.validate(x)',
    'import stdnum\nimport stdnum.gs1_128\nstdnum.gs1_128.is_valid(x)',
    'from stdnum.gs1_128 import validate\nx = validate(x)',
    'from stdnum import gs1_128\nresult = gs1_128.is_valid(x)',
    'from stdnum.gs1_128 import validate\nfrom stdnum import gs1_128\ngs1_128.validate(x)',
    'import stdnum.gs1_128\nfrom stdnum import gs1_128\ngs1_128.validate(x)',
)

# Look-alike forms that are NOT evidence (bare, shadowed, star, import-only).
NOT_ROUTE_FORMS = (
    'validate(x)', 'is_valid(x)', 'x.validate(x)', 'obj.is_valid(x)',
    'unknown.validate(x)',
    'import stdnum\nstdnum.gs1_128.validate(x)',
    'import stdnum.ean\nstdnum.gs1_128.validate(x)',
    'from stdnum import ean\nean.gs1_128.validate(x)',
    'import stdnum\nstdnum.gs1_128.is_valid(x)',
    'import stdnum.ean\nstdnum.gs1_128.is_valid(x)',
    'from stdnum import ean\nean.gs1_128.is_valid(x)',
    'gs1_128.validate(x)', 'gs1_128.validate',
    'from stdnum.gs1_128 import validate\ndef validate(x): pass\nvalidate(x)',
    'from stdnum.gs1_128 import validate\nclass validate: pass\nvalidate(x)',
    'from stdnum.gs1_128 import validate\nvalidate = x\nvalidate(v)',
    'from stdnum.gs1_128 import validate\nvalidate: str = x\nvalidate(v)',
    'from stdnum.gs1_128 import validate\nwith x as validate: pass\nvalidate(v)',
    'from stdnum.gs1_128 import validate\nasync with x as validate: pass\nvalidate(v)',
    'from stdnum import gs1_128\ngs1_128 = 2\ngs1_128.validate(x)',
    'from stdnum import gs1_128\ndef gs1_128(): pass\ngs1_128.validate(x)',
    'from stdnum import gs1_128\nwith x as gs1_128: pass\ngs1_128.validate(x)',
    'from stdnum import gs1_128\nasync with x as gs1_128: pass\ngs1_128.validate(x)',
    'from stdnum.gs1_128 import *\nvalidate(x)',
    'import stdnum.gs1_128',
    'from stdnum.gs1_128 import validate',
    'from stdnum.gs1_128 import validate\nvalidate',
)

# Further NOT-evidence snippets: comments, string literals, bare names,
# invalid syntax, unrelated calls, and sibling-module name lists.
NOT_EVIDENCE_SNIPPETS = (
    '# x.validate_gs1_128_barcode(v)',
    '"x.validate_gs1_128_barcode(v)"',
    '"from stdnum.gs1_128 import validate"',
    'validate is_valid compact clean encode info',
    'validate is_valid',
    'compact clean encode info',
    'validate is_valid calc_check_digit',
    'validate is_valid calc_check_digit compact clean',
    'validate is_valid from_natid',
    'validate is_valid calc_check_digit to_isin',
    'validate is_valid _calc_check_digits compact format',
    'validate is_valid calc_check_digits compact format',
    'validate is_valid calc_check_digit compact get_birth_date get_gender',
    'validate is_valid checksum compact format',
    'validate is_valid calc_check_digit compact clean get_birth_date get_gender',
    'validate is_valid calc_check_digit format compact',
    'compact clean calc_check_digit validate is_valid',
    'compact ein atin format guess_type is_valid validate',
    'clean compact format get_campus is_valid validate',
    'is_pmid is_viaf is_gnd is_isbn is_isbn10 is_handle is_rfc3987_iri is_rfc3987_ipath_absolute is_email is_url is_urn is_lsid',
    'is_pmid is_viaf is_gnd is_isbn is_isbn10 is_handle is_rfc3987_iri is_rfc3987_ipath_absolute is_email is_url is_urn is_lsid is_ror',
    'match search fullmatch',
    'gs1_128(x)',
    'def validate_gs1_128_barcode(x): pass\nvalidate_gs1_128_barcode(x)',
    'validate_gs1_128(v)',
    'len(x) == 34',
    'len(x) == 14',
    'x.isdigit()',
    'x.isalpha()',
    'len(x) == 34 and x.isdigit()',
    '"(01)" in x',
    'x.startswith("(01)")',
    'lookup(x)',
    'generate(x)',
    'import subprocess\nsubprocess.run([])',
    'def broken(:',
    'from example import ',
    ' as v\nv(x)',
    'from package import ',
    'obj.',
    '(x)',
    'x.validate_gs1_128_barcode',
    'a tool that',
    'the phrase',
    'gs1 128 barcode',
    'gs1_128',
    'gs1 128',
    'ean 128',
    'check digit',
    'application identifier',
)

# Names with an exact YES-phrase counterpart that are NOT generic names.
REVERSE_GAP = (
    'gs1_128_barcode_validations', 'checks_gs1_128_barcode', 'checking_gs1_128_barcode',
    'verifies_gs1_128_barcode', 'verifying_gs1_128_barcode', 'gs1_128_barcode_is_invalid',
    'valid_gs1_128_barcode', 'invalid_gs1_128_barcode', 'gs1_128_barcode_length_validation',
    'gs1_128_barcode_character_validation', 'is_gs1_128_barcode_valid',
    'gs1_128_barcode_validation_library', 'gs1_128_barcode_validation_function',
    'gs1_128_barcode_validation_tool', 'gs1_128_barcode_digit_validation',
    'gs1_128_validator', 'ean_128_barcode_validator', 'validate_ucc_128_barcode',
    'ucc_128_barcode_validation', 'gs1_128_validation_service', 'gs1_128_barcode_format_check',
    'check_gs1_128_barcode_format', 'gs1_128_barcode_check_digit_check',
    'gs1_128_code_validation', 'validate_gs1_128_string',
    'gs1_128_application_identifier_validation',
)

# Live validate vectors: (input, canonical string validate() returns).
VALID_VECTORS = (
    (FULL, CANON),
    ('0109521101530001150701013103000200', CANON),
    ('(01)09521101530001(15)070101', '010952110153000115070101'),
    ('(01)09521101530001(10)ABC123(15)070101', '010952110153000110ABC12315070101'),
    ('(00)123456789012345678', '00123456789012345678'),
    ('(00)123456789012345679', '00123456789012345679'),
    (GOOD, '0109521101530001'),
    ('(01)09521100', '0109521100'),
    ('(01)095211015301', '01095211015301'),
    ('(01)0952110153001', '010952110153001'),
    ('(02)09521101530001', '0209521101530001'),
    ('(8007)GB29NWBK60161331926819', '8007GB29NWBK60161331926819'),
    ('(8007)DE89370400440532013000', '8007DE89370400440532013000'),
    ('(17)181119(01)38425876095074(37)1', '013842587609507417181119371'),
    ('(15)070101(01)09521101530001', '010952110153000115070101'),
    ('(01)09521101530001(01)09521101530001', '0109521101530001'),
    ('(15)070101(15)070102', '15070102'),
    ('(01)09521101530001(3103)000200', '01095211015300013103000200'),
    ('(01)09521101530001(3103)00020', '01095211015300013103000020'),
    ('(01)09521101530001(10)', '010952110153000110'),
    ('(01)09521101530001(99)ABC', '010952110153000199ABC'),
    ('(98)12345', '9812345'),
    ('  (01)09521101530001(15)070101  ', '010952110153000115070101'),
    ('(01)09521101530001(10)abc123', '010952110153000110abc123'),
    ('', ''),
    ('(01)09521101530001(37)1', '0109521101530001371'),
    ('(37)5(01)09521101530001', '101530001' + ' ' * 13 + '3750109521'),
    ('(01)09521101530001(00)123456789012345678', '001234567890123456780109521101530001'),
    ('(01)09521101530001(21)SN12345678901234567890', '010952110153000121SN12345678901234567890'),
)

# Live validate vectors with a separator argument: (input, separator, canonical).
SEPARATOR_VECTORS = (
    ('(01)09521101530001(10)ABC123|(15)070101', '|', '01095211015300011507010110ABC123'),
    ('(01)09521101530001(10)ABCDEFGHIJKLMNOPQRSTU|(15)070101', '|', '01095211015300011507010110ABCDEFGHIJKLMNOPQRSTU'),
    ('0109521101530001|15070101', '|', '010952110153000115070101'),
    ('0109521101530001\x1d15070101', '\x1d', '010952110153000115070101'),
    (FULL, '|', CANON),
    ('(01)09521101530001(15)070101', '|', '010952110153000115070101'),
)

# Live validate vectors: (value, exact exception type). Legs fire in parse
# order, AI by AI: lookup, then format, then the delegated check.
INVALID_VECTORS = (
    ('(01)09521101530002(15)070101', 'InvalidChecksum'),
    ('(02)09521101530002', 'InvalidChecksum'),
    ('(8007)GB29NWBK60161331926818', 'InvalidChecksum'),
    ('(8007)DE8937040044053201300', 'InvalidChecksum'),
    ('(01)0952110153000', 'InvalidChecksum'),
    ('(01)09521101530002(77)12345', 'InvalidChecksum'),
    ('(01)09521101530002(15)999999', 'InvalidChecksum'),
    ('(01)0952110153000A(77)12345', 'InvalidFormat'),
    ('(01)0952110153000A(15)070101', 'InvalidFormat'),
    ('(01)09521101530001(15)07013', 'InvalidFormat'),
    ('(01)09521101530001(15)999999', 'InvalidFormat'),
    ('(15)999999(01)09521101530002', 'InvalidFormat'),
    ('(01)095211015300011', 'InvalidComponent'),
    ('(77)12345', 'InvalidComponent'),
    ('not-a-barcode', 'InvalidComponent'),
    ('()09521101530001', 'InvalidComponent'),
    ('(01)09521101530001(15)0701012', 'InvalidComponent'),
    ('(01)09521101530001(3103)0002000', 'InvalidComponent'),
    ('(01)09521101530001(10)ABCDEFGHIJKLMNOPQRSTU', 'InvalidComponent'),
    ('0109521101530001|15070101', 'InvalidComponent'),
    ('(77)12345(01)09521101530002', 'InvalidComponent'),
)

# Separator-carrying Invalid* vectors: (value, separator, exact exception).
INVALID_SEPARATOR_VECTORS = (
    ('(8007)GB29|(15)070101', '|', 'InvalidChecksum'),
    ('(01)0952110153000|(15)070101', '|', 'InvalidFormat'),
    ('(01)095211015300011|(15)070101', '|', 'InvalidComponent'),
)

# is_valid True / False vectors.
IS_VALID_TRUE = (
    FULL, CANON, '(01)09521101530001(15)070101', '(01)09521101530001(10)ABC123(15)070101',
    '(00)123456789012345678', '(00)123456789012345679', GOOD, '(01)09521100',
    '(01)0952110153001', '(02)09521101530001', '(8007)GB29NWBK60161331926819',
    '(17)181119(01)38425876095074(37)1', '(01)09521101530001(99)ABC',
    '  (01)09521101530001(15)070101  ', '(01)09521101530001(10)abc123',
)
IS_VALID_FALSE = (
    '', '(01)09521101530002', '(01)0952110153000', '(01)095211015300011',
    '(77)12345', 'not-a-barcode', '(01)09521101530001(15)999999',
    '(01)09521101530001(10)ABCDEFGHIJKLMNOPQRSTU',
    '0109521101530001\x1d15070101', '0109521101530001|15070101',
)

# compact vectors: compact strips ALL parentheses anywhere and surrounding
# whitespace only, maps Unicode spaces/dashes/fullwidth digits, keeps FNC1.
COMPACT_VECTORS = (
    ('(01)38425876095074(17)181119(37)1 ', '013842587609507417181119371'),
    (FULL, '0109521101530001310300020015070101'),
    ('  (01)09521101530001(15)070101  ', '010952110153000115070101'),
    ('0109521101530001\x1d15070101', '0109521101530001\x1d15070101'),
    ('01)09521101530001(', '0109521101530001'),
    ('\t(01)09521101530001\n', '0109521101530001'),
    ('', ''),
    ('(01)\uff10\uff19\uff15\uff12\uff11\uff11\uff10\uff11\uff15\uff13\uff10\uff10\uff10\uff11', '0109521101530001'),
    ('\u00a0(01)09521101530001\u00a0', '0109521101530001'),
    ('(01)0952\u20131101530001', '010952-1101530001'),
    ('(01)09521101530001\u200b', '0109521101530001\u200b'),
    ('(01) 09521101530001', '01 09521101530001'),
    ('(01)09521101530001\t(15)070101', '0109521101530001\t15070101'),
)

# clean vectors: (args tuple, expected).
CLEAN_VECTORS = (
    ((' (01) 0952 ',), ' (01) 0952 '),
    (('123-456:78 9', ' -:'), '123456789'),
    (('(01)09521101530001', '()'), '0109521101530001'),
)

# encode vectors: (kwargs dict, expected).
ENCODE_VECTORS = (
    ({'01': '38425876095074'}, '0138425876095074'),
    ({'01': '09521101530001', '3103': '000200', '15': '070101'}, '0109521101530001150701013100000200'),
    ({'3103': '0.2'}, '3101000002'),
    ({'98': '12345'}, '9812345'),
    ({}, ''),
)

# info vectors: (input, expected dict). Separator case is asserted separately.
INFO_VECTORS = (
    ('0138425876095074', {'01': '38425876095074'}),
    (FULL, {'01': '09521101530001', '3103': Decimal('0.200'), '15': datetime.date(2007, 1, 1)}),
    ('(00)123456789012345678', {'00': '123456789012345678'}),
    ('(01)09521101530001(10)ABC123(15)070101', {'01': '09521101530001', '10': 'ABC12315070101'}),
    ('', {}),
)

# Sibling modules whose validate/is_valid must NOT count as evidence.
SIBLING_MODULES = (
    'stdnum.us.rtn', 'stdnum.us.ein', 'stdnum.us.tin', 'stdnum.us.atin', 'stdnum.us.itin',
    'stdnum.us.ssn', 'stdnum.us.ptin', 'stdnum.iban', 'stdnum.bic', 'stdnum.luhn',
    'stdnum.ean', 'stdnum.isbn', 'stdnum.isin', 'stdnum.fr.siren', 'stdnum.fr.siret',
    'stdnum.pl.regon', 'stdnum.pl.nip', 'stdnum.gb.nhs', 'stdnum.gb.utr', 'stdnum.gb.vat',
    'stdnum.gb.sedol', 'stdnum.gb.upn', 'stdnum.es.nie', 'stdnum.es.dni', 'stdnum.es.nif',
    'stdnum.es.vat', 'stdnum.es.cif', 'stdnum.es.cae', 'stdnum.es.ccc', 'stdnum.es.cups',
    'stdnum.es.iban', 'stdnum.es.postal_code', 'stdnum.es.referenciacatastral', 'stdnum.pt.nif',
    'stdnum.fr.nif', 'stdnum.dz.nif', 'stdnum.se.personnummer', 'stdnum.se.orgnr',
    'stdnum.se.vat', 'stdnum.se.postnummer', 'stdnum.dk.cpr', 'stdnum.it.iva',
    'stdnum.it.codicefiscale', 'stdnum.nl.bsn', 'stdnum.mx.curp', 'stdnum.mx.rfc',
    'stdnum.mx.vat', 'stdnum.br.cpf', 'stdnum.br.cnpj', 'stdnum.pl.pesel', 'stdnum.ar.dni',
    'stdnum.isni', 'stdnum.lei',
)

# The other stdnum modules are NOT GS1-128 routes: every one raises on the
# example barcode. Two groups by exact exception type (verified live).
SWEEP_FORMAT_MODULES = (
    'stdnum.es.nie', 'stdnum.es.dni', 'stdnum.es.nif', 'stdnum.es.cif', 'stdnum.es.iban',
    'stdnum.gb.nhs', 'stdnum.gb.utr', 'stdnum.gb.sedol', 'stdnum.us.ein', 'stdnum.us.itin',
    'stdnum.us.ssn', 'stdnum.us.ptin', 'stdnum.us.tin', 'stdnum.us.atin', 'stdnum.nl.bsn',
    'stdnum.br.cpf', 'stdnum.br.cnpj', 'stdnum.pl.pesel', 'stdnum.pl.nip', 'stdnum.pl.regon',
    'stdnum.fr.siren', 'stdnum.fr.siret', 'stdnum.fr.nif', 'stdnum.pt.nif', 'stdnum.ar.dni',
    'stdnum.isbn', 'stdnum.issn', 'stdnum.iban', 'stdnum.luhn', 'stdnum.isin', 'stdnum.ean',
    'stdnum.es.referenciacatastral', 'stdnum.us.rtn',
)
SWEEP_LENGTH_MODULES = (
    'stdnum.gb.vat', 'stdnum.gb.upn', 'stdnum.se.personnummer', 'stdnum.it.codicefiscale',
    'stdnum.mx.curp', 'stdnum.mx.rfc', 'stdnum.dz.nif', 'stdnum.es.cae', 'stdnum.es.ccc',
    'stdnum.es.cups', 'stdnum.es.postal_code', 'stdnum.bic',
)

VALIDATORS_PUBLIC_NAMES = (
    'ValidationError', 'amex', 'base16', 'base32', 'base58', 'base64', 'between',
    'bsc_address', 'btc_address', 'calling_code', 'card', 'card_number', 'country',
    'country_code', 'cron', 'crypto_addresses', 'currency', 'cusip', 'diners',
    'discover', 'domain', 'email', 'encoding', 'es_cif', 'es_doi', 'es_nie', 'es_nif',
    'eth_address', 'fi_business_id', 'fi_ssn', 'finance', 'fr_department', 'fr_ssn',
    'hashes', 'hostname', 'i18n', 'iban', 'ind_aadhar', 'ind_pan', 'ip_address', 'ipv4',
    'ipv6', 'isin', 'jcb', 'length', 'mac_address', 'mastercard', 'md5', 'mir',
    'ru_inn', 'sedol', 'sha1', 'sha224', 'sha256', 'sha384', 'sha512', 'slug',
    'trx_address', 'unionpay', 'url', 'utils', 'uuid', 'validator', 'visa',
)

# The 20 phrase hazards: each names its wording in its own fenced block.
HAZARD_PHRASES = (
    'validate gs1 128 barcode', 'gs1 128 barcode validation', 'gs1 128 barcode validator',
    'gs1 128 barcode check', 'check gs1 128 barcode', 'verify gs1 128 barcode',
    'gs1 128 barcode verification', 'validate gs1 128', 'gs1 128 validation',
    'valid gs1 128 barcode', 'gs1 128 barcode is valid', 'gs1 128 barcode is invalid',
    'gs1 128 barcode validity', 'gs1 128 barcode format validation',
    'validate gs1 128 barcode format', 'gs1 128 barcode check digit validation',
    'validate gs1 128 barcode check digit', 'validate ean 128 barcode',
    'ean 128 barcode validation', 'validate gs1 128 code',
)


class AuditTests(unittest.TestCase):
    def _raises_exact(self, func, exc):
        try:
            func()
        except exc as caught:
            self.assertIs(type(caught), exc)
            return caught
        self.fail('%s did not raise %s' % (func, exc.__name__))

    def _live(self, name):
        try:
            return __import__(name)
        except ImportError:
            self.skipTest(name + ' not importable')

    def test_lists(self):
        for items, count in ((YES, 50), (NO, 24), (GENERIC_NAMES, 24)):
            self.assertEqual(len(set(items)), count)
        self.assertEqual(len(set(YES) & set(NO)), 0)
        self.assertEqual(list(README_PROSE_BAN), list(YES) + list(NO))
        self.assertEqual(len(README_PROSE_BAN), 74)
        for item in NO:
            with self.subTest(item=item):
                self.assertTrue(any(x in item for x in YES))
        for item in GENERIC_NAMES:
            with self.subTest(item=item):
                self.assertIn(item.replace('_', ' '), YES)
        gap = sorted(set(p.replace(' ', '_') for p in YES) - set(GENERIC_NAMES))
        self.assertEqual(gap, sorted(REVERSE_GAP))
        self.assertEqual(len(gap), 26)
        for name in REVERSE_GAP:
            with self.subTest(name=name):
                self.assertNotIn(name, GENERIC_NAMES)
                self.assertIn(name.replace('_', ' '), YES)

    def test_claims(self):
        for item in YES:
            with self.subTest(item=item): self.assertTrue(claims(item)[0])
        for item in NO:
            with self.subTest(item=item): self.assertEqual(claims(item), (False, True))
        self.assertEqual(claims(prose('```\nvalidate gs1 128 barcode\n```')), (False, False))
        self.assertTrue(claims(prose('`validate gs1 128 barcode`'))[0])
        self.assertEqual(claims('documented gs1 128 barcode validation claim false'), (True, False))
        self.assertEqual(claims('gs1 128 barcode validation claim audit'), (True, False))
        self.assertEqual(claims('documented no gs1 128 barcode validation claim false'), (False, True))
        self.assertEqual(claims('gs1 128 barcode is validly formatted'), (False, False))
        self.assertEqual(claims('no gs1 128 barcode validity'), (True, False))
        self.assertEqual(claims('Validate Gs1 128 Barcode'), (True, False))
        self.assertEqual(claims('validate-gs1-128-barcode'), (True, False))
        self.assertEqual(claims('VALIDATE GS1 128 BARCODE'), (True, False))
        self.assertEqual(claims("doesn't validate gs1 128 barcode"), (False, True))
        self.assertEqual(claims('gs1 128 barcode'), (False, False))
        self.assertEqual(claims('gs1 128'), (False, False))
        self.assertEqual(claims('ean 128'), (False, False))
        self.assertEqual(claims('check digit'), (False, False))

    def test_stdnum(self):
        for code in ROUTE_FORMS:
            with self.subTest(code=code): self.assertTrue(evidence(code))
        for code in NOT_ROUTE_FORMS:
            with self.subTest(code=code): self.assertFalse(evidence(code))
        stdnum = self._live('stdnum')
        from stdnum import gs1_128 as g, ean, luhn
        from stdnum.exceptions import InvalidChecksum, InvalidComponent, InvalidFormat, InvalidLength, ValidationError
        exc_map = {'InvalidChecksum': InvalidChecksum, 'InvalidComponent': InvalidComponent,
                   'InvalidFormat': InvalidFormat, 'InvalidLength': InvalidLength}
        # --- validate(): canonical returns, incl. reordering and quirks ---
        for value, expected in VALID_VECTORS:
            with self.subTest(value=value): self.assertEqual(g.validate(value), expected)
        for value, separator, expected in SEPARATOR_VECTORS:
            with self.subTest(value=value, separator=separator):
                self.assertEqual(g.validate(value, separator=separator), expected)
        # --- validate(): exact exception types, legs in parse order ---
        for value, name in INVALID_VECTORS:
            with self.subTest(value=value):
                self._raises_exact(lambda v=value: g.validate(v), exc_map[name])
        for value, separator, name in INVALID_SEPARATOR_VECTORS:
            with self.subTest(value=value, separator=separator):
                self._raises_exact(lambda v=value, s=separator: g.validate(v, separator=s), exc_map[name])
        # SPEC-WORDING ERROR, recorded live: the spec Tests section and
        # Behaviour section say a raw FNC1 with no separator raises
        # InvalidFormat, but live it raises InvalidComponent (the Library
        # routes section says InvalidComponent, correctly). Assert live truth.
        self._raises_exact(lambda: g.validate('0109521101530001\x1d15070101'), InvalidComponent)
        # --- validate(): non-strings and containers ---
        for value in (None, 123, 0, 1.5, True, b'(01)09521101530001'):
            with self.subTest(value=value):
                self._raises_exact(lambda v=value: g.validate(v), InvalidFormat)
        self._raises_exact(lambda: g.validate(object()), InvalidFormat)
        for value, expected in ((['(01)09521101530001'], '0109521101530001'),
                                ((GOOD,), '0109521101530001'),
                                ({GOOD}, '0109521101530001'),
                                ({GOOD: 1}, '0109521101530001'),
                                (['(01)0952110153000', '1'], '0109521101530001'),
                                ([GOOD, '(15)070101'], '010952110153000115070101'),
                                ((GOOD, '(15)070101'), '010952110153000115070101')):
            with self.subTest(value=value): self.assertEqual(g.validate(value), expected)
        self._raises_exact(lambda: g.validate(GOOD, validate_check_digits=False), TypeError)
        # --- is_valid(): True / False / never raises / dead separator ---
        for value in IS_VALID_TRUE:
            with self.subTest(value=value): self.assertIs(g.is_valid(value), True)
        for value in IS_VALID_FALSE:
            with self.subTest(value=value): self.assertIs(g.is_valid(value), False)
        self.assertIs(g.is_valid('0109521101530001|15070101', separator='|'), False)
        self.assertIs(g.is_valid('0109521101530001\x1d15070101', separator='\x1d'), False)
        self.assertEqual(g.validate('0109521101530001|15070101', separator='|'), '010952110153000115070101')
        # The parenthesised form parses without a separator (swallowing), so
        # this is True with or without the separator argument — NOT proof
        # that the separator is honoured.
        self.assertIs(g.is_valid('(01)09521101530001(10)ABC123|(15)070101', separator='|'), True)
        for value in (None, 123, 0, 1.5, True, b'(01)09521101530001', [], {}):
            with self.subTest(value=value): self.assertIs(g.is_valid(value), False)
        self.assertIs(g.is_valid(object()), False)
        for value in ([GOOD], (GOOD,), {GOOD}, {GOOD: 1}, [GOOD, '(15)070101']):
            with self.subTest(value=value): self.assertIs(g.is_valid(value), True)
        self.assertIs(type(g.is_valid(GOOD)), bool)
        self.assertIs(type(g.is_valid('')), bool)
        self._raises_exact(lambda: g.is_valid(GOOD, validate_check_digits=False), TypeError)
        # --- compact / clean: formatting only, never judging ---
        for value, expected in COMPACT_VECTORS:
            with self.subTest(value=value): self.assertEqual(g.compact(value), expected)
        for value in (None, 123):
            with self.subTest(value=value):
                self._raises_exact(lambda v=value: g.compact(v), InvalidFormat)
        self.assertEqual(g.compact([GOOD]), '0109521101530001')
        for args, expected in CLEAN_VECTORS:
            with self.subTest(args=args): self.assertEqual(g.clean(*args), expected)
        for value in (None, 123):
            with self.subTest(value=value):
                self._raises_exact(lambda v=value: g.clean(v), InvalidFormat)
        self._raises_exact(lambda: g.clean('021000021', deletechars=123), TypeError)
        # --- encode: building only, never judging a pasted string ---
        for data, expected in ENCODE_VECTORS:
            with self.subTest(data=data): self.assertEqual(g.encode(data), expected)
        self.assertEqual(g.encode({'01': '09521101530001', '15': '070101'}, parentheses=True),
                         '(01)09521101530001(15)070101')
        self.assertEqual(g.encode({'01': '09521101530001', '10': 'ABC123', '15': '070101'}, separator='|'),
                         '01095211015300011507010110ABC123')
        self.assertEqual(g.encode({'01': '09521101530001', '15': datetime.date(2007, 1, 1)}),
                         '010952110153000115070101')
        self._raises_exact(lambda: g.encode({'01': '09521101530002'}), InvalidChecksum)
        self._raises_exact(lambda: g.encode(None), AttributeError)
        # --- info: parsing only, never judging ---
        for value, expected in INFO_VECTORS:
            with self.subTest(value=value): self.assertEqual(g.info(value), expected)
        self.assertEqual(g.info('(01)09521101530001(10)ABC123|(15)070101', separator='|'),
                         {'01': '09521101530001', '10': 'ABC123', '15': datetime.date(2007, 1, 1)})
        self._raises_exact(lambda: g.info('(01)09521101530002'), InvalidChecksum)
        self._raises_exact(lambda: g.info('not-a-barcode'), InvalidComponent)
        self._raises_exact(lambda: g.info(None), InvalidFormat)
        # --- module surface ---
        self.assertEqual(sorted(n for n in dir(g) if not n.startswith('_')),
                         ['InvalidChecksum', 'InvalidComponent', 'InvalidFormat', 'InvalidLength',
                          'TYPE_CHECKING', 'ValidationError', 'annotations', 'clean', 'compact',
                          'datetime', 'decimal', 'encode', 'info', 'is_valid', 'numdb', 're', 'validate'])
        for name in ('format', 'checksum', 'regexp', 'calc_check_digit', 'get_bank', 'get_institution', 'lookup'):
            with self.subTest(name=name): self.assertFalse(hasattr(g, name))
        self.assertEqual([n for n in dir(g) if n.startswith('get_')], [])
        self.assertTrue(hasattr(g, 'clean'))
        self.assertTrue(hasattr(g, 'encode'))
        self.assertTrue(hasattr(g, 'info'))
        self.assertEqual(g._ai_validators, {'01': 'stdnum.ean', '02': 'stdnum.ean', '8007': 'stdnum.iban'})
        dat = Path(stdnum.__file__).parent / 'gs1_ai.dat'
        entries = [line for line in dat.read_text().splitlines() if line.strip() and not line.startswith('#')]
        self.assertEqual(len(entries), 224)
        src = Path(g.__file__).read_text()
        self.assertEqual(src.count('regexp'), 0)
        self.assertEqual(src.count('InvalidLength'), 0)
        self.assertEqual(src.count('InvalidChecksum'), 0)
        self.assertEqual(src.count('raise InvalidComponent'), 2)
        self.assertEqual(src.count('raise InvalidFormat'), 1)
        self.assertEqual(g.__name__, 'stdnum.gs1_128')
        self.assertEqual(g.__doc__.splitlines()[0],
                         'GS1-128 (Standard to encode product information in Code 128 barcodes).')
        self.assertIn('also called EAN-128, UCC/EAN-128 or UCC-128', g.__doc__)
        self.assertTrue(issubclass(InvalidLength, InvalidFormat))
        self.assertTrue(issubclass(InvalidChecksum, ValidationError))
        self.assertFalse(issubclass(InvalidChecksum, InvalidFormat))
        self.assertTrue(issubclass(InvalidComponent, ValidationError))
        self.assertFalse(issubclass(InvalidComponent, InvalidFormat))
        self.assertTrue(issubclass(InvalidFormat, ValidationError))
        self.assertEqual([c.__name__ for c in InvalidLength.__mro__],
                         ['InvalidLength', 'InvalidFormat', 'ValidationError', 'ValueError',
                          'Exception', 'BaseException', 'object'])
        self.assertEqual([c.__name__ for c in InvalidChecksum.__mro__],
                         ['InvalidChecksum', 'ValidationError', 'ValueError',
                          'Exception', 'BaseException', 'object'])
        self.assertEqual([c.__name__ for c in InvalidComponent.__mro__],
                         ['InvalidComponent', 'ValidationError', 'ValueError',
                          'Exception', 'BaseException', 'object'])
        self.assertEqual([c.__name__ for c in InvalidFormat.__mro__],
                         ['InvalidFormat', 'ValidationError', 'ValueError',
                          'Exception', 'BaseException', 'object'])
        # The spec says the stdnum __init__ "imports nothing" — imprecise:
        # live it imports exactly one name, get_cc_module from stdnum.util,
        # which exposes no submodule, so `import stdnum` still does NOT
        # expose .gs1_128 (asserted in the fresh interpreters below).
        init_lines = [line.strip() for line in Path(stdnum.__file__).read_text().splitlines()
                      if (line.strip().startswith('import ') or line.strip().startswith('from '))
                      and '__future__' not in line]
        self.assertEqual(init_lines, ['from stdnum.util import get_cc_module'])
        # --- ean / luhn as NOT-evidence routes ---
        self._raises_exact(lambda: ean.validate(FULL), InvalidFormat)
        self._raises_exact(lambda: ean.validate(CANON), InvalidLength)
        self.assertIs(ean.is_valid(FULL), False)
        self.assertIs(ean.is_valid(CANON), False)
        self.assertEqual(ean.validate('09521101530001'), '09521101530001')
        self._raises_exact(lambda: ean.validate('0952110153000'), InvalidChecksum)
        self._raises_exact(lambda: ean.validate('095211015300011'), InvalidLength)
        self._raises_exact(lambda: ean.validate('0952110153000A'), InvalidFormat)
        self._raises_exact(lambda: ean.validate(''), InvalidFormat)
        self.assertEqual(ean.calc_check_digit('0952110153000'), '1')
        self.assertEqual(ean.calc_check_digit('3842587609507'), '4')
        self.assertEqual(ean.calc_check_digit('09521101530001'), '8')
        self.assertEqual(luhn.validate(CANON), CANON)
        self._raises_exact(lambda: luhn.validate('09521101530001'), InvalidChecksum)
        self._raises_exact(lambda: luhn.validate(FULL), InvalidFormat)
        self.assertIs(luhn.is_valid(CANON), True)
        self.assertIs(luhn.is_valid(FULL), False)
        # GS1 mod-10 check digits, computed by hand from the spec.
        self.assertEqual((10 - (3 * 0 + 1 * 9 + 3 * 5 + 1 * 2 + 3 * 1 + 1 * 1 + 3 * 0 + 1 * 1 + 3 * 5 + 1 * 3 + 3 * 0 + 1 * 0 + 3 * 0) % 10) % 10, 1)
        self.assertEqual((10 - (3 * 3 + 1 * 8 + 3 * 4 + 1 * 2 + 3 * 5 + 1 * 8 + 3 * 7 + 1 * 6 + 3 * 0 + 1 * 9 + 3 * 5 + 1 * 0 + 3 * 7) % 10) % 10, 4)
        # --- the 46-module sweep: every other stdnum module rejects the barcode ---
        import importlib
        for module in SWEEP_FORMAT_MODULES:
            mod = importlib.import_module(module)
            with self.subTest(module=module):
                self._raises_exact(lambda m=mod: m.validate(FULL), InvalidFormat)
                self.assertIs(mod.is_valid(FULL), False)
        for module in SWEEP_LENGTH_MODULES:
            mod = importlib.import_module(module)
            with self.subTest(module=module):
                self._raises_exact(lambda m=mod: m.validate(FULL), InvalidLength)
                self.assertIs(mod.is_valid(FULL), False)
        # --- sibling spot checks (values named in the spec) ---
        from stdnum.gb import vat as gb_vat, upn, sedol, utr
        self.assertEqual(gb_vat.validate('GB980780684'), '980780684')
        self.assertEqual(gb_vat.checksum('980780684'), 0)
        self.assertEqual(gb_vat.format('980780684'), '980 7806 84')
        self.assertEqual(upn.calc_check_digit('A12345678901'), 'X')
        self.assertEqual(sedol.calc_check_digit('026349'), '4')
        self.assertEqual(sedol.to_isin('0263494'), 'GB0002634946')
        self.assertEqual(utr.validate('1955839661'), '1955839661')
        self.assertEqual(utr.calc_check_digit('195583966'), '4')
        from stdnum.es import ccc
        self.assertEqual(ccc.validate('21000418461234567890'), '21000418461234567890')
        self.assertEqual(ccc.calc_check_digits('21000418001234567890'), '46')
        from stdnum.br import cpf, cnpj
        self.assertEqual(cpf.validate('11144477735'), '11144477735')
        self.assertEqual(cpf._calc_check_digits('111444777'), '35')
        self.assertEqual(cnpj.validate('11222333000181'), '11222333000181')
        self.assertEqual(cnpj.calc_check_digits('112223330001'), '81')
        from stdnum.pl import pesel
        self.assertEqual(pesel.validate('44051401359'), '44051401359')
        self.assertEqual(pesel.calc_check_digit('4405140135'), '9')
        self.assertEqual(str(pesel.get_birth_date('44051401359')), '1944-05-14')
        self.assertEqual(pesel.get_gender('44051401359'), 'M')
        from stdnum.it import codicefiscale
        self.assertEqual(codicefiscale.validate('RCCMNL83S18D969H'), 'RCCMNL83S18D969H')
        self.assertEqual(codicefiscale.calc_check_digit('RCCMNL83S18D969'), 'H')
        self.assertEqual(str(codicefiscale.get_birth_date('RCCMNL83S18D969H')), '1983-11-18')
        self.assertEqual(codicefiscale.get_gender('RCCMNL83S18D969H'), 'M')
        from stdnum.mx import curp
        self.assertEqual(curp.validate('BOXW310820HNERXN09'), 'BOXW310820HNERXN09')
        self.assertEqual(curp.calc_check_digit('BOXW310820HNERXN0'), '9')
        self.assertEqual(str(curp.get_birth_date('BOXW310820HNERXN09')), '1931-08-20')
        self.assertEqual(curp.get_gender('BOXW310820HNERXN09'), 'M')
        from stdnum.us import ein
        self.assertEqual(ein.get_campus('021000021'), 'Brookhaven')
        self.assertEqual(ein.get_campus('121000248'), 'Andover')
        from stdnum.es import vat as es_vat, nif as es_nif
        self.assertIs(es_vat, es_nif)
        from stdnum.mx import vat as mx_vat, rfc
        self.assertIs(mx_vat, rfc)
        # --- fresh-interpreter stdnum import forms ---
        def fresh(code):
            return subprocess.run([sys.executable, '-c', code], capture_output=True, text=True)
        self.assertEqual(fresh('import stdnum.gs1_128\nassert stdnum.gs1_128.validate("(01)09521101530001") == "0109521101530001"').returncode, 0)
        self.assertEqual(fresh('from stdnum import gs1_128\nassert gs1_128.validate("(01)09521101530001") == "0109521101530001"').returncode, 0)
        self.assertEqual(fresh('from stdnum.gs1_128 import validate\nassert validate("(01)09521101530001") == "0109521101530001"').returncode, 0)
        self.assertEqual(fresh('import stdnum.gs1_128 as g\nassert g.validate("(01)09521101530001") == "0109521101530001"').returncode, 0)
        self.assertEqual(fresh('from stdnum import gs1_128 as g\nassert g.validate("(01)09521101530001") == "0109521101530001"').returncode, 0)
        self.assertEqual(fresh('import stdnum\nassert not hasattr(stdnum, "gs1_128")').returncode, 0)
        self.assertEqual(fresh('import stdnum.ean\nassert not hasattr(stdnum, "gs1_128")').returncode, 0)
        self.assertEqual(fresh('from stdnum import ean\nassert not hasattr(ean, "gs1_128")').returncode, 0)
        for code in ('import stdnum\nstdnum.gs1_128.validate("(01)09521101530001")',
                     'import stdnum.ean\nstdnum.gs1_128.validate("(01)09521101530001")',
                     'from stdnum import ean\nean.gs1_128.validate("(01)09521101530001")'):
            result = fresh(code)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('AttributeError', result.stderr)

    def test_generic_and_live(self):
        for name in GENERIC_NAMES:
            with self.subTest(name=name):
                self.assertTrue(evidence('obj.' + name + '(x)'))
                self.assertTrue(evidence('from lib import ' + name + ' as f\nf(x)'))
                self.assertTrue(evidence('from lib import ' + name + '\n' + name + '(x)'))
                self.assertTrue(evidence('from lib import ' + name + ' as f\nx = f(y)'))
                self.assertFalse(evidence(name + '(x)'))
                self.assertFalse(evidence('def ' + name + '(x): pass\n' + name + '(x)'))
        for name in REVERSE_GAP:
            with self.subTest(name=name):
                self.assertFalse(evidence('x.' + name + '(v)'))
                self.assertFalse(evidence('from lib import ' + name + ' as f\nf(v)'))
        validators = self._live('validators')
        for name in ('gs1', 'gs1_128', 'barcode', 'ean', 'gtin', 'upc', 'sscc'):
            with self.subTest(name=name): self.assertFalse(hasattr(validators, name))
        self.assertEqual(sorted(n for n in dir(validators) if not n.startswith('_')), list(VALIDATORS_PUBLIC_NAMES))
        self.assertEqual(len([n for n in dir(validators) if n.startswith('es_')]), 4)
        for name in ('base16', 'between', 'card_number', 'hostname', 'length', 'slug'):
            with self.subTest(name=name):
                self.assertIs(getattr(validators, name)(CANON), True)
        for name, forms in (('base16', ('0109521101530001',)), ('between', (FULL, '09521101530001')),
                            ('hostname', ('09521101530001',)), ('length', (FULL, '09521101530001')),
                            ('slug', ('09521101530001',))):
            for value in forms:
                with self.subTest(name=name, value=value):
                    self.assertIs(getattr(validators, name)(value), True)
        for name in ('base16', 'card_number', 'hostname', 'slug'):
            with self.subTest(name=name):
                self.assertIsInstance(getattr(validators, name)(FULL), validators.ValidationError)
        self.assertIsInstance(validators.card_number('09521101530001'), validators.ValidationError)
        for name in ('iban', 'isin', 'es_nie', 'es_nif', 'es_cif', 'es_doi'):
            with self.subTest(name=name):
                self.assertIsInstance(getattr(validators, name)(FULL), validators.ValidationError)
        self.assertEqual(validators.es_nie.__module__, 'validators.i18n.es')
        self.assertEqual(validators.es_nie.__doc__.count('DOI string'), 3)
        self.assertIs(validators.es_nie('X1234567L'), True)
        self.assertIsInstance(validators.es_nie('12345678Z'), validators.ValidationError)
        idutils = self._live('idutils')
        for name in ('is_gs1', 'is_gs1_128', 'is_barcode'):
            with self.subTest(name=name): self.assertFalse(hasattr(idutils, name))
        self.assertEqual(len([n for n in dir(idutils) if n.startswith('is_')]), 48)
        self.assertFalse(hasattr(idutils, 'detect'))
        preds = sorted(n for n in dir(idutils) if n.startswith('is_'))
        def partition(value):
            counts = {'None': 0, 'False': 0, 'True': 0, 'Match': 0}
            for name in preds:
                result = getattr(idutils, name)(value)
                if result is None:
                    counts['None'] += 1
                elif result is False:
                    counts['False'] += 1
                elif result is True:
                    counts['True'] += 1
                else:
                    counts['Match'] += 1
            return counts
        for value, counts, schemes in (
                (FULL, {'None': 29, 'False': 19, 'True': 0, 'Match': 0}, []),
                (CANON, {'None': 28, 'False': 19, 'True': 0, 'Match': 1}, ['pmid']),
                ('09521101530001', {'None': 28, 'False': 19, 'True': 0, 'Match': 1}, ['pmid']),
                ('0952110153000', {'None': 28, 'False': 19, 'True': 0, 'Match': 1}, ['pmid']),
                ('0952110153001', {'None': 28, 'False': 17, 'True': 2, 'Match': 1}, ['ean13'])):
            with self.subTest(value=value):
                self.assertEqual(partition(value), counts)
                self.assertEqual(idutils.detect_identifier_schemes(value), schemes)
        self.assertIsNone(idutils.is_pmid(FULL))
        self.assertEqual(idutils.is_pmid(CANON).group(), CANON)
        self.assertEqual(idutils.is_pmid('09521101530001').group(), '09521101530001')
        for name in ('is_ean', 'is_ean13', 'is_ean8'):
            for value in (FULL, CANON, '09521101530001'):
                with self.subTest(name=name, value=value):
                    self.assertIs(getattr(idutils, name)(value), False)
        self.assertIs(idutils.is_ean('0952110153001'), True)
        self.assertIs(idutils.is_ean13('0952110153001'), True)
        self.assertIs(idutils.is_ean8('09521100'), True)
        self.assertIs(idutils.is_ean('09521100'), True)
        self.assertIs(idutils.is_ean13('09521100'), False)
        for name in ('is_isbn', 'is_isbn10', 'is_viaf', 'is_issn', 'is_rfc3987_iri',
                     'is_rfc3987_ipath_absolute', 'is_url', 'is_urn', 'is_lsid'):
            for value in (FULL, CANON, '09521101530001'):
                with self.subTest(name=name, value=value):
                    self.assertIs(getattr(idutils, name)(value), False)
        for name in ('is_gnd', 'is_ror', 'is_handle', 'is_email'):
            for value in (FULL, CANON, '09521101530001'):
                with self.subTest(name=name, value=value):
                    self.assertIsNone(getattr(idutils, name)(value))
        try:
            import schwifty
        except ModuleNotFoundError:
            pass
        else:
            self.fail('schwifty is installed; the spec records it as not installed')

    def test_not_evidence(self):
        for module in SIBLING_MODULES:
            for method in ('validate', 'is_valid'):
                with self.subTest(module=module, method=method):
                    self.assertFalse(evidence('import ' + module + ' as m\nm.' + method + '(x)'))
            with self.subTest(module=module):
                self.assertFalse(evidence('from ' + module + ' import validate\nvalidate(x)'))
        for code in ('from stdnum import gs1_128\ngs1_128.compact(x)',
                     'from stdnum import gs1_128\ngs1_128.clean(x)',
                     'from stdnum import gs1_128\ngs1_128.encode(x)',
                     'from stdnum import gs1_128\ngs1_128.info(x)',
                     'from stdnum import gs1_128\ngs1_128.format(x)',
                     'from stdnum import gs1_128\ngs1_128.checksum(x)',
                     'from stdnum import gs1_128\ngs1_128.regexp(x)',
                     'from stdnum import gs1_128\ngs1_128.calc_check_digit(x)',
                     'from stdnum import gs1_128\ngs1_128.get_bank(x)',
                     'from stdnum import gs1_128\ngs1_128.get_institution(x)',
                     'from stdnum import gs1_128\ngs1_128.lookup(x)',
                     'from stdnum.gs1_128 import compact\ncompact(x)',
                     'from stdnum.gs1_128 import clean\nclean(x)',
                     'from stdnum.gs1_128 import encode\nencode(x)',
                     'from stdnum.gs1_128 import info\ninfo(x)',
                     'from stdnum.gs1_128 import format\nformat(x)',
                     'from stdnum.gs1_128 import checksum\nchecksum(x)',
                     'from stdnum.gs1_128 import regexp\nregexp(x)',
                     'from stdnum.gs1_128 import calc_check_digit\ncalc_check_digit(x)',
                     'from stdnum.ean import validate\nvalidate(x)',
                     'from stdnum.ean import is_valid\nis_valid(x)',
                     'from stdnum.ean import calc_check_digit\ncalc_check_digit(x)',
                     'from stdnum.luhn import validate\nvalidate(x)',
                     'from stdnum.luhn import is_valid\nis_valid(x)',
                     'from stdnum.luhn import calc_check_digit\ncalc_check_digit(x)',
                     'from stdnum.isbn import is_isbn\nis_isbn(x)',
                     'from stdnum.isbn import is_isbn10\nis_isbn10(x)',
                     'from stdnum.isin import from_natid\nfrom_natid(x)',
                     'import validators\nvalidators.es_nie(x)'):
            with self.subTest(code=code): self.assertFalse(evidence(code))
        for name in ('iban', 'isin', 'es_nie', 'es_nif', 'es_cif', 'es_doi',
                     'base16', 'between', 'card_number', 'hostname', 'length', 'slug',
                     'gs1', 'gs1_128', 'barcode', 'ean', 'gtin', 'upc', 'sscc'):
            with self.subTest(name=name):
                self.assertFalse(evidence('import validators\nvalidators.' + name + '(x)'))
        for code in ('from validators import es_nie as check\ncheck(x)',
                     'from validators import es_nie\nes_nie(x)',
                     'import validators as v\nv.es_nie(x)',
                     'from validators import es_doi\nes_doi(x)',
                     'from validators import es_doi as e\ne(x)',
                     'import validators as v\nv.es_doi(x)',
                     'import stdnum.es.vat\nstdnum.es.vat.validate(x)',
                     'import stdnum.mx.vat\nstdnum.mx.vat.validate(x)',
                     'from stdnum.mx import vat\nvat.validate(x)',
                     'from stdnum.es import vat\nvat.validate(x)',
                     'from stdnum.es import nif\nnif.validate(x)'):
            with self.subTest(code=code): self.assertFalse(evidence(code))
        for name in ('is_pmid', 'is_viaf', 'is_gnd', 'is_isbn', 'is_isbn10', 'is_handle',
                     'is_rfc3987_iri', 'is_rfc3987_ipath_absolute', 'is_ror', 'is_email',
                     'is_url', 'is_urn', 'is_lsid', 'is_issn', 'is_ean', 'is_ean13', 'is_ean8'):
            with self.subTest(name=name):
                self.assertFalse(evidence('import idutils\nidutils.' + name + '(x)'))
        for code in NOT_EVIDENCE_SNIPPETS:
            with self.subTest(code=code): self.assertFalse(evidence(code))

    def test_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'docs').mkdir()
            (root / 'docs' / 'x.md').write_text('validate gs1 128 barcode')
            with contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(main(['audit', tmp, '--json']), 2)
                data = json.loads(out.getvalue())
                self.assertEqual(len(data['findings']), 1)
                self.assertEqual(data['findings'][0]['id'], 'documented-gs1-128-barcode-validation-claim-false')
                self.assertEqual(data['findings'][0]['severity'], 'HIGH')
                self.assertEqual(data['findings'][0]['message'], 'No production evidence found.')
                self.assertIn('production_evidence', data)
                self.assertFalse(data['production_evidence'])
            with contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(main(['audit', tmp, '--verbose']), 2)
                self.assertIn('Documents: ', out.getvalue())
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(main(['audit', tmp, '--ignore', 'docs']), 0)
            # Test-only evidence: MEDIUM, exit 0 under --fail-on high, 2 under medium.
            (root / 'tests').mkdir()
            (root / 'tests' / 'test_x.py').write_text('from stdnum.gs1_128 import validate\nvalidate(x)')
            with contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(main(['audit', tmp, '--json']), 0)
                data = json.loads(out.getvalue())
                self.assertEqual(data['findings'][0]['severity'], 'MEDIUM')
                self.assertEqual(data['findings'][0]['message'], 'Evidence occurs only in tests.')
                self.assertTrue(data['test_evidence'])
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(main(['audit', tmp, '--fail-on', 'medium']), 2)
            # Split module: import in one file, call in another, is NOT evidence.
            (root / 'tests' / 'test_x.py').unlink()
            (root / 'a.py').write_text('from stdnum.gs1_128 import validate')
            (root / 'b.py').write_text('validate(x)')
            with contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(main(['audit', tmp, '--json']), 2)
                data = json.loads(out.getvalue())
                self.assertEqual(data['findings'][0]['severity'], 'HIGH')
                self.assertFalse(data['production_evidence'])
            # Denial: negative claim in docs + production evidence contradicts it.
            (root / 'a.py').write_text('from stdnum.gs1_128 import validate\nvalidate(x)')
            (root / 'b.py').unlink()
            (root / 'docs' / 'x.md').write_text('no gs1 128 barcode validation')
            with contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(main(['audit', tmp, '--json']), 2)
                data = json.loads(out.getvalue())
                self.assertEqual(data['findings'][0]['id'], 'documented-no-gs1-128-barcode-validation-claim-false')
                self.assertEqual(data['findings'][0]['severity'], 'HIGH')
                self.assertTrue(data['production_evidence'])
            # No .py files at all: YES claim -> HIGH, NO claim -> PASS.
            (root / 'a.py').unlink()
            with contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(main(['audit', tmp, '--json']), 0)
                self.assertEqual(json.loads(out.getvalue())['findings'], [])
            (root / 'docs' / 'x.md').write_text('validate gs1 128 barcode')
            with contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(main(['audit', tmp, '--json']), 2)
                self.assertEqual(json.loads(out.getvalue())['findings'][0]['severity'], 'HIGH')
            # Root README.md counts as a document.
            (root / 'docs' / 'x.md').unlink()
            (root / 'README.md').write_text('validate gs1 128 barcode')
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(main(['audit', tmp, '--json']), 2)
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(main(['audit', tmp, '--ignore', 'README.md']), 0)
            with contextlib.redirect_stdout(io.StringIO()):
                with self.assertRaises(SystemExit) as ex:
                    main(['--version'])
                self.assertEqual(ex.exception.code, 0)
            with contextlib.redirect_stdout(io.StringIO()):
                with self.assertRaises(SystemExit) as ex:
                    main(['--help'])
                self.assertEqual(ex.exception.code, 0)
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(main(['audit', str(root / 'nope')]), 1)
        # Self-audit of this project: README prose is clean, evidence is test-only.
        project = Path(__file__).resolve().parents[1]
        if not (project / 'README.md').exists():
            self.skipTest('project root not importable')
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(main(['audit', str(project)]), 0)
            self.assertIn('PASS', out.getvalue())
        # README self-audit: no claim phrase in prose, tool name and finding
        # identifiers only inside fenced blocks, hazards fenced + followed
        # by their sentence, no placeholder leftovers, 194 neighbours.
        readme = (project / 'README.md').read_text()
        self.assertEqual(readme.splitlines()[0], '# GS1-128 barcode claim audit')
        self.assertEqual(claims(prose(readme)), (False, False))
        prose_text = prose(readme)
        self.assertNotIn('gs1-128-validation-claim-audit', prose_text)
        self.assertNotIn('documented-gs1-128-barcode-validation-claim-false', prose_text)
        self.assertNotIn('documented-no-gs1-128-barcode-validation-claim-false', prose_text)
        self.assertEqual(readme.count('the phrase'), 0)
        self.assertEqual(readme.count('a tool that'), 0)
        blocks = [b.strip() for b in re.findall(r'```[^\n]*\n(.*?)\n```', readme, re.S)]
        self.assertIn('\n'.join(list(YES) + list(NO)), blocks)
        for phrase in HAZARD_PHRASES:
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, blocks)
                self.assertIn(phrase + '\n```\n\nThe bare wording above is deliberately a GS1128BARCODEVALIDATION wording:',
                              readme)
        diff = readme[readme.index('## Differentiation'):]
        diff_lines = [line for line in diff.splitlines() if line.strip().startswith('- ')]
        self.assertEqual(len(diff_lines), 194)
        for line in diff_lines:
            with self.subTest(line=line[:60]):
                self.assertEqual(claims(prose(line)), (False, False))
        self.assertNotIn('(the gs1-128 barcode family', diff.lower())
