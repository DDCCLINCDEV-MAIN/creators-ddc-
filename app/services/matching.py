import re
from dataclasses import dataclass

_USERNAME_CHARS = r"A-Za-z0-9_."


def _boundary_pattern(token: str, prefix: str) -> re.Pattern:
    escaped = re.escape(token)
    return re.compile(
        rf"(?<![{_USERNAME_CHARS}]){re.escape(prefix)}{escaped}(?![{_USERNAME_CHARS}])",
        re.IGNORECASE,
    )


@dataclass
class MatchResult:
    matched_mention: str | None
    matched_hashtags: list[str]

    @property
    def matched(self) -> bool:
        return bool(self.matched_mention or self.matched_hashtags)


def compute_matches(caption: str | None, mentions: list[str], hashtags: list[str]) -> MatchResult:
    if not caption:
        return MatchResult(matched_mention=None, matched_hashtags=[])

    matched_mention = None
    for mention in mentions:
        if _boundary_pattern(mention, "@").search(caption):
            matched_mention = mention.lower()
            break

    matched_hashtags = []
    for hashtag in hashtags:
        if _boundary_pattern(hashtag, "#").search(caption):
            matched_hashtags.append(hashtag.lower())

    return MatchResult(matched_mention=matched_mention, matched_hashtags=matched_hashtags)
