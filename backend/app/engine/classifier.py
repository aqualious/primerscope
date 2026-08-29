"""
PrimerScope - PCR Compatibility Classifier & Reason Code Generator
"""
from typing import Dict, Any, List, Optional

# Reason Codes defined in specification
REASON_CODES = {
    "PERFECT_MATCH_BOTH": "PERFECT_MATCH_BOTH_PRIMERS",
    "FORWARD_MISMATCH": "FORWARD_MISMATCH",
    "REVERSE_MISMATCH": "REVERSE_MISMATCH",
    "FORWARD_3P_MISMATCH": "FORWARD_3P_MISMATCH",
    "REVERSE_3P_MISMATCH": "REVERSE_3P_MISMATCH",
    "PROBE_MISMATCH": "PROBE_MISMATCH",
    "PROBE_NOT_FOUND": "PROBE_NOT_FOUND_IN_AMPLICON",
    "VALID_ORIENTATION": "VALID_ORIENTATION",
    "INVALID_ORIENTATION": "INVALID_ORIENTATION",
    "AMPLICON_SIZE_IN_RANGE": "AMPLICON_SIZE_IN_RANGE",
    "AMPLICON_SIZE_OUT_OF_RANGE": "AMPLICON_SIZE_OUT_OF_RANGE",
    "MULTIPLE_AMPLICONS": "MULTIPLE_AMPLICONS_FOUND",
    "LOW_SEQUENCE_QUALITY": "LOW_SEQUENCE_QUALITY",
    "NO_FORWARD_BINDING": "NO_FORWARD_BINDING",
    "NO_REVERSE_BINDING": "NO_REVERSE_BINDING",
    "NO_VALID_PAIR": "NO_VALID_PAIR",
    "TM_DIFFERENCE_HIGH": "TM_DIFFERENCE_HIGH"
}


