"""
PrimerScope - Primer Binding Site Search & Mismatch Alignment Module
"""
from typing import List, Dict, Any, Optional
from app.engine.normalizer import matches_base, reverse_complement


class BindingSite:
    def __init__(
        self,
        oligo_name: str,
        oligo_type: str,  # "forward_primer" | "reverse_primer" | "probe"
        start_pos: int,   # 1-indexed (inclusive)
        end_pos: int,     # 1-indexed (inclusive)
        strand: str,      # "+" or "-"
        primer_seq_5to3: str,
        target_subseq_5to3: str,
        mismatches: List[Dict[str, Any]],
        three_prime_mismatches_5bp: int,
        three_prime_mismatches_3bp: int,
        three_prime_mismatches_1bp: int,
        alignment_lines: List[str]
    ):
        self.oligo_name = oligo_name
        self.oligo_type = oligo_type
        self.start_pos = start_pos
        self.end_pos = end_pos
        self.strand = strand
        self.primer_seq_5to3 = primer_seq_5to3
        self.target_subseq_5to3 = target_subseq_5to3
        self.mismatches = mismatches
        self.mismatch_count = len(mismatches)
        self.three_prime_mismatches_5bp = three_prime_mismatches_5bp
        self.three_prime_mismatches_3bp = three_prime_mismatches_3bp
        self.three_prime_mismatches_1bp = three_prime_mismatches_1bp
        self.alignment_lines = alignment_lines

    def to_dict(self) -> Dict[str, Any]:
        return {
            "oligo_name": self.oligo_name,
            "oligo_type": self.oligo_type,
            "start_pos": self.start_pos,
            "end_pos": self.end_pos,
            "strand": self.strand,
            "primer_seq_5to3": self.primer_seq_5to3,
            "target_subseq_5to3": self.target_subseq_5to3,
            "mismatch_count": self.mismatch_count,
            "mismatches": self.mismatches,
            "three_prime_mismatches_5bp": self.three_prime_mismatches_5bp,
            "three_prime_mismatches_3bp": self.three_prime_mismatches_3bp,
            "three_prime_mismatches_1bp": self.three_prime_mismatches_1bp,
            "alignment_lines": self.alignment_lines
        }


