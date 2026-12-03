"""Redactor shared by logs, commits and bundles.

Emails, phones, card numbers (Luhn checked) and secrets come from patterns and work
without the model. Names and street addresses come from Presidio with the pinned
spaCy model, on CPU. If Presidio or the model is missing the redactor raises
`RedactorUnavailableError`; it never skips names silently.
"""

import re
from collections.abc import Iterable
from functools import lru_cache
from importlib import metadata

from contract.hashing import content_hash
from contract.scanner import scanner_hash, secret_spans

REDACTOR_VERSION = "1"
MODEL_NAME = "en_core_web_sm"
MODEL_VERSION = "3.8.0"

MARKS = {
    "email": "[email removed]",
    "phone": "[phone removed]",
    "card": "[card removed]",
    "secret": "[secret removed]",
    "name": "[name removed]",
    "address": "[address removed]",
}
# Which Presidio entity becomes which mark.
ENTITY_MAPPING = {"PERSON": "name", "STREET_ADDRESS": "address"}
# When spans overlap, the earlier kind wins.
_PRIORITY = ("secret", "email", "card", "address", "phone", "name")

_STREET_WORDS = (
    r"(?i:Street|St|Avenue|Ave|Road|Rd|Boulevard|Blvd|Lane|Ln|Drive|Dr|Court|Ct|Way|"
    r"Place|Pl|Terrace|Close|Crescent)"
)
STREET_ADDRESS_REGEX = (
    r"\b\d{1,6}[A-Za-z]?\s+(?:[A-Z][A-Za-z'.-]*\s+){1,3}" + _STREET_WORDS + r"\b"
)
STREET_ADDRESS_SCORE = 0.6
SCORE_THRESHOLD = 0.5

EMAIL_REGEX = r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}"
CARD_REGEX = r"(?<!\d)(?:\d[ -]?){12,18}\d(?!\d)"
PHONE_REGEX = r"(?<![\w.])\+?\(?\d[\d ().-]{7,18}\d(?!\w)"
CARD_DIGITS = (13, 19)
PHONE_DIGITS = (10, 15)

_EMAIL = re.compile(EMAIL_REGEX)
_CARD = re.compile(CARD_REGEX)
_PHONE = re.compile(PHONE_REGEX)


class RedactorUnavailableError(RuntimeError):
    """Presidio or the pinned spaCy model cannot be used; nothing was redacted."""


def luhn_ok(digits: str) -> bool:
    total = 0
    for index, char in enumerate(reversed(digits)):
        digit = int(char)
        if index % 2:
            digit = digit * 2 - 9 if digit > 4 else digit * 2
        total += digit
    return total % 10 == 0


def _pattern_spans(text: str) -> list[tuple[str, int, int]]:
    spans = [("secret", s, e) for _, s, e in secret_spans(text)]
    spans += [("email", m.start(), m.end()) for m in _EMAIL.finditer(text)]
    for match in _CARD.finditer(text):
        digits = re.sub(r"\D", "", match.group())
        if CARD_DIGITS[0] <= len(digits) <= CARD_DIGITS[1] and luhn_ok(digits):
            spans.append(("card", match.start(), match.end()))
    for match in _PHONE.finditer(text):
        digits = re.sub(r"\D", "", match.group())
        if not PHONE_DIGITS[0] <= len(digits) <= PHONE_DIGITS[1]:
            continue
        if luhn_ok(digits) and len(digits) >= CARD_DIGITS[0]:
            continue
        spans.append(("phone", match.start(), match.end()))
    return spans


