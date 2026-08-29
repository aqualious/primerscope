import re
from typing import List, Tuple, Optional, Dict, Any
import primer3
from Bio.Seq import Seq

from ..models.schemas import (
    SequenceItem,
    PrimerBindingSite,
    PrimerPairValidationResult,
    PrimerThermodynamics,
    PrimerValidationResponse,
    PrimerValidateRequest
)

def reverse_complement(seq: str) -> str:
    complement_map = str.maketrans("ATCGURYMKWSBDHVNatcgurymkwsbdhvn-", "TAGCAYRMKWSVHDBNtagcayrmkwsvhdbn-")
    return seq.translate(complement_map)[::-1]

def calculate_thermodynamics(
    seq: str,
    mv_conc: float = 50.0,
    dv_conc: float = 1.5,
    dntp_conc: float = 0.2,
    dna_conc: float = 50.0
) -> PrimerThermodynamics:
    clean_s = seq.replace("-", "").upper()
    length = len(clean_s)
    if length == 0:
        return PrimerThermodynamics(seq="", length=0, tm=0.0, gc_percent=0.0, hairpin_dg=0.0, hairpin_tm=0.0, homodimer_dg=0.0, homodimer_tm=0.0)

    gc_count = clean_s.count("G") + clean_s.count("C")
    gc_pct = round((gc_count / length) * 100, 2)

    # Calculate Tm via primer3
    tm_val = primer3.calc_tm(
        clean_s,
        mv_conc=mv_conc,
        dv_conc=dv_conc,
        dntp_conc=dntp_conc,
        dna_conc=dna_conc
    )

    # Hairpin
    hairpin_res = primer3.calc_hairpin(
        clean_s,
        mv_conc=mv_conc,
        dv_conc=dv_conc,
        dntp_conc=dntp_conc,
        dna_conc=dna_conc
    )
    # primer3 returns dg in cal/mol, convert to kcal/mol
    hairpin_dg = round(hairpin_res.dg / 1000.0, 2)
    hairpin_tm = round(hairpin_res.tm, 2)

    # Homodimer
    homodimer_res = primer3.calc_homodimer(
        clean_s,
        mv_conc=mv_conc,
        dv_conc=dv_conc,
        dntp_conc=dntp_conc,
        dna_conc=dna_conc
    )
    homodimer_dg = round(homodimer_res.dg / 1000.0, 2)
    homodimer_tm = round(homodimer_res.tm, 2)

    return PrimerThermodynamics(
        seq=clean_s,
        length=length,
        tm=round(tm_val, 2),
        gc_percent=gc_pct,
        hairpin_dg=hairpin_dg,
        hairpin_tm=hairpin_tm,
        homodimer_dg=homodimer_dg,
        homodimer_tm=homodimer_tm
    )

def find_best_binding_site(
    primer: str,
    target_aligned_seq: str,
    is_reverse: bool = False,
    max_mismatches: int = 4
) -> Optional[PrimerBindingSite]:
    """
    Scans the target sequence for best matching binding site of primer.
    For reverse primer, primer sequence is entered as 5'->3' as synthesized.
    Reverse primer binds to the target strand in reverse-complement orientation.
    """
    primer_clean = primer.replace("-", "").upper()
    primer_len = len(primer_clean)
    if primer_len == 0 or len(target_aligned_seq) < primer_len:
        return None

    # Target sequence with unaligned index mapping
    # We scan across target sequence (ignoring target internal gaps when matching against continuous primer)
    # Or scanning aligned window
    
    # Extract continuous non-gap positions
    clean_target = target_aligned_seq.upper()
    
    # We want to match primer against target:
    # Forward primer matches target directly
    # Reverse primer (5'->3') should match the complement of target, which means target window is rev_comp(primer)
    query_pattern = primer_clean if not is_reverse else reverse_complement(primer_clean)

    best_mismatches = 999
    best_mismatches_3p = 999
    best_site = None

    # Sliding window search over clean_target (ungapped or skipping gaps)
    # First, let's map un-gapped coords to aligned coords
    ungapped_chars = []
    ungapped_to_aligned = []
    for aln_idx, ch in enumerate(clean_target):
        if ch not in "-.":
            ungapped_chars.append(ch)
            ungapped_to_aligned.append(aln_idx)

    ungapped_target_str = "".join(ungapped_chars)
    target_len = len(ungapped_target_str)

    if target_len < primer_len:
        return None

    for i in range(target_len - primer_len + 1):
        window = ungapped_target_str[i : i + primer_len]
        
        # Compare window with query_pattern
        mismatches = 0
        mismatch_positions = []
        
        for k in range(primer_len):
            w_c = window[k]
            q_c = query_pattern[k]
            if w_c != q_c:
                mismatches += 1
                # If is_reverse, query_pattern is revcomp, 3' of primer is at k=0
                # If forward, 3' of primer is at k=primer_len-1
                mismatch_positions.append(k)

        if mismatches > max_mismatches:
            continue

        # Count 3' end mismatches (last 5 bp of the primer)
        if not is_reverse:
            # 3' end is the last 5 bases: indices primer_len - 5 to primer_len - 1
            mismatches_3p = sum(1 for pos in mismatch_positions if pos >= primer_len - 5)
        else:
            # For reverse primer, 3' end corresponds to the first 5 bases of the revcomp query_pattern (k=0 to 4)
            mismatches_3p = sum(1 for pos in mismatch_positions if pos < 5)

        # Weighted penalty: 3' mismatches are heavily penalized
        penalty_score = mismatches + mismatches_3p * 3

        if best_site is None or penalty_score < (best_mismatches + best_mismatches_3p * 3):
            best_mismatches = mismatches
            best_mismatches_3p = mismatches_3p
            
            start_aln = ungapped_to_aligned[i]
            end_aln = ungapped_to_aligned[i + primer_len - 1]
            
            # Amplification condition: total mismatches <= 3 and 3' last 5bp mismatches == 0 (or at most 1 weak)
            is_amp = (mismatches <= 3 and mismatches_3p == 0)

            best_site = PrimerBindingSite(
                seq_id="",
                start=start_aln,
                end=end_aln,
                strand="-" if is_reverse else "+",
                mismatches=mismatches,
                mismatches_3prime_5bp=mismatches_3p,
                mismatch_positions=mismatch_positions,
                aligned_primer=primer_clean,
                target_subseq=window,
                is_amplified=is_amp
            )

    return best_site