def find_binding_sites(
    target_seq: str,
    primer_seq: str,
    oligo_type: str,
    oligo_name: str = "Primer",
    max_mismatches: int = 4,
    max_3prime_mismatches: int = 2,
    three_prime_region_len: int = 5
) -> List[BindingSite]:
    """
    ターゲット配列（5'->3'プラス鎖）に対してプライマーの結合部位を探索する。
    
    - Forward Primer / Probe: ターゲットのプラス鎖（5'->3'）とプライマー（5'->3'）を直接照合 (strand: "+")
    - Reverse Primer: ターゲットのプラス鎖上で、プライマーの逆相補配列（5'->3'）と照合 (strand: "-")
    """
    target = target_seq.upper()
    primer = primer_seq.upper()
    target_len = len(target)
    primer_len = len(primer)

    if primer_len == 0 or target_len < primer_len:
        return []

    results: List[BindingSite] = []

    if oligo_type in ["forward_primer", "probe"]:
        # Forward Primer: プラス鎖に 5'->3' で結合
        # プライマーの 3' 末端はプライマー配列の最後の塩基 (primer_len - 1)
        for i in range(target_len - primer_len + 1):
            sub_target = target[i : i + primer_len]
            mismatches = []
            tp_mismatches_5 = 0
            tp_mismatches_3 = 0
            tp_mismatches_1 = 0

            match_chars = []
            for p_idx in range(primer_len):
                t_base = sub_target[p_idx]
                p_base = primer[p_idx]
                dist_from_3p = primer_len - 1 - p_idx  # 3'末端からの距離 (0: 3'末端塩基)

                if matches_base(t_base, p_base):
                    match_chars.append("|")
                else:
                    match_chars.append(" ")
                    mismatches.append({
                        "primer_position_5to3": p_idx + 1,
                        "target_position": i + p_idx + 1,
                        "distance_from_3prime": dist_from_3p,
                        "primer_base": p_base,
                        "target_base": t_base
                    })
                    if dist_from_3p < 5:
                        tp_mismatches_5 += 1
                    if dist_from_3p < 3:
                        tp_mismatches_3 += 1
                    if dist_from_3p == 0:
                        tp_mismatches_1 += 1

            if len(mismatches) <= max_mismatches and tp_mismatches_5 <= max_3prime_mismatches:
                align_lines = [
                    f"Target (5'-3') : {sub_target}  (pos {i+1}..{i+primer_len})",
                    f"Match          : {''.join(match_chars)}",
                    f"Primer (5'-3') : {primer}  ({oligo_name})"
                ]
                results.append(BindingSite(
                    oligo_name=oligo_name,
                    oligo_type=oligo_type,
                    start_pos=i + 1,
                    end_pos=i + primer_len,
                    strand="+",
                    primer_seq_5to3=primer,
                    target_subseq_5to3=sub_target,
                    mismatches=mismatches,
                    three_prime_mismatches_5bp=tp_mismatches_5,
                    three_prime_mismatches_3bp=tp_mismatches_3,
                    three_prime_mismatches_1bp=tp_mismatches_1,
                    alignment_lines=align_lines
                ))

    elif oligo_type == "reverse_primer":
        # Reverse Primer: テンプレートのマイナス鎖に結合
        # ターゲット（プラス鎖）上では、プライマーの逆相補配列 (RC) が並ぶ
        rc_primer = reverse_complement(primer)
        # 注意: rc_primer の 5'末端（インデックス0）は、元の primer の 3'末端の相補塩基！
        # したがって、rc_primer 上での距離 dist_from_3p_orig は rc_idx そのもの！
        for i in range(target_len - primer_len + 1):
            sub_target = target[i : i + primer_len]
            mismatches = []
            tp_mismatches_5 = 0
            tp_mismatches_3 = 0
            tp_mismatches_1 = 0

            match_chars = []
            for rc_idx in range(primer_len):
                t_base = sub_target[rc_idx]
                rc_base = rc_primer[rc_idx]
                dist_from_3p = rc_idx  # 元のReverse Primerの3'末端からの距離 (0: 3'末端)

                if matches_base(t_base, rc_base):
                    match_chars.append("|")
                else:
                    match_chars.append(" ")
                    orig_primer_idx = primer_len - 1 - rc_idx
                    mismatches.append({
                        "primer_position_5to3": orig_primer_idx + 1,
                        "target_position": i + rc_idx + 1,
                        "distance_from_3prime": dist_from_3p,
                        "primer_base": primer[orig_primer_idx],
                        "target_base": t_base
                    })
                    if dist_from_3p < 5:
                        tp_mismatches_5 += 1
                    if dist_from_3p < 3:
                        tp_mismatches_3 += 1
                    if dist_from_3p == 0:
                        tp_mismatches_1 += 1

            if len(mismatches) <= max_mismatches and tp_mismatches_5 <= max_3prime_mismatches:
                align_lines = [
                    f"Target (5'-3') : {sub_target}  (pos {i+1}..{i+primer_len})",
                    f"Match          : {''.join(match_chars)}",
                    f"RevPrimer(3'-5'): {rc_primer}  ({oligo_name} RC)"
                ]
                results.append(BindingSite(
                    oligo_name=oligo_name,
                    oligo_type=oligo_type,
                    start_pos=i + 1,
                    end_pos=i + primer_len,
                    strand="-",
                    primer_seq_5to3=primer,
                    target_subseq_5to3=sub_target,
                    mismatches=mismatches,
                    three_prime_mismatches_5bp=tp_mismatches_5,
                    three_prime_mismatches_3bp=tp_mismatches_3,
                    three_prime_mismatches_1bp=tp_mismatches_1,
                    alignment_lines=align_lines
                ))

    # ソート: ミスマッチ数昇順 -> 3'末端ミスマッチ昇順
    results.sort(key=lambda x: (x.mismatch_count, x.three_prime_mismatches_5bp))
    return results
