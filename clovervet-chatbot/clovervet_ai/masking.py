"""Masking data pribadi sebelum teks dikirim ke Gemini.

Free tier Gemini memakai konten request untuk meningkatkan produk Google, jadi
nama pemilik dan nomor HP tidak boleh ikut terkirim. Lapisan:
  1. pola (nomor HP, email, deret angka panjang)
  2. frasa perkenalan ("nama saya X", "atas nama X")
  3. giliran data pemilik tidak pernah dikirim ke Gemini (diatur engine)
  4. nama yang sudah diketahui sesi diganti token
  5. penjaga keluaran: payload dicek ulang sebelum dikirim
"""
from __future__ import annotations

import re

_PHONE_RX = re.compile(r"(?:\+?62|\b0)\s?8[\d\s\-.]{7,14}\d")
_EMAIL_RX = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
_ADDRESS_RX = re.compile(
    r"\b("
    r"alamat(?:\s+(?:saya|aku|rumah|lengkap))?"
    r"|jalan|jl\.?"
    r"|gang|gg\.?"
    r"|perumahan|perum|komplek|kompleks"
    r"|kampung|kp\.?"
    r"|dusun|desa|kelurahan|kecamatan"
    r")\s*[:=]?\s*(.+)",
    re.I
)
_LONG_NUM_RX = re.compile(r"\b\d{8,}\b")
_INTRO_RX = re.compile(
    r"\b(nama (?:saya|aku|pemilik(?:nya)?)(?: adalah)?|atas nama|namaku|saya|aku)\s+"
    r"([A-Z][a-zA-Z'\-]+(?:\s+[A-Z][a-zA-Z'\-]+){0,3})"
)


class PIIMasker:
    def __init__(self, known_names: list[str] | None = None):
        self.mapping: dict[str, str] = {}
        self.known_names = [n for n in (known_names or []) if n and len(n) >= 2]

    def _token(self, kind: str, value: str) -> str:
        for tok, val in self.mapping.items():
            if val == value and tok.startswith(f"[{kind}_"):
                return tok
        n = sum(1 for t in self.mapping if t.startswith(f"[{kind}_")) + 1
        tok = f"[{kind}_{n}]"
        self.mapping[tok] = value
        return tok

    def mask(self, text: str) -> str:
        t = text or ""
        t = _EMAIL_RX.sub(lambda m: self._token("EMAIL", m.group(0)), t)
        t = _ADDRESS_RX.sub(
            lambda m: f"{m.group(1)} {self._token('ADDRESS', m.group(2).strip())}",
            t
        )
        t = _PHONE_RX.sub(lambda m: self._token("PHONE", m.group(0).strip()), t)
        t = _LONG_NUM_RX.sub(lambda m: self._token("NUM", m.group(0)), t)
        t = _INTRO_RX.sub(lambda m: f"{m.group(1)} {self._token('NAME', m.group(2))}", t)
        for name in sorted(self.known_names, key=len, reverse=True):
            t = re.sub(rf"\b{re.escape(name)}\b", lambda m: self._token("NAME", m.group(0)), t, flags=re.I)
        return t


def assert_no_pii(payload: str, sensitive_values: list[str]) -> None:
    """Penjaga keluaran sebelum teks dikirim ke Gemini."""

    address_match = _ADDRESS_RX.search(payload)
    address_unmasked = (
        address_match is not None
        and not re.fullmatch(
            r"\[ADDRESS_\d+\]",
            address_match.group(2).strip()
        )
    )

    if _PHONE_RX.search(payload) or _EMAIL_RX.search(payload) or address_unmasked:
        raise ValueError("Payload ke Gemini masih memuat data pribadi")

    low = payload.lower()
    for v in sensitive_values:
        if v and len(v) >= 3 and v.lower() in low:
            raise ValueError("Payload ke Gemini masih memuat data pribadi sesi")