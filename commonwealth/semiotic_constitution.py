"""Advisory review of classified evidence for a fixed, externally supplied duty."""
from dataclasses import dataclass
from enum import Enum
from .scoped_receipt import Claim, Evidence, Review, still_owed


class Kind(Enum):
    PROMISE = 'promise'
    RECORD = 'record'
    PRICE = 'price'
    MEASURE = 'measure'
    RECEIPT = 'receipt'


@dataclass(frozen=True)
class Item:
    kind: Kind
    evidence: Evidence


def owed(phase: str, target: Claim, review: Review | None, items) -> bool:
    """Only evidence of receipt can satisfy the receipt requirement.
    The custodian must register contrary material in the review before calling.
    A receipt is evidence of the specified result, not a generic signed form.
    """
    if type(items) not in (tuple, list):
        return True
    receipts = (i.evidence for i in items
                if type(i) is Item and i.kind is Kind.RECEIPT)
    return still_owed(phase, target, review, receipts)