@lru_cache(maxsize=1)
def _engine():
    try:
        import spacy.util
        from presidio_analyzer import AnalyzerEngine, Pattern, PatternRecognizer, RecognizerRegistry
        from presidio_analyzer.nlp_engine import NlpEngineProvider
        from presidio_analyzer.predefined_recognizers import SpacyRecognizer

        # Presidio would try to download a missing model; refuse instead.
        if not spacy.util.is_package(MODEL_NAME):
            raise RedactorUnavailableError(f"spaCy model {MODEL_NAME} is not installed")
        installed = metadata.version(MODEL_NAME.replace("_", "-"))
        if installed != MODEL_VERSION:
            raise RedactorUnavailableError(
                f"spaCy model {MODEL_NAME} is {installed}, expected {MODEL_VERSION}"
            )
        nlp = NlpEngineProvider(
            nlp_configuration={
                "nlp_engine_name": "spacy",
                "models": [{"lang_code": "en", "model_name": MODEL_NAME}],
            }
        ).create_engine()
        registry = RecognizerRegistry(supported_languages=["en"])
        registry.add_recognizer(SpacyRecognizer(supported_entities=["PERSON"]))
        registry.add_recognizer(
            PatternRecognizer(
                supported_entity="STREET_ADDRESS",
                patterns=[Pattern("street-address", STREET_ADDRESS_REGEX, STREET_ADDRESS_SCORE)],
                supported_language="en",
                global_regex_flags=re.MULTILINE,
            )
        )
        return AnalyzerEngine(
            nlp_engine=nlp, registry=registry, supported_languages=["en"], default_score_threshold=SCORE_THRESHOLD
        )
    except RedactorUnavailableError:
        raise
    except Exception as error:  # missing library, bad model, any load failure
        raise RedactorUnavailableError(f"redactor engine cannot load: {type(error).__name__}") from None


def _presidio_spans(text: str) -> list[tuple[str, int, int]]:
    engine = _engine()
    try:
        results = engine.analyze(text=text, language="en", entities=list(ENTITY_MAPPING))
    except Exception as error:
        raise RedactorUnavailableError(f"redactor engine failed: {type(error).__name__}") from None
    return [(ENTITY_MAPPING[r.entity_type], r.start, r.end) for r in results]


def redact(text: str, keep: Iterable[str] = ()) -> str:
    """Replace each personal item and secret with its typed mark.

    `keep` is a list of exact strings (any case) that stay as they are.
    """
    if not isinstance(text, str):
        raise TypeError("redact needs text")
    kept = {item.casefold() for item in keep}
    _engine()  # fail closed even when there is nothing to scan
    spans = _presidio_spans(text) if text.strip() else []
    spans = [*spans, *_pattern_spans(text)]
    spans = [s for s in spans if text[s[1] : s[2]].casefold() not in kept]
    spans.sort(key=lambda s: (_PRIORITY.index(s[0]), -(s[2] - s[1]), s[1]))
    taken: list[tuple[str, int, int]] = []
    for kind, start, end in spans:
        if all(end <= s or start >= e for _, s, e in taken):
            taken.append((kind, start, end))
    for kind, start, end in sorted(taken, key=lambda s: -s[1]):
        text = text[:start] + MARKS[kind] + text[end:]
    return text


def redactor_hash() -> str:
    def version(name: str) -> str:
        try:
            return metadata.version(name)
        except metadata.PackageNotFoundError:
            return "missing"

    return content_hash(
        {
            "version": REDACTOR_VERSION,
            "scanner": scanner_hash(),
            "marks": MARKS,
            "entity_mapping": ENTITY_MAPPING,
            "priority": list(_PRIORITY),
            "patterns": {
                "email": EMAIL_REGEX,
                "card": CARD_REGEX,
                "card_digits": list(CARD_DIGITS),
                "phone": PHONE_REGEX,
                "phone_digits": list(PHONE_DIGITS),
                "street_address": STREET_ADDRESS_REGEX,
                "street_address_score": STREET_ADDRESS_SCORE,
            },
            "score_threshold": SCORE_THRESHOLD,
            "libraries": {
                "presidio-analyzer": version("presidio-analyzer"),
                "spacy": version("spacy"),
            },
            "model": {"name": MODEL_NAME, "version": MODEL_VERSION, "installed": version("en-core-web-sm")},
        }
    )
