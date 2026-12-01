# GS1-128 barcode claim audit

An offline static audit of documented GS1-128 barcode claims against Python source evidence. It never executes inspected code. It scans root README and Markdown under docs, excluding fenced blocks. Test-only evidence yields a medium finding; missing evidence or a contradicted negative claim yields a high finding.

## Usage

```sh
python3 -m gs1_128_validation_claim_audit audit .
gs1-128-validation-claim-audit audit . --json --fail-on medium --ignore vendor/
```

Use `--verbose` for counts and repeat `--ignore` for additional path prefixes. Exit status is 0 for pass, 2 for findings at the selected threshold, and 1 for usage or input errors.

## Finding identifiers

```
documented-gs1-128-barcode-validation-claim-false
documented-no-gs1-128-barcode-validation-claim-false
```

## Matched phrases

```
validate gs1 128 barcode
validates gs1 128 barcode
validating gs1 128 barcode
gs1 128 barcode validation
gs1 128 barcode validations
gs1 128 barcode validator
gs1 128 barcode validation check
gs1 128 barcode check
check gs1 128 barcode
checks gs1 128 barcode
checking gs1 128 barcode
gs1 128 barcode checker
verify gs1 128 barcode
verifies gs1 128 barcode
verifying gs1 128 barcode
gs1 128 barcode verification
gs1 128 barcode is valid
gs1 128 barcode is invalid
valid gs1 128 barcode
invalid gs1 128 barcode
gs1 128 barcode validity
gs1 128 barcode format validation
validate gs1 128 barcode format
gs1 128 barcode length validation
gs1 128 barcode character validation
is valid gs1 128 barcode
is gs1 128 barcode valid
gs1 128 barcode validation library
gs1 128 barcode validation function
gs1 128 barcode validation tool
gs1 128 barcode check digit validation
validate gs1 128 barcode check digit
gs1 128 barcode checksum validation
gs1 128 barcode digit validation
validate gs1 128
gs1 128 validation
gs1 128 validator
validate ean 128 barcode
ean 128 barcode validation
ean 128 barcode validator
validate ucc 128 barcode
ucc 128 barcode validation
gs1 128 validation service
gs1 128 barcode format check
check gs1 128 barcode format
gs1 128 barcode check digit check
validate gs1 128 code
gs1 128 code validation
validate gs1 128 string
gs1 128 application identifier validation
no gs1 128 barcode validation
does not validate gs1 128 barcode
no gs1 128 barcode validator
no gs1 128 barcode validation check
does not support gs1 128 barcode validation
without gs1 128 barcode validation
gs1 128 barcode validation not supported
gs1 128 barcode validation not available
cannot validate gs1 128 barcode
cannot check gs1 128 barcode
does not check gs1 128 barcode
no gs1 128 barcode check
does not verify gs1 128 barcode
no gs1 128 barcode verification
gs1 128 barcode validation not implemented
does not validate gs1 128 barcode format
does not check gs1 128 barcode format
no ean 128 barcode validation
does not validate ean 128 barcode
no gs1 128 validation
does not validate gs1 128
no ucc 128 barcode validation
does not validate ucc 128 barcode
cannot validate gs1 128 barcode format
```

## Differentiation