def classify_pcr_result(
    pcr_result: Dict[str, Any],
    forward_props: Dict[str, Any],
    reverse_props: Dict[str, Any],
    probe_seq: Optional[str] = None
) -> Dict[str, Any]:
    """
    In-silico PCRの結果およびプライマー物性を評価し、
    断定を避けた客観的判定区分・理由コード・自然言語説明文を生成する。
    """
    amplicons = pcr_result.get("amplicon_candidates", [])
    fwd_count = pcr_result.get("forward_sites_count", 0)
    rev_count = pcr_result.get("reverse_sites_count", 0)
    
    reasons: List[str] = []
    reason_codes: List[str] = []
    
    # Tm差のチェック
    tm_diff = abs(forward_props.get("salt_adjusted_tm", 0.0) - reverse_props.get("salt_adjusted_tm", 0.0))
    if tm_diff > 4.0:
        reason_codes.append(REASON_CODES["TM_DIFFERENCE_HIGH"])
        reasons.append(f"ForwardとReverseの予測Tm差が {round(tm_diff, 1)}℃ あります（推奨: 3℃以内）。")

    # 結合部位がない場合
    if fwd_count == 0 or rev_count == 0:
        if fwd_count == 0:
            reason_codes.append(REASON_CODES["NO_FORWARD_BINDING"])
            reasons.append("Forward primerの許容範囲内の結合部位が検出されませんでした。")
        if rev_count == 0:
            reason_codes.append(REASON_CODES["NO_REVERSE_BINDING"])
            reasons.append("Reverse primerの許容範囲内の結合部位が検出されませんでした。")
        
        return {
            "classification": "no_candidate",
            "classification_display": "増幅候補なし",
            "reason_codes": reason_codes,
            "reasons": reasons,
            "disclaimer": "本判定はIn-silico解析に基づく予測であり、実際のPCR反応を保証するものではありません。"
        }

    # アンプリコン候補がない場合（向き・距離が不適合）
    if not amplicons:
        reason_codes.append(REASON_CODES["NO_VALID_PAIR"])
        reasons.append("プライマー結合部位は検出されましたが、向きまたは距離が増幅条件を満たしていません。")
        return {
            "classification": "no_candidate",
            "classification_display": "増幅候補なし",
            "reason_codes": reason_codes,
            "reasons": reasons,
            "disclaimer": "本判定はIn-silico解析に基づく予測であり、実際のPCR反応を保証するものではありません。"
        }

    primary = amplicons[0]
    fwd_bind = primary["forward_binding"]
    rev_bind = primary["reverse_binding"]
    probe_bind = primary.get("probe_binding")
    
    reason_codes.append(REASON_CODES["VALID_ORIENTATION"])
    reason_codes.append(REASON_CODES["AMPLICON_SIZE_IN_RANGE"])
    reasons.append(f"予測アンプリコン長は {primary['length']} bp です。")

    fwd_mm = fwd_bind["mismatch_count"]
    rev_mm = rev_bind["mismatch_count"]
    fwd_3p_mm = fwd_bind["three_prime_mismatches_5bp"]
    rev_3p_mm = rev_bind["three_prime_mismatches_5bp"]
    fwd_3p_term = fwd_bind["three_prime_mismatches_1bp"]
    rev_3p_term = rev_bind["three_prime_mismatches_1bp"]

    # Mismatch の評価
    if fwd_mm == 0 and rev_mm == 0:
        reason_codes.append(REASON_CODES["PERFECT_MATCH_BOTH"])
        reasons.append("両プライマーともにターゲット配列と完全一致しています。")
    else:
        if fwd_mm > 0:
            reason_codes.append(REASON_CODES["FORWARD_MISMATCH"])
            reasons.append(f"Forward primerに {fwd_mm} 塩基のミスマッチがあります。")
        if rev_mm > 0:
            reason_codes.append(REASON_CODES["REVERSE_MISMATCH"])
            reasons.append(f"Reverse primerに {rev_mm} 塩基のミスマッチがあります。")

    # 3'末端ミスマッチの評価
    if fwd_3p_mm > 0:
        reason_codes.append(REASON_CODES["FORWARD_3P_MISMATCH"])
        if fwd_3p_term > 0:
            reasons.append("Forward primerの3'末端にミスマッチが存在するため、伸長効率が著しく低下する可能性があります。")
        else:
            reasons.append(f"Forward primerの3'末端5塩基以内に {fwd_3p_mm} 塩基のミスマッチがあります。")
            
    if rev_3p_mm > 0:
        reason_codes.append(REASON_CODES["REVERSE_3P_MISMATCH"])
        if rev_3p_term > 0:
            reasons.append("Reverse primerの3'末端にミスマッチが存在するため、伸長効率が著しく低下する可能性があります。")
        else:
            reasons.append(f"Reverse primerの3'末端5塩基以内に {rev_3p_mm} 塩基のミスマッチがあります。")

    # プローブの評価
    if probe_seq and probe_seq.strip():
        if not probe_bind:
            reason_codes.append(REASON_CODES["PROBE_NOT_FOUND"])
            reasons.append("指定されたProbeが予測アンプリコン内に検出されませんでした。")
        else:
            if probe_bind["mismatch_count"] > 0:
                reason_codes.append(REASON_CODES["PROBE_MISMATCH"])
                reasons.append(f"Probeに {probe_bind['mismatch_count']} 塩基のミスマッチがあります。")

    # 複数アンプリコン候補のチェック
    if len(amplicons) > 1:
        reason_codes.append(REASON_CODES["MULTIPLE_AMPLICONS"])
        reasons.append(f"複数の増幅候補（計 {len(amplicons)} 件）が検出されました。非特異的増幅の可能性があります。")

    # 総合判定区分の決定
    if fwd_3p_term > 0 or rev_3p_term > 0 or (fwd_mm + rev_mm) >= 4:
        classification = "low_compatibility"
        classification_display = "適合性が低い可能性"
    elif fwd_3p_mm > 0 or rev_3p_mm > 0 or (fwd_mm + rev_mm) > 0 or len(amplicons) > 1 or tm_diff > 4.0 or (probe_seq and not probe_bind):
        classification = "compatible_with_caution"
        classification_display = "注意付きで適合"
    else:
        classification = "high_compatibility"
        classification_display = "適合性が高い"

    return {
        "classification": classification,
        "classification_display": classification_display,
        "reason_codes": reason_codes,
        "reasons": reasons,
        "disclaimer": "本判定はIn-silico解析に基づく予測であり、実際のPCR増幅・検出を保証または断定するものではありません。実験的検証を推奨します。"
    }
