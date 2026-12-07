"""Exchange names as DSP reports write them → the domain that exchange uses in ads.txt.

A DSP report says "Index Exchange"; an ads.txt file says ``indexexchange.com``. Only widely known
public exchanges are listed. Pass ``exchange_map`` to a tool to add or override entries.
"""

from __future__ import annotations

import re

KNOWN: dict[str, str] = {
    "google ad manager": "google.com",
    "google adx": "google.com",
    "google ad exchange": "google.com",
    "authorized buyers": "google.com",
    "adx": "google.com",
    "google": "google.com",
    "magnite": "rubiconproject.com",
    "magnite dv": "rubiconproject.com",
    "rubicon": "rubiconproject.com",
    "rubicon project": "rubiconproject.com",
    "pubmatic": "pubmatic.com",
    "openx": "openx.com",
    "index exchange": "indexexchange.com",
    "index": "indexexchange.com",
    "xandr": "appnexus.com",
    "xandr monetize": "appnexus.com",
    "microsoft monetize": "appnexus.com",
    "appnexus": "appnexus.com",
    "triplelift": "triplelift.com",
    "sovrn": "sovrn.com",
    "sharethrough": "sharethrough.com",
    "freewheel": "freewheel.tv",
    "smaato": "smaato.com",
    "inmobi": "inmobi.com",
    "yahoo": "yahoo.com",
    "equativ": "smartadserver.com",
    "smart adserver": "smartadserver.com",
    "media net": "media.net",
    "gumgum": "gumgum.com",
    "teads": "teads.tv",
    "33across": "33across.com",
    "kargo": "kargo.com",
    "springserve": "springserve.com",
    "amazon publisher services": "aps.amazon.com",
    "improve digital": "improvedigital.com",
    "adform": "adform.com",
    "onetag": "onetag.com",
    "yieldmo": "yieldmo.com",
    "criteo": "criteo.com",
    "taboola": "taboola.com",
    "outbrain": "outbrain.com",
    "loopme": "loopme.com",
    "beachfront": "beachfront.com",
}

_DOMAIN = re.compile(r"^(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z][a-z0-9-]{1,23}$")


def is_domain(value: str) -> bool:
    return bool(_DOMAIN.match(value.strip().lower()))


def site_domain(value: str) -> str | None:
    """The host of a site value ("https://www.acme-news.example/page" → "acme-news.example"), or None
    when it is an app (a bundle ID or a numeric store ID), which has no ads.txt on a site."""
    v = value.strip().lower()
    v = re.sub(r"^[a-z]+://", "", v).split("/", 1)[0].split(":", 1)[0]
    v = v.removeprefix("www.")
    if not is_domain(v) or (
        re.fullmatch(r"(com|net|org|io|tv|air|de|uk|jp)\.[a-z0-9_.]+", v) and v.count(".") >= 2
    ):
        return None
    return v


def exchange_domain(name: str, extra: dict[str, str] | None = None) -> str | None:
    """The ads.txt domain for an exchange name, or None when it is not known."""
    raw = name.strip().lower()
    if not raw:
        return None
    key = re.sub(r"[^a-z0-9]+", " ", raw).strip()
    for table in (extra or {}, KNOWN):
        for k, v in table.items():
            if re.sub(r"[^a-z0-9]+", " ", k.lower()).strip() == key:
                return v.strip().lower()
    if is_domain(raw):
        return raw.removeprefix("www.")
    return None