def validate_primers(req: PrimerValidateRequest) -> PrimerValidationResponse:
    # 1. Thermodynamics
    fwd_thermo = calculate_thermodynamics(req.forward_primer, req.mv_conc, req.dv_conc, req.dntp_conc, req.dna_conc)
    rev_thermo = calculate_thermodynamics(req.reverse_primer, req.mv_conc, req.dv_conc, req.dntp_conc, req.dna_conc)

    # Heterodimer
    fwd_clean = req.forward_primer.replace("-", "").upper()
    rev_clean = req.reverse_primer.replace("-", "").upper()
    
    heterodimer_res = primer3.calc_heterodimer(
        fwd_clean,
        rev_clean,
        mv_conc=req.mv_conc,
        dv_conc=req.dv_conc,
        dntp_conc=req.dntp_conc,
        dna_conc=req.dna_conc
    )
    heterodimer_dg = round(heterodimer_res.dg / 1000.0, 2)
    heterodimer_tm = round(heterodimer_res.tm, 2)
    delta_tm = round(abs(fwd_thermo.tm - rev_thermo.tm), 2)

    # 2. Evaluate each sequence
    in_group_set = set(req.in_group_ids)
    sequence_results: List[PrimerPairValidationResult] = []
    
    in_group_total = 0
    in_group_amp = 0
    out_group_total = 0
    out_group_amp = 0
    amplicon_sizes = []

    for seq_item in req.aligned_sequences:
        is_in_grp = seq_item.id in in_group_set if in_group_set else True
        if is_in_grp:
            in_group_total += 1
        else:
            out_group_total += 1

        fwd_binding = find_best_binding_site(fwd_clean, seq_item.sequence, is_reverse=False)
        rev_binding = find_best_binding_site(rev_clean, seq_item.sequence, is_reverse=True)

        if fwd_binding:
            fwd_binding.seq_id = seq_item.id
        if rev_binding:
            rev_binding.seq_id = seq_item.id

        is_amplified = False
        amplicon_size = None
        amp_start = None
        amp_end = None
        amp_seq = None

        if fwd_binding and rev_binding:
            # Check orientation and distance
            if fwd_binding.is_amplified and rev_binding.is_amplified:
                if fwd_binding.start < rev_binding.end:
                    amp_start = fwd_binding.start
                    amp_end = rev_binding.end
                    # Calculate un-gapped product size
                    sub_aln = seq_item.sequence[amp_start : amp_end + 1]
                    amp_seq = sub_aln.replace("-", "").upper()
                    amplicon_size = len(amp_seq)
                    if 40 <= amplicon_size <= 2000:
                        is_amplified = True
                        amplicon_sizes.append(amplicon_size)

        if is_amplified:
            if is_in_grp:
                in_group_amp += 1
            else:
                out_group_amp += 1

        sequence_results.append(PrimerPairValidationResult(
            seq_id=seq_item.id,
            is_in_group=is_in_grp,
            fwd_binding=fwd_binding,
            rev_binding=rev_binding,
            is_amplified=is_amplified,
            amplicon_size=amplicon_size,
            amplicon_start=amp_start,
            amplicon_end=amp_end,
            amplicon_seq=amp_seq
        ))

    in_grp_cov = round((in_group_amp / in_group_total * 100), 2) if in_group_total > 0 else 0.0
    out_grp_fp = round((out_group_amp / out_group_total * 100), 2) if out_group_total > 0 else 0.0
    total_cov = round(((in_group_amp + out_group_amp) / len(req.aligned_sequences) * 100), 2) if req.aligned_sequences else 0.0

    min_size = min(amplicon_sizes) if amplicon_sizes else 0
    max_size = max(amplicon_sizes) if amplicon_sizes else 0

    return PrimerValidationResponse(
        fwd_thermo=fwd_thermo,
        rev_thermo=rev_thermo,
        heterodimer_dg=heterodimer_dg,
        heterodimer_tm=heterodimer_tm,
        delta_tm=delta_tm,
        sequence_results=sequence_results,
        in_group_coverage_percent=in_grp_cov,
        out_group_false_positive_percent=out_grp_fp,
        total_coverage_percent=total_cov,
        in_group_count=in_group_total,
        in_group_amplified=in_group_amp,
        out_group_count=out_group_total,
        out_group_amplified=out_group_amp,
        expected_amplicon_size_range=[min_size, max_size]
    )