- checking whether input is checked at all (the generic validation family)
- checking whether a bank account number passes the IBAN check digit (the IBAN-validation family)
- checking whether a version string is a well-formed semantic version (the semver-validation family)
- checking whether a hardware address string is well-formed (the MAC-address-validation family)
- checking whether a business identifier code string is well-formed (the BIC-validation family)
- checking whether a cron-expression string is well-formed (the cron-expression-validation family)
- turning a cron-expression string into a human-readable sentence (the cron-expression-description family)
- checking whether anything runs on a schedule (the scheduled-execution family)
- checking whether a date string is well-formed (the date-validation family)
- checking whether a call times out (the timeout family)
- checking whether a payment is processed (the payment-processing family)
- reading a card number out of a document (the credit-card-extraction family)
- checking whether a user is authenticated (the auth family)
- hashing a password (the password-hashing family)
- generating a password (the password-generation family)
- encrypting a PDF (the PDF-encryption family)
- sending an email (the email-sending family)
- sending a text message (the SMS-sending family)
- reading data out of a document (the document-extraction family)
- scanning a barcode (the barcode-scanning family)
- checking whether a password is strong (the password-strength family)
- checking whether a document matches a JSON Schema (the JSON-Schema-validation family)
- checking whether a card number is a well-formed, Luhn-valid number of a recognised card brand (the credit-card-validation family)
- checking whether a domain name is well-formed (the domain-validation family)
- checking whether a web address is well-formed (the URL-validation family)
- checking whether an IP address is well-formed (the IP-validation family)
- parsing JSON (the JSON-parsing family)
- matching a regular expression (the regex family)
- parsing a URL (the URL-parsing family)
- fetching a URL (the URL-fetching family)
- resolving a domain name (the DNS family)
- generating a barcode (the barcode-generation family)
- reading an account number out of a document (the account-extraction family)
- reading a vehicle identification number out of a document (the VIN-extraction family)
- decoding a vehicle identification number (the VIN-decoding family)
- looking up a vehicle identification number's history (the VIN-history-lookup family)
- checking whether a hex color string is well-formed (the hex-color-validation family)
- checking whether a chemical registry number string is well-formed (the CASRN-validation family)
- checking whether a security identifier string is well-formed (the CUSIP-validation family — a CUSIP is a 9-character security identifier with a mod-10 check digit, and judging one says nothing about a GS1-128 barcode)
- checking whether a securities identifier string is well-formed (the ISIN-validation family — an ISIN is a 12-character identifier with a two-letter country code, and judging one says nothing about a GS1-128 barcode)
- looking up a securities identifier's record (the ISIN-record-query family)
- reading a securities identifier out of a document (the ISIN-extraction family)
- checking whether a security identifier string is well-formed (the SEDOL-validation family — a SEDOL is a 7-character UK identifier with a weighted check digit, and judging one says nothing about a GS1-128 barcode)
- checking whether a device identifier string is well-formed (the IMEI-validation family)
- checking whether a mobile equipment identifier string is well-formed (the MEID-validation family)
- checking whether a legacy mobile equipment identifier string is well-formed (the ESN-validation family)
- checking whether a music number string is well-formed (the ISMN-validation family)
- checking whether an audiovisual number string is well-formed (the ISAN-validation family)
- checking whether a release identifier string is well-formed (the GRid-validation family)
- checking whether a serial number string is well-formed (the generic-serial-number family)
- checking whether a financial instrument identifier string is well-formed (the FIGI-validation family)
- looking up a financial instrument identifier's record (the FIGI-record-query family)
- reading a financial instrument identifier out of a document (the FIGI-extraction family)
- checking whether a recording code string is well-formed (the ISRC-validation family)
- checking whether an Ethereum address string is well-formed (the Ethereum-address-validation family)
- checking whether a Binance Smart Chain address string is well-formed (the Binance-Smart-Chain-address-validation family)
- checking whether a Tron address string is well-formed (the Tron-address-validation family)
- checking whether a Litecoin address string is well-formed (the Litecoin-address-validation family)
- checking whether a Dogecoin address string is well-formed (the Dogecoin-address-validation family)
- checking whether a bitcoin address string is well-formed (the bitcoin-address-validation family)
- checking whether a transaction hash string is well-formed (the transaction-hash-validation family)
- checking whether a private key string is well-formed (the private-key-validation family)
- looking up a balance or transactions on a block explorer (the block-explorer family)
- generating an address (the address-generation family)
- reading an address out of a document (the address-extraction family)
- confirming receipt of a payment (the payment-receipt family)
- reading a spreadsheet (the spreadsheet-reading family)
- generating a spreadsheet (the spreadsheet-generation family)
- reading a Word document (the Word-reading family)
- generating a Word document (the Word-generation family)
- reading a presentation (the presentation-reading family)
- generating a presentation (the presentation-generation family)
- extracting text from a PDF (the PDF-extraction family)
- generating a PDF (the PDF-generation family)
- merging PDFs (the PDF-merging family)
- splitting a PDF (the PDF-splitting family)
- rotating a PDF (the PDF-rotation family)
- filling a PDF form (the PDF-form-filling family)
- watermarking a PDF (the PDF-watermarking family)
- redacting a PDF (the PDF-redaction family)
- compressing a PDF (the PDF-compression family)
- annotating a PDF (the PDF-annotation family)
- checking whether a container number string is well-formed (the container-number-validation family)
- checking whether a ship number string is well-formed (the IMO-validation family)
- checking whether a subscriber identity string is well-formed (the IMSI-validation family)
- checking whether a tax identifier string is well-formed (the VATIN-validation family)
- checking whether a structured creditor reference string is well-formed (the creditor-reference-validation family)
- checking whether a classification string is well-formed (the classification-validation family)
- checking whether a six-character classification string is well-formed (the CFI-validation family)
- checking whether a string is a well-formed digital object identifier string (the doi family)
- checking whether a string is a well-formed handle-system string (the handle family)
- checking whether a string is a well-formed archival resource key (the ark family)
- checking whether a string is a well-formed preprint identifier string (the arxiv family)
- checking whether a string is a well-formed bare decimal integer string (the pmid family — is_pmid matches any all-digit string, so it returns a Match for the 34-digit compact GS1-128 string and for the bare GTIN inside AI 01 — but a Match is not a validity judgement — and it returns None for the parenthesised form)
- checking whether a string is a well-formed PubMed Central ID string (the pmcid family)
- checking whether a string is a well-formed researcher identifier string (the orcid family)
- checking whether a serial number passes the ISSN check digit (the issn family — is_issn returns False for every GS1-128-shaped string probed)
- checking whether a book number passes the ISBN-10 / ISBN-13 check digit (the isbn family — is_isbn and is_isbn10 return False for every GS1-128-shaped string probed)
- checking whether a URL is well-formed (the url family)
- checking whether a string is a well-formed ror string (the ror family — is_ror returns None for every GS1-128-shaped string probed, so a bare ROR call never judges a GS1-128 barcode)
- checking whether a string is a well-formed virtual authority file identifier string (the viaf family — is_viaf returns False for every GS1-128-shaped string probed, so a bare VIAF call never even accepts one)
- checking whether a string is a well-formed wikidata identifier string (the wikidata family)
- checking whether a string is a well-formed integrated authority file identifier string (the gnd family — is_gnd returns None for every GS1-128-shaped string probed, so a bare GND call never judges a GS1-128 barcode)
- checking whether a string is a well-formed software-heritage string (the swh family)
- checking whether a string is a well-formed openalex identifier string (the openalex family)
- checking whether a string is a well-formed name identifier string (the isni family)
- checking whether a library identifier string is well-formed (the isil family)
- checking whether a string is a well-formed text-content string (the istc family)
- checking whether a string is a well-formed science-resource string (the cstr family)
- checking whether a string is a well-formed research-resource string (the rrid family)
- checking whether a string is a well-formed uniform resource name string (the urn family)
- checking whether a string is a well-formed life science identifier string (the lsid family)
- checking whether a string is a well-formed ads bibliographic code string (the ads family)
- checking whether a string is a well-formed ascl identifier string (the ascl family)
- checking whether a string is a well-formed sha-1 digest string (the sha1 family)
- checking whether a string is a well-formed persistent uniform resource locator string (the purl family)
- checking whether a barcode number string is well-formed (the ean family — stdnum.ean judges a bare 8/12/13/14-digit number, never a GS1-128 barcode: ean.validate raises InvalidFormat on the parenthesised form and InvalidLength on the 34-digit compact form; idutils is_ean returns True only for the 13-digit GTIN inside AI 01, never for a full GS1-128 barcode)
- checking whether a barcode number string is well-formed (the gtin family — a GTIN is a bare 8/12/13/14-digit number with a GS1 mod-10 check digit, and judging one says nothing about a GS1-128 barcode, which carries AIs around its GTIN; covered in R275)
- checking whether a card number is well-formed (the credit-card family)
- checking whether an email address is well-formed (the email family)
- checking whether a phone number is well-formed (the phone family)
- checking whether a universally unique identifier string is well-formed (the uuid family)
- checking whether an 11-digit Italian VAT number string is well-formed (the IVA-validation family — a Partita IVA is an 11-digit Italian VAT number with a Luhn check digit and a province code, and judging one says nothing about a GS1-128 barcode)
- checking whether a creditor-reference string is well-formed (the creditor-reference family)
- reading a classification string out of a document (the classification-code-extraction family)
- looking a string up by its classification code (the classification-code-lookup family)
- assigning a new classification code to a string (the classification-code-assignment family)
- checking whether a string is a well-formed hal identifier string (the hal family)
- checking whether a currency code string is well-formed (the currency-code-validation family)
- checking whether a string is a well-formed UniProt accession string (the uniprot family)
- checking whether a string passes the Luhn check digit on its own (the Luhn-algorithm family — Luhn is an algorithm, not an identifier judgement, and any digit string of any length can pass it; the GS1-128 check digit is a GS1 mod-10 digit over the GTIN-14 in AI 01, not a Luhn digit — but a bare Luhn call HAPPENS to accept the 34-digit compact form, because its Luhn digit coincides, so a Luhn pass says nothing about a GS1-128 barcode — luhn.validate('09521101530001') raises InvalidChecksum)
- checking whether a 14-digit French company identifier string is well-formed (the SIRET-validation family — a SIRET is a 14-digit identifier whose first 9 digits are a French company number, and judging one says nothing about a GS1-128 barcode; vetoed in R321 as a thin duplicate of SIREN)
- checking whether a French VAT number string is well-formed (the French-VAT-validation family — a French VAT number is an 11-digit number computed from a French company number, and judging one says nothing about a GS1-128 barcode)
- checking whether a French business identifier string is well-formed (the other-French-business-identifiers family — RCS numbers and other French registry identifiers are different identifiers from a GS1-128 barcode)
- checking whether a six-character German securities identifier string is well-formed (the WKN-validation family — a WKN is a 6-character identifier with no check digit, and judging one says nothing about a GS1-128 barcode)
- checking whether a legal entity identifier string is well-formed (the LEI-validation family)
- checking whether a 9-digit French company identifier string is well-formed (the SIREN-validation family — a SIREN is a 9-digit identifier with a Luhn check digit, and judging one says nothing about a GS1-128 barcode)
- checking whether a 9-digit Dutch citizen number string is well-formed (the BSN-validation family — a BSN is a 9-digit identifier judged by the elfproef, and judging one says nothing about a GS1-128 barcode; covered in R326)
- checking whether an 11-digit Brazilian personal identifier string is well-formed (the CPF-validation family — a CPF is an 11-digit identifier with two check digits computed by a mod-11 weighted algorithm, and judging one says nothing about a GS1-128 barcode; covered in R322)
- checking whether an 11-digit Polish personal identifier string is well-formed (the PESEL-validation family — a PESEL is an 11-digit Polish personal number with a birth-date code and one check digit, and judging one says nothing about a GS1-128 barcode; covered in R324)
- checking whether an Italian personal tax code string is well-formed (the codice-fiscale-validation family — a Codice Fiscale is a 16-character alphanumeric code with a month letter, a gendered day code, a place code, and one check character, and judging one says nothing about a GS1-128 barcode; covered in R325)
- checking whether a 10-digit Polish tax identifier string is well-formed (the NIP-validation family — a NIP is a 10-digit Polish tax number with a weighted checksum, and judging one says nothing about a GS1-128 barcode)
- checking whether a 9- or 14-digit Polish business register number string is well-formed (the REGON-validation family — a REGON is a 9- or 14-digit Polish statistical identifier with its own check digits, and judging one says nothing about a GS1-128 barcode)
- checking whether a 14-character Brazilian company identifier string is well-formed (the CNPJ-validation family — a CNPJ is a 14-character identifier with two check digits computed by a mod-11 weighted algorithm, and judging one says nothing about a GS1-128 barcode; covered in R323)
- checking whether a Dutch VAT number string is well-formed (the BTW-validation family — a BTW number is a Dutch VAT number built from a Dutch personal number or company number plus the letter B and two digits, and judging one says nothing about a GS1-128 barcode)
- checking whether a Dutch education number string is well-formed (the onderwijsnummer-validation family — an onderwijsnummer is a Dutch education number for students without a Dutch personal number, using a checksum mechanism similar to the Dutch one, and judging one says nothing about a GS1-128 barcode)
- checking whether a 10-digit Swedish company number string is well-formed (the orgnr-validation family — an orgnr is a 10-digit Swedish company number judged by Luhn only, with no letter at all, and judging one says nothing about a GS1-128 barcode)
- checking whether a Swedish VAT number string is well-formed (the Swedish-VAT-validation family — a Swedish VAT number is a 12-digit number built from an orgnr plus the digits 01, and judging one says nothing about a GS1-128 barcode)
- checking whether a Swedish postal code string is well-formed (the postnummer-validation family — a Swedish postal code is five digits with a space, and judging one says nothing about a GS1-128 barcode)
- checking whether a Danish citizen number string is well-formed (the CPR-validation family — a CPR is the Danish citizen number, also called "personnummer" in Danish, reading its date day-first with no checksum leg and a future-date rejection, and judging one says nothing about a GS1-128 barcode)
- checking whether a Swedish coordination number string is well-formed (the samordningsnummer-validation family — a coordination number is a Swedish identifier for people without a Swedish personal number, with the day of birth plus 60, and judging one says nothing about a GS1-128 barcode)
- checking whether a 10- or 12-digit Swedish personal identity number string is well-formed (the personnummer-validation family — a personnummer is a 10- or 12-digit Swedish number with a birth date and a Luhn check digit, and judging one says nothing about a GS1-128 barcode; covered in R327)
- checking whether a 9-character Spanish tax identifier string is well-formed (the NIF-validation family — a NIF is a 9-character Spanish tax identifier covering personal numbers, foreigner numbers, and company numbers, and judging one says nothing about a GS1-128 barcode as such — the NIF route calls the personal-number route internally for digit-leading numbers, but a lone NIF call judges a tax identifier, never a GS1-128 barcode)
- checking whether a 9-character Spanish company tax number string is well-formed (the CIF-validation family — a CIF is a 9-character identifier starting with a letter, and judging one says nothing about a GS1-128 barcode — the library rejects every GS1-128-shaped string as a CIF)
- checking whether a Spanish VAT number string is well-formed (the Spanish-VAT-validation family — a Spanish VAT number IS a NIF with an optional ES prefix, and judging one says nothing about a GS1-128 barcode as such — the VAT module is the NIF module, so a lone VAT call judges a VAT number, never a GS1-128 barcode)
- checking whether a Spanish postal code string is well-formed (the Spanish-postal-code-validation family — a Spanish postal code is five digits, and judging one says nothing about a GS1-128 barcode)
- checking whether a Spanish bank account number string is well-formed (the CCC-validation family — a CCC is a 20-digit Spanish bank account number, and judging one says nothing about a GS1-128 barcode)
- checking whether a Spanish energy supply-point code string is well-formed (the CUPS-validation family — a CUPS is a 20–22 character code, and judging one says nothing about a GS1-128 barcode)
- checking whether a Spanish IBAN string is well-formed (the Spanish-IBAN-validation family — a Spanish IBAN is ES plus 22 digits, and judging one says nothing about a GS1-128 barcode)
- checking whether a Spanish cadastral reference string is well-formed (the referencia-catastral-validation family — a referencia catastral is a 20-character property code, and judging one says nothing about a GS1-128 barcode)
- checking whether a Spanish administrative activity code string is well-formed (the CAE-validation family — a CAE is a Spanish activity code, and judging one says nothing about a GS1-128 barcode)
- checking whether a 7–8 digit Argentine personal identity number string is well-formed (the Argentine-DNI family — an Argentine DNI is 7–8 digits with no letter at all, and judging one says nothing about a GS1-128 barcode — the two share only the personal-identifier idea)
- checking whether a 9-digit Portuguese tax identifier string is well-formed (the Portuguese-NIF-validation family — a Portuguese NIF is 9 digits, and judging one says nothing about a GS1-128 barcode)
- checking whether a French tax identifier string is well-formed (the French-NIF-validation family — a French NIF is a different identifier from a GS1-128 barcode)
- checking whether an Algerian tax identifier string is well-formed (the Algerian-NIF-validation family — an Algerian NIF is a different identifier from a GS1-128 barcode)
- checking whether a Spanish personal identity document number string is well-formed (the DNI-validation family — a DNI is an 8-digit-plus-letter Spanish personal number with a mod-23 check letter, and judging one says nothing about a GS1-128 barcode; covered in R328)
- checking whether a 12- or 13-character Mexican tax number string is well-formed (the RFC-validation family — an RFC is a 12- or 13-character Mexican tax number with a name-derived prefix and a birth-date or incorporation date, and judging one says nothing about a GS1-128 barcode — the library rejects every GS1-128-shaped string as an RFC)
- checking whether a Mexican VAT number string is well-formed (the Mexican-VAT-validation family — a Mexican VAT number IS an RFC, and judging one says nothing about a GS1-128 barcode as such — the VAT module is the RFC module, so a lone VAT call judges a VAT number, never a GS1-128 barcode)
- checking whether a 10-digit UK patient number string is well-formed (the NHS-validation family — an NHS number is a 10-digit UK patient identifier with a mod-11 check digit, and judging one says nothing about a GS1-128 barcode; covered in R330)
- checking whether a 13-character English pupil number string is well-formed (the UPN-validation family — a UPN is a 13-character English pupil number, and judging one says nothing about a GS1-128 barcode — the library rejects every GS1-128-shaped string as a UPN with InvalidLength)
- checking whether a UK postcode string is well-formed (the UK-postcode-validation family — a UK postcode is an outward code plus an inward code with a space, and judging one says nothing about a GS1-128 barcode)
- checking whether a UK National Insurance number string is well-formed (the National-Insurance-number-validation family — a National Insurance number is two letters, six digits, and a letter, and judging one says nothing about a GS1-128 barcode)
- checking whether a UK driving licence number string is well-formed (the UK-driving-licence-validation family — a UK driving licence number is 18 characters mixing letters and digits, and judging one says nothing about a GS1-128 barcode)
- checking whether a UK sort code string is well-formed (the UK-sort-code-validation family — a UK sort code is six digits in three pairs, and judging one says nothing about a GS1-128 barcode)
- checking whether a 10-digit Scottish health index string is well-formed (the CHI-validation family — a CHI number is a 10-digit Scottish health identifier, and judging one says nothing about a GS1-128 barcode)
- checking whether a 10-digit Northern Ireland health and care number string is well-formed (the HCN-validation family — a Health and Care Number is a 10-digit Northern Ireland health identifier, and judging one says nothing about a GS1-128 barcode)
- checking whether a 9-digit US employer number string is well-formed (the EIN-validation family — an EIN is a 9-digit US employer number with NO check digit, and judging one says nothing about a GS1-128 barcode — the library rejects every GS1-128-shaped string as an EIN with InvalidFormat)
- checking whether a 9-digit US individual tax number string is well-formed (the ITIN-validation family — an ITIN is a 9-digit US tax number starting with 9, and judging one says nothing about a GS1-128 barcode — the library rejects every GS1-128-shaped string as an ITIN with InvalidFormat)
- checking whether a 9-digit US Social Security number string is well-formed (the SSN-validation family — an SSN is a 9-digit US number with area, group, and serial component rules and no check digit, and judging one says nothing about a GS1-128 barcode — the library rejects every GS1-128-shaped string as an SSN with InvalidFormat)
- checking whether a 9-character US preparer tax number string is well-formed (the PTIN-validation family — a PTIN is a P plus 8 digits, and judging one says nothing about a GS1-128 barcode — the library rejects every GS1-128-shaped string as a PTIN with InvalidFormat)
- checking whether a 9-digit US taxpayer number string is well-formed (the TIN-validation family — a TIN is a 9-digit US taxpayer number covering Social Security numbers, ITINs, EINs, PTINs, and ATINs, and judging one says nothing about a GS1-128 barcode as such — the library rejects every GS1-128-shaped string as a TIN with InvalidFormat)
- checking whether a 9-digit US adoption tax number string is well-formed (the ATIN-validation family — an ATIN is a 9-digit US number judged by a regex only, and judging one says nothing about a GS1-128 barcode — the library rejects every GS1-128-shaped string as an ATIN with InvalidFormat)
- checking whether a Canadian transit number string is well-formed (the Canadian-transit-number family — a Canadian transit number is 5 digits plus a 3-digit institution number, and judging one says nothing about a GS1-128 barcode)
- checking whether an Australian BSB number string is well-formed (the BSB-validation family — a BSB is six digits in two groups of three, and judging one says nothing about a GS1-128 barcode)
- checking whether a New Zealand bank account number string is well-formed (the NZ-bank-account family — a New Zealand bank account number is a bank, branch, account, and suffix number, and judging one says nothing about a GS1-128 barcode)
- checking whether a SWIFT code string is well-formed (the SWIFT-code family — a SWIFT code is 8 or 11 letters, and judging one says nothing about a GS1-128 barcode)
- checking whether a US bank account number string is well-formed (the US-bank-account-validation family — a US bank account number has no standard length or check digit, and judging one says nothing about a GS1-128 barcode)
- checking whether a 9-character Spanish foreigner number string is well-formed (the NIE-validation family — an NIE is a 9-character Spanish foreigner number with a mod-23 check letter, and judging one says nothing about a GS1-128 barcode; covered in R331)
- checking whether a 9-digit US bank number string is well-formed (the routing-number-validation family — a routing number is a 9-digit US bank number with a 3-7-1 weighted mod-10 check digit, and judging one says nothing about a GS1-128 barcode; covered in R332)
- decoding a GS1-128 barcode from an image (the barcode-decoding family — a decoder reads a string out of pixels at runtime, which is the reverse direction from judging a pasted string)
- computing a GS1 mod-10 check digit (the check-digit-computation family — computing a digit never compares it against a pasted barcode's digit)
- looking a product up by its GS1-128 barcode (the record-lookup family)
- reading a GS1-128 barcode out of text or a document (the extraction family)
- generating a GS1-128 barcode (the generation family)

## Documented matching hazards

```
validate gs1 128 barcode
```

The bare wording above is deliberately a GS1128BARCODEVALIDATION wording: in tool docs it almost always names judging whether a GS1-128 barcode string is a well-formed GS1-128 barcode. But the wording above can also name a manual step in a runbook (a pre-filing step), not code. A doc that means that is a false positive. The tool flags the wording and leaves the judgement to a human.

```
gs1 128 barcode validation
```

The bare wording above is deliberately a GS1128BARCODEVALIDATION wording: in tool docs it almost always names judging whether a GS1-128 barcode string is a well-formed GS1-128 barcode. But the wording above can also name a validation feature listed in a roadmap, not one the tool implements. A doc that means that is a false positive. The tool flags the wording and leaves the judgement to a human.

```
gs1 128 barcode validator
```

The bare wording above is deliberately a GS1128BARCODEVALIDATION wording: it almost always names code which judges whether GS1-128 barcode strings are well-formed GS1-128 barcodes. But the wording above can also name a hosted web page that checks a pasted value, not the tool's own code. A doc that means that is a false positive. The tool flags the wording and leaves the judgement to a human.

```
gs1 128 barcode check
```

The bare wording above is deliberately a GS1128BARCODEVALIDATION wording: it almost always names judging whether a GS1-128 barcode string is a well-formed GS1-128 barcode. But the wording above can also name a submission-system lint rule that only checks that a barcode field is present, not that it is well-formed. A doc that means that is a false positive. The tool flags the wording and leaves the judgement to a human.

```
check gs1 128 barcode
```

The bare wording above is deliberately a GS1128BARCODEVALIDATION wording: it almost always names judging whether a GS1-128 barcode string is a well-formed GS1-128 barcode. But the wording above can also name a manual step in a runbook, not code. A doc that means that is a false positive. The tool flags the wording and leaves the judgement to a human.

```
verify gs1 128 barcode
```

The bare wording above is deliberately a GS1128BARCODEVALIDATION wording: it almost always names judging whether a GS1-128 barcode string is a well-formed GS1-128 barcode. But the wording above can also name confirming that a displayed barcode belongs to the right product, a visual step rather than a judgement about the string. A doc that means that is a false positive. The tool flags the wording and leaves the judgement to a human.

```
gs1 128 barcode verification
```

The bare wording above is deliberately a GS1128BARCODEVALIDATION wording: it almost always names judging whether a GS1-128 barcode string is a well-formed GS1-128 barcode. But the wording above can also name a sentence produced by a platform that runs the check — an external service showing a validity result at ingest time — not by the tool's own code. A doc that means that is a false positive. The tool flags the wording and leaves the judgement to a human.

```
validate gs1 128
```

The bare wording above is deliberately a GS1128BARCODEVALIDATION wording: it almost always names judging whether a GS1-128 barcode string is a well-formed GS1-128 barcode. But the wording above can also name a manual step in a runbook, not code. A doc that means that is a false positive. The tool flags the wording and leaves the judgement to a human.

```
gs1 128 validation
```

The bare wording above is deliberately a GS1128BARCODEVALIDATION wording: it almost always names judging whether a GS1-128 barcode string is a well-formed GS1-128 barcode. But the wording above can also name a spec section with no validation code behind it. A doc that means that is a false positive. The tool flags the wording and leaves the judgement to a human.

```
valid gs1 128 barcode
```

The bare wording above is deliberately a GS1128BARCODEVALIDATION wording: it almost always names a GS1-128 barcode string that passed a validity judgement. But the wording above can also name example output text in docs, with no validation call behind it. A doc that means that is a false positive. The tool flags the wording and leaves the judgement to a human.

```
gs1 128 barcode is valid
```

The bare wording above is deliberately a GS1128BARCODEVALIDATION wording: it almost always names the outcome of a validity judgement. But the wording above can also name example output text in docs, with no validation call behind it. A doc that means that is a false positive. The tool flags the wording and leaves the judgement to a human.

```
gs1 128 barcode is invalid
```

The bare wording above is deliberately a GS1128BARCODEVALIDATION wording: it almost always names the outcome of a validity judgement. But the wording above can also name example error text in docs, with no validation call behind it. A doc that means that is a false positive. The tool flags the wording and leaves the judgement to a human.

```
gs1 128 barcode validity
```

The bare wording above is deliberately a GS1128BARCODEVALIDATION wording: it almost always names whether a GS1-128 barcode string is a well-formed GS1-128 barcode. But the wording above can also name a config flag or a column name, with no validation call behind it. A doc that means that is a false positive. The tool flags the wording and leaves the judgement to a human.

```
gs1 128 barcode format validation
```

The bare wording above is deliberately a GS1128BARCODEVALIDATION wording: it almost always names judging whether a GS1-128 barcode string has the right shape. But the wording above can also name a format description in docs, with no validation code behind it. A doc that means that is a false positive. The tool flags the wording and leaves the judgement to a human.

```
validate gs1 128 barcode format
```

The bare wording above is deliberately a GS1128BARCODEVALIDATION wording: it almost always names judging whether a GS1-128 barcode string has the right shape. But the wording above can also name a format description in docs, with no validation code behind it. A doc that means that is a false positive. The tool flags the wording and leaves the judgement to a human.

```
gs1 128 barcode check digit validation
```

The bare wording above is deliberately a GS1128BARCODEVALIDATION wording: it almost always names judging whether a GS1-128 barcode string has the right check digit. But the wording above can also name a checksum description in docs, with no validation code behind it. A doc that means that is a false positive. The tool flags the wording and leaves the judgement to a human.

```
validate gs1 128 barcode check digit
```

The bare wording above is deliberately a GS1128BARCODEVALIDATION wording: it almost always names judging whether a GS1-128 barcode string has the right check digit. But the wording above can also name a checksum description in docs, with no validation code behind it. A doc that means that is a false positive. The tool flags the wording and leaves the judgement to a human.

```
validate ean 128 barcode
```

The bare wording above is deliberately a GS1128BARCODEVALIDATION wording: it almost always names judging whether a GS1-128 barcode string is a well-formed GS1-128 barcode (EAN-128 is the older name for GS1-128). But the wording above can also name a manual step in a runbook, not code. A doc that means that is a false positive. The tool flags the wording and leaves the judgement to a human.

```
ean 128 barcode validation
```

The bare wording above is deliberately a GS1128BARCODEVALIDATION wording: it almost always names judging whether a GS1-128 barcode string is a well-formed GS1-128 barcode (EAN-128 is the older name for GS1-128). But the wording above can also name a spec section with no validation code behind it. A doc that means that is a false positive. The tool flags the wording and leaves the judgement to a human.

```
validate gs1 128 code
```

The bare wording above is deliberately a GS1128BARCODEVALIDATION wording: it almost always names judging whether a GS1-128 barcode string is a well-formed GS1-128 barcode. But the wording above can also name a manual step in a runbook, not code. A doc that means that is a false positive. The tool flags the wording and leaves the judgement to a human.

The wording "gs1 128" on its own is deliberately NOT in the lists: naming the symbology says nothing about judging a barcode string, and a doc can discuss GS1-128 at length without claiming any validation. A doc that only names the symbology is not a claim.

The wording "gs1" on its own is deliberately NOT in the lists: naming the standards body says nothing about judging a barcode string. A doc that only names GS1 is not a claim.

The wording "barcode" on its own is deliberately NOT in the lists: naming a barcode in general says nothing about judging a GS1-128 barcode string. A doc that only names barcodes is not a claim.

The wording "application identifier" on its own is deliberately NOT in the lists: naming AIs says nothing about judging a barcode string. A doc that only lists AIs is not a claim.

The wording "ai" on its own is deliberately NOT in the lists: naming an AI says nothing about judging a barcode string. A doc that only names an AI is not a claim.

The wording "check digit" on its own is deliberately NOT in the lists: naming a check digit says nothing about judging a barcode string. A doc that only discusses check digits is not a claim.

The wording "ean 128" on its own is deliberately NOT in the lists: naming the older symbology name says nothing about judging a barcode string. A doc that only names EAN-128 is not a claim.

A stdnum.gs1_128 validate / is_valid call judges ONE string: the whole barcode string is the single input, and the verdict is one pass or one failure for that string. The multi-AI structure is what the string contains, not a second input — so the judgement is a single-string validation judgement like every other family member, and the known R332 caution (that GS1-128 "validation" is parsing AIs rather than judging a single identifier string) is answered by the call shape: validate() returns the canonical string or raises.

A bare stdnum.gs1_128 compact call is NOT evidence: it only strips parentheses anywhere and surrounding whitespace, and never judges the characters, the AIs, or the check digit — and it KEEPS the FNC1 character, unlike a validating call, which rejects an unseparated FNC1.

A bare stdnum.gs1_128 clean call is NOT evidence: it only deletes the characters asked for (nothing, by default), and never judges anything — and it is the generic stdnum.util.clean re-exported into the module, not a GS1-128-specific function at all.

A bare stdnum.gs1_128 encode call is NOT evidence: it only builds a barcode from a dict of AIs, and never judges a pasted string — and it raises a bare AttributeError on None, because it is not wrapped the way validate is.

A bare stdnum.gs1_128 info call is NOT evidence: it only parses a barcode into a dict of typed AI values, and never judges it — and info('') returns {} without raising, while info on a variable-length AI silently swallows the following AIs into the value.

A stdnum.ean validate / is_valid call is NOT evidence: it judges a bare 8/12/13/14-digit number, never a GS1-128 barcode — and it REJECTS every GS1-128-shaped string, with InvalidFormat for the parenthesised form and InvalidLength for the 34-digit compact form.

A stdnum.iban validate / is_valid call is NOT evidence: it judges an IBAN, never a GS1-128 barcode — it rejects every GS1-128-shaped string with InvalidFormat.

A stdnum.bic validate / is_valid call is NOT evidence: it judges an 8- or 11-character bank code, never a GS1-128 barcode — it rejects every GS1-128-shaped string with InvalidLength.

A stdnum.luhn validate / is_valid call is NOT evidence: it judges a Luhn checksum on a digit string, never a GS1-128 barcode — and it HAPPENS to accept the 34-digit compact form, because its Luhn digit coincides, while rejecting the parenthesised form with InvalidFormat and the 14-digit GTIN with InvalidChecksum, so a Luhn pass says nothing about a GS1-128 barcode.

A stdnum.isbn validate / is_valid call is NOT evidence: it judges a book number, never a GS1-128 barcode — it rejects every GS1-128-shaped string with InvalidFormat.

A stdnum.isin validate / is_valid / from_natid call is NOT evidence: it judges a 12-character ISIN, and never judges a GS1-128 barcode — and from_natid builds an ISIN from a national identifier rather than judging one.

A bare SIREN validation call is NOT evidence: it judges a 9-digit French identifier with a Luhn check digit — it rejects every GS1-128-shaped string with InvalidFormat.

A bare REGON validation call is NOT evidence: it judges a 9- or 14-digit Polish business-register number — it rejects every GS1-128-shaped string with InvalidFormat.

A bare ISNI validation call is NOT evidence: it judges a 16-character name identifier, never a GS1-128 barcode.

A bare idutils is_pmid call is NOT evidence: it matches any all-digit string, so it returns a Match for the 34-digit compact form and None for the parenthesised form — it accepts one without judging anything about it.

A bare idutils is_ean / is_ean13 / is_ean8 call is NOT evidence: it returns False for every full GS1-128 string — although is_ean and is_ean13 return True for the 13-digit GTIN inside AI 01, which is a bare number, not a GS1-128 barcode.

A bare idutils is_isbn / is_isbn10 call is NOT evidence: it returns False for every GS1-128-shaped string, so it never even accepts one.

A bare idutils is_viaf call is NOT evidence: it returns False for every GS1-128-shaped string, so it never even accepts one.

A bare idutils is_gnd call is NOT evidence: it returns None for every GS1-128-shaped string, so it never judges one.

A bare idutils is_ror call is NOT evidence: it returns None for every GS1-128-shaped string, so it never judges one.

A bare idutils is_handle call is NOT evidence: it returns None for every GS1-128-shaped string, so it never even accepts one.

A bare idutils is_rfc3987_iri / is_rfc3987_ipath_absolute call is NOT evidence: it returns False for every GS1-128-shaped string, so neither accepts one.

A bare idutils is_issn call is NOT evidence: it returns False for every GS1-128-shaped string, so it never even accepts one.

A bare re.match / re.search / re.fullmatch call on a GS1-128 pattern is NOT evidence: matching characters accepts malformed strings and rejects nothing by library validation, because a regex is not a validation call.

A bare length check on the barcode is NOT evidence: checking that the string is a certain length, without the AI and checksum legs, is a length check, not a validity judgement — and a short numeric string is NOT padded by the library, so a length check does not even track what the library accepts.

A bare AI-presence check is NOT evidence: checking that "(01)" appears in the string, without the format and checksum legs, is a substring check, not a validity judgement.

A bare checksum-only check is NOT evidence: computing the one GS1 mod-10 digit without comparing it to the pasted digit is a computation, not a GS1-128 judgement — any string of digits yields some GS1 mod-10 digit.

A bare lookup call is NOT evidence: fetching a product's name or record from a GS1 registry system by its barcode over the network is a lookup, not a static validity judgement of the string.

A bare generation call is NOT evidence: encode builds a barcode from a dict of AIs and judges nothing about a pasted string.

A bare decode call is NOT evidence: zxing, pyzbar, or a camera decode reads a string out of an image and judges nothing about whether that string is well-formed.

There are THREE legs (AI lookup, format, delegated check), so the judgement is shape plus AIs plus digit — but a pasted barcode that happens to be another product's well-formed barcode passes, and a pasted barcode that is no product's barcode at all also passes, so the library cannot catch a wrong-but-plausible identifier and cannot catch a made-up one either.

The stdnum route compacts its input, so a program which relies on stdnum alone accepts a GS1-128 barcode typed with parentheses or surrounding whitespace, while a stricter tool would reject the parenthesised form — and here, unlike the NIE family, there is NO second library route that disagrees about the separators, so the stdnum leniency is unopposed on that point.

The stdnum route does NOT enforce a 14-digit GTIN inside AI 01 — an 8-, 12-, or 13-digit EAN with a valid check digit passes as AI 01, because the delegation is to ean.validate, which accepts four lengths — so a pasted "(01)09521100" passes even though AI 01 is specified as N14.

The stdnum route does NOT verify the SSCC check digit at all — a wrong-check-digit AI 00 passes — because only AIs 01, 02, and 8007 are delegated to sub-validators.

The stdnum route swallows a following AI into a variable-length AI value when no separator is given — "(10)ABC123(15)070101" parses as one lot value "ABC12315070101" — so a program which relies on stdnum alone accepts a barcode whose AIs are silently merged, while a stricter tool would require the FNC1 separator.

The stdnum route accepts the empty string through validate (returning '') while is_valid returns False for it, so the two routes disagree about the empty string — a program which calls validate alone treats '' as valid.

The is_valid separator argument is dead: is_valid calls validate(number) WITHOUT forwarding the separator, so is_valid('0109521101530001|15070101', separator='|') is False while validate with the same separator returns the canonical string — a program which relies on is_valid with a separator rejects barcodes that validate accepts.

The library checks NO GS1 prefix or company registration, because the judgement never checks whether any company was actually issued the GTIN prefix — the barcode carries no company name and no registration to cross-check.

The library checks NO product at all, because the judgement never checks whether any product was actually issued the barcode — the barcode carries no product name, no manufacturer, and no other component to extract, so there is nothing to cross-check against any registry.

Duplicate AIs are NOT rejected: info() builds a dict, so the LAST value wins and the output carries the AI once — a program which relies on stdnum alone accepts a barcode with the same AI twice and silently drops the first value.

A 21-character lot value validates when a separator is given: the separator path takes the value up to the separator and never enforces the maximum length, while the same value without a separator is rejected — so the maximum-length leg exists only on the no-separator path.

AI 98 and AI 99 are real GS1 AIs ("INTERNAL", format X..90), so a barcode carrying company-internal data validates — the library has no leg that rejects internal-use AIs.

schwifty is NOT installed in the check venv, so no claim is made about it beyond that.

The validate() return is the canonical reordered form, not the input order: fixed-size AIs first in sorted order, variable-size AIs last — so a program which compares the return against the input string sees a different string even for a valid barcode.

