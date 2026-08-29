"""
PrimerScope - Oligo Properties Calculation Module
"""
import math
from typing import Dict, Any, List


def calculate_gc_content(sequence: str) -> float:
    """GC含有率（%）を算出する。"""
    if not sequence:
        return 0.0
    seq = sequence.upper()
    gc_count = seq.count("G") + seq.count("C") + seq.count("S")
    return round((gc_count / len(seq)) * 100.0, 2)


def calculate_tm_wallace(sequence: str) -> float:
    """Wallace法 (2*(A+T) + 4*(G+C)) による簡易Tm計算 (14-20bp向け)"""
    seq = sequence.upper()
    a_t = seq.count("A") + seq.count("T") + seq.count("W")
    g_c = seq.count("G") + seq.count("C") + seq.count("S")
    return round(2.0 * a_t + 4.0 * g_c, 2)


def calculate_tm_salt_adjusted(
    sequence: str,
    na_conc_mM: float = 50.0,
    primer_conc_nM: float = 200.0
) -> float:
    """
    塩濃度・オリゴ濃度を考慮したTm計算式 (Nearest-Neighbor風近似)
    Tm = 81.5 + 16.6 * log10([Na+]) + 0.41 * (%GC) - (675 / len)
    """
    if not sequence or len(sequence) < 5:
        return 0.0
    seq_len = len(sequence)
    gc = calculate_gc_content(sequence)
    na_molar = max(na_conc_mM / 1000.0, 1e-5)
    
    if seq_len < 14:
        return calculate_tm_wallace(sequence)
        
    tm = 81.5 + 16.6 * math.log10(na_molar) + 0.41 * gc - (675.0 / seq_len)
    return round(tm, 2)


def check_gc_clamp(sequence: str) -> Dict[str, Any]:
    """
    3'末端5塩基中のG/C数を判定する（GC Clamp: 推奨1〜3個）
    """
    if len(sequence) < 5:
        sub = sequence.upper()
    else:
        sub = sequence[-5:].upper()
    gc_count = sub.count("G") + sub.count("C")
    
    status = "optimal"
    if gc_count == 0:
        status = "warning"
        msg = "3'末端5塩基にG/Cが含まれず、結合安定性が低い可能性があります。"
    elif gc_count > 3:
        status = "caution"
        msg = f"3'末端5塩基中{gc_count}個がG/Cであり、非特異結合のリスクがあります。"
    else:
        msg = f"3'末端5塩基中{gc_count}個がG/C（適正範囲）です。"

    return {
        "gc_count": gc_count,
        "status": status,
        "message": msg
    }


def check_homopolymers_and_repeats(sequence: str, max_run: int = 4) -> List[str]:
    """単一塩基の連続（ホモポリマー）やリピートを検出する"""
    warnings = []
    seq = sequence.upper()
    for base in ["A", "C", "G", "T"]:
        pattern = base * (max_run + 1)
        if pattern in seq:
            warnings.append(f"塩基 '{base}' が {max_run+1} 回以上連続しています（非特異的結合や合成エラーのリスク）。")
    return warnings


def evaluate_oligo_properties(
    sequence: str,
    na_conc_mM: float = 50.0,
    primer_conc_nM: float = 200.0
) -> Dict[str, Any]:
    """オリゴヌクレオチドの総合物性値を算出・評価する"""
    length = len(sequence)
    gc = calculate_gc_content(sequence)
    tm_wallace = calculate_tm_wallace(sequence)
    tm_salt = calculate_tm_salt_adjusted(sequence, na_conc_mM, primer_conc_nM)
    gc_clamp = check_gc_clamp(sequence)
    repeats = check_homopolymers_and_repeats(sequence)
    
    # 総合評価ステータス判定
    eval_status = "optimal"
    eval_reasons = []
    
    if length < 16 or length > 28:
        eval_status = "caution"
        eval_reasons.append(f"プライマー長({length}bp)が一般的推奨範囲(18-25bp)から外れています。")
    if gc < 40.0 or gc > 60.0:
        eval_status = "caution"
        eval_reasons.append(f"GC含量({gc}%)が一般的推奨範囲(40-60%)から外れています。")
    if tm_salt < 52.0 or tm_salt > 65.0:
        eval_status = "caution"
        eval_reasons.append(f"予測Tm({tm_salt}℃)が一般的推奨範囲(55-62℃)から外れています。")
    if gc_clamp["status"] != "optimal":
        eval_reasons.append(gc_clamp["message"])
    eval_reasons.extend(repeats)

    return {
        "sequence": sequence,
        "length": length,
        "gc_content": gc,
        "basic_tm": tm_wallace,
        "salt_adjusted_tm": tm_salt,
        "gc_clamp": gc_clamp,
        "homopolymer_warnings": repeats,
        "evaluation_status": eval_status,
        "evaluation_reasons": eval_reasons
    }
