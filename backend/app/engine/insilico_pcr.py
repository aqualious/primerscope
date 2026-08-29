"""
PrimerScope - In-Silico PCR & Amplicon Extraction Module
"""
from typing import List, Dict, Any, Optional
from app.engine.binding import BindingSite, find_binding_sites


class AmpliconCandidate:
    def __init__(
        self,
        forward_binding: BindingSite,
        reverse_binding: BindingSite,
        start_pos: int,      # 1-indexed (inclusive, 5' end of forward primer)
        end_pos: int,        # 1-indexed (inclusive, 3' end of amplicon / 5' end of target binding)
        length: int,
        amplicon_sequence: str,
        probe_binding: Optional[BindingSite] = None,
        is_specific: bool = True
    ):
        self.forward_binding = forward_binding
        self.reverse_binding = reverse_binding
        self.start_pos = start_pos
        self.end_pos = end_pos
        self.length = length
        self.amplicon_sequence = amplicon_sequence
        self.probe_binding = probe_binding
        self.is_specific = is_specific

    def to_dict(self) -> Dict[str, Any]:
        return {
            "start_pos": self.start_pos,
            "end_pos": self.end_pos,
            "length": self.length,
            "amplicon_sequence": self.amplicon_sequence,
            "forward_binding": self.forward_binding.to_dict(),
            "reverse_binding": self.reverse_binding.to_dict(),
            "probe_binding": self.probe_binding.to_dict() if self.probe_binding else None,
            "is_specific": self.is_specific
        }


def run_insilico_pcr(
    target_seq: str,
    forward_seq: str,
    reverse_seq: str,
    probe_seq: Optional[str] = None,
    min_amplicon_size: int = 50,
    max_amplicon_size: int = 3000,
    max_mismatches: int = 3,
    max_3prime_mismatches: int = 1
) -> Dict[str, Any]:
    """
    ターゲット配列に対して Forward / Reverse / Probe の結合位置を探索し、
    条件を満たす予測アンプリコン候補を抽出する。
    """
    target = target_seq.upper()
    target_len = len(target)

    # 1. 結合部位探索
    fwd_sites = find_binding_sites(
        target, forward_seq, oligo_type="forward_primer", oligo_name="Forward Primer",
        max_mismatches=max_mismatches, max_3prime_mismatches=max_3prime_mismatches
    )
    rev_sites = find_binding_sites(
        target, reverse_seq, oligo_type="reverse_primer", oligo_name="Reverse Primer",
        max_mismatches=max_mismatches, max_3prime_mismatches=max_3prime_mismatches
    )

    probe_sites = []
    if probe_seq and probe_seq.strip():
        probe_sites = find_binding_sites(
            target, probe_seq.strip(), oligo_type="probe", oligo_name="TaqMan Probe",
            max_mismatches=max_mismatches, max_3prime_mismatches=max_3prime_mismatches
        )

    # 2. 有効なプライマーペアの組み合わせを抽出
    amplicons: List[AmpliconCandidate] = []
    
    for fwd in fwd_sites:
        for rev in rev_sites:
            # 向きと位置の確認: Forwardは 5'側、Reverseは 3'側
            # Forwardのstart_pos < Reverseのend_pos であり、互いに向き合っていること
            if fwd.start_pos < rev.end_pos:
                amplicon_len = rev.end_pos - fwd.start_pos + 1
                
                # アンプリコンサイズ条件チェック
                if min_amplicon_size <= amplicon_len <= max_amplicon_size:
                    # アンプリコン配列の切り出し（1-indexed なので slice は start_pos-1 : end_pos）
                    amp_seq = target[fwd.start_pos - 1 : rev.end_pos]
                    
                    # Probeの結合確認（アンプリコン内部にあるか）
                    matched_probe = None
                    if probe_sites:
                        for p in probe_sites:
                            if fwd.end_pos < p.start_pos and p.end_pos < rev.start_pos:
                                matched_probe = p
                                break
                    
                    amplicons.append(AmpliconCandidate(
                        forward_binding=fwd,
                        reverse_binding=rev,
                        start_pos=fwd.start_pos,
                        end_pos=rev.end_pos,
                        length=amplicon_len,
                        amplicon_sequence=amp_seq,
                        probe_binding=matched_probe
                    ))

    # ソート: アンプリコン長、ミスマッチ合計
    amplicons.sort(key=lambda a: (
        a.forward_binding.mismatch_count + a.reverse_binding.mismatch_count,
        a.forward_binding.three_prime_mismatches_5bp + a.reverse_binding.three_prime_mismatches_5bp
    ))

    # 最適候補を判定
    primary_candidate = amplicons[0] if amplicons else None
    
    return {
        "forward_sites_count": len(fwd_sites),
        "reverse_sites_count": len(rev_sites),
        "probe_sites_count": len(probe_sites),
        "all_forward_sites": [s.to_dict() for s in fwd_sites],
        "all_reverse_sites": [s.to_dict() for s in rev_sites],
        "all_probe_sites": [s.to_dict() for s in probe_sites],
        "amplicon_candidates": [a.to_dict() for a in amplicons],
        "primary_amplicon": primary_candidate.to_dict() if primary_candidate else None
    }
