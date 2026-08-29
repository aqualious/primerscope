"""
PrimerScope - Sequence Normalizer & IUPAC Module
"""
from typing import Dict, List, Set, Tuple, Any

# IUPAC Degenerate base mappings
IUPAC_MAP: Dict[str, Set[str]] = {
    "A": {"A"},
    "C": {"C"},
    "G": {"G"},
    "T": {"T"},
    "R": {"A", "G"},       # puRine
    "Y": {"C", "T"},       # pYrimidine
    "S": {"G", "C"},       # Strong
    "W": {"A", "T"},       # Weak
    "K": {"G", "T"},       # Keto
    "M": {"A", "C"},       # aMino
    "B": {"C", "G", "T"},  # not A
    "D": {"A", "G", "T"},  # not C
    "H": {"A", "C", "T"},  # not G
    "V": {"A", "C", "G"},  # not T
    "N": {"A", "C", "G", "T"},  # aNy
}

# Standard complement mapping including IUPAC
COMPLEMENT_MAP: Dict[str, str] = {
    "A": "T", "T": "A", "C": "G", "G": "C",
    "R": "Y", "Y": "R", "S": "S", "W": "W",
    "K": "M", "M": "K", "B": "V", "V": "B",
    "D": "H", "H": "D", "N": "N",
}

VALID_IUPAC_CHARS = set(IUPAC_MAP.keys())


def normalize_sequence(raw_seq: str) -> Tuple[str, List[str], List[Dict[str, Any]]]:
    """
    配列を正規化し、変更点や警告・無効文字を返す。
    
    Returns:
        (normalized_seq, warnings, invalid_chars)
    """
    warnings: List[str] = []
    invalid_chars: List[Dict[str, Any]] = []
    
    if not raw_seq:
        return "", ["配列が入力されていません。"], []

    # Check for whitespace/newlines
    cleaned = "".join(raw_seq.split())
    if len(cleaned) != len(raw_seq):
        warnings.append("空白・改行文字を除去しました。")

    # Check for RNA notation 'U'
    upper_seq = cleaned.upper()
    if "U" in upper_seq:
        warnings.append("RNA塩基 'U' を DNA塩基 'T' に変換しました。")
        upper_seq = upper_seq.replace("U", "T")

    normalized_chars = []
    for idx, char in enumerate(upper_seq):
        if char in VALID_IUPAC_CHARS:
            normalized_chars.append(char)
        else:
            invalid_chars.append({
                "position": idx + 1,
                "character": char,
                "message": f"{idx + 1}文字目の '{char}' は無効なDNA塩基です。"
            })

    normalized_seq = "".join(normalized_chars)
    return normalized_seq, warnings, invalid_chars


def reverse_complement(seq: str) -> str:
    """
    与えられたDNA配列（5'->3'）の逆相補配列（5'->3'）を返す。
    """
    comp = [COMPLEMENT_MAP.get(base, "N") for base in seq.upper()]
    return "".join(reversed(comp))


def matches_base(target_base: str, primer_base: str) -> bool:
    """
    IUPACを考慮して2つの塩基が一致するか判定する。
    """
    target_set = IUPAC_MAP.get(target_base.upper(), set())
    primer_set = IUPAC_MAP.get(primer_base.upper(), set())
    return bool(target_set & primer_set)
