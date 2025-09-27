from dataclasses import dataclass
from typing import Optional


@dataclass
class VocabEntry:
    greek_full: str
    greek_nominative: str
    ascii_basename: str
    primary_english: Optional[str] = None
    all_definitions: Optional[str] = None
    # Review-time controls
    prompt_override: Optional[str] = None  # user-specified custom prompt
    prompt_used: Optional[str] = None      # prompt used to generate current image
