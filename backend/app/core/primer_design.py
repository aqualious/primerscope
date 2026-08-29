import re
from typing import List, Dict, Tuple, Any
from collections import Counter
import primer3
from Bio.Seq import Seq

from ..models.schemas import (
    SequenceItem,
    PrimerDesignRequest,
    PrimerDesignResponse,
    CandidatePrimerPair
)
from .primer_eval import calculate_thermodynamics, reverse_complement, find_best_binding_site

def find_differential_loci(
    in_group_seqs: List[str],
    out_group_seqs: List[str],
    conservation_thresh: float = 0.85
) -> Tuple[List[Dict[str, Any]], str, str]:
    """
    Finds positions where in-group is conserved (>= threshold)
    and differs substantially from the out-group distribution.
    """
    aln_len = len(in_group_seqs[0]) if in_group_seqs else 0
    diff_loci = []
    in_consensus = []
    out_consensus = []

    for pos in range(aln_len):
        in_chars = [s[pos].upper() for s in in_group_seqs if s[pos] not in "-."]
        out_chars = [s[pos].upper() for s in out_group_seqs if s[pos] not in "-."]

        in_base = "N"
        in_cons_score = 0.0
        if in_chars:
            cnt = Counter(in_chars)
            top_char, top_c = cnt.most_common(1)[0]
            in_cons_score = top_c / len(in_group_seqs)
            in_base = top_char if in_cons_score >= 0.5 else "N"
        in_consensus.append(in_base)

        out_base = "N"
        out_cons_score = 0.0
        if out_chars:
            cnt_out = Counter(out_chars)
            top_out_char, top_out_c = cnt_out.most_common(1)[0]
            out_cons_score = top_out_c / len(out_group_seqs) if out_group_seqs else 0.0
            out_base = top_out_char if out_cons_score >= 0.5 else "N"
        out_consensus.append(out_base)

        if not in_chars or not out_chars:
            continue

        if in_cons_score >= conservation_thresh and in_base not in ["N", "-"]:
            out_match_count = out_chars.count(in_base)
            out_match_freq = out_match_count / len(out_group_seqs) if out_group_seqs else 0.0
            
            # Differential locus: in-group has high frequency, out-group has low match frequency
            if out_match_freq <= 0.35:
                diff_score = in_cons_score - out_match_freq
                diff_loci.append({
                    "pos": pos,
                    "in_base": in_base,
                    "in_freq": round(in_cons_score, 3),
                    "out_base_dist": dict(Counter(out_chars)),
                    "out_match_freq": round(out_match_freq, 3),
                    "diff_score": round(diff_score, 3)
                })

    return diff_loci, "".join(in_consensus), "".join(out_consensus)

def design_cluster_specific_primers(req: PrimerDesignRequest) -> PrimerDesignResponse:
    in_group_set = set(req.in_group_ids)
    in_group_items = [s for s in req.aligned_sequences if s.id in in_group_set]
    out_group_items = [s for s in req.aligned_sequences if s.id not in in_group_set]

    if not in_group_items:
        raise ValueError("In-group (ターゲット群) の配列が選択されていません。")
    if not out_group_items:
        raise ValueError("Out-group (非ターゲット群) の配列がありません。特異性比較のために系統樹から比較対象を選択してください。")

    in_seq_strs = [s.sequence for s in in_group_items]
    out_seq_strs = [s.sequence for s in out_group_items]

    # 1. Mining differential positions
    diff_loci, in_consensus_aln, out_consensus_aln = find_differential_loci(
        in_seq_strs, out_seq_strs, req.conservation_threshold
    )

    # 2. Extract consensus template without gaps for Primer3, with mapping to aligned positions
    ungapped_chars = []
    ungapped_to_aln = []
    aln_to_ungapped = {}

    for aln_idx, c in enumerate(in_consensus_aln):
        if c not in "-.N":
            u_idx = len(ungapped_chars)
            ungapped_chars.append(c)
            ungapped_to_aln.append(aln_idx)
            aln_to_ungapped[aln_idx] = u_idx

    ungapped_template = "".join(ungapped_chars)
    template_len = len(ungapped_template)

    if template_len < req.min_product_size:
        raise ValueError(f"コンセンサス配列長 ({template_len} bp) が最小PCR産物長 ({req.min_product_size} bp) より短いためプライマーを設計できません。")

    # Map differential loci to ungapped coordinates
    ungapped_diff_positions = []
    for d in diff_loci:
        aln_p = d["pos"]
        if aln_p in aln_to_ungapped:
            ungapped_diff_positions.append((aln_to_ungapped[aln_p], d))

    diff_pos_set = set(pos for pos, _ in ungapped_diff_positions)

    # Base Primer3 parameter set
    base_p3_global_args = {
        'PRIMER_NUM_RETURN': 30,
        'PRIMER_MIN_SIZE': req.min_primer_size,
        'PRIMER_OPT_SIZE': req.opt_primer_size,
        'PRIMER_MAX_SIZE': req.max_primer_size,
        'PRIMER_MIN_TM': req.min_tm,
        'PRIMER_OPT_TM': req.opt_tm,
        'PRIMER_MAX_TM': req.max_tm,
        'PRIMER_PAIR_MAX_DIFF_TM': req.max_delta_tm,
        'PRIMER_MIN_GC': req.min_gc,
        'PRIMER_OPT_GC_PERCENT': req.opt_gc,
        'PRIMER_MAX_GC': req.max_gc,
        'PRIMER_PRODUCT_SIZE_RANGE': [[req.min_product_size, req.max_product_size]],
        'PRIMER_SALT_MONOVALENT': 50.0,
        'PRIMER_SALT_DIVALENT': 1.5,
        'PRIMER_DNTP_CONC': 0.2,
        'PRIMER_DNA_CONC': 50.0,
        'PRIMER_MAX_HAIRPIN_TH': 45.0,
        'PRIMER_MAX_SELF_ANY_TH': 45.0,
        'PRIMER_MAX_SELF_END_TH': 40.0,
    }

    # Run primer3 runs:
    # 1. Global run over entire sequence
    # 2. Targeted runs centered on top differential loci
    all_raw_pairs = []

    # Run 1: Global
    try:
        res_global = primer3.design_primers(
            {'SEQUENCE_ID': 'InGroup_Global', 'SEQUENCE_TEMPLATE': ungapped_template},
            base_p3_global_args
        )
        cnt = res_global.get('PRIMER_PAIR_NUM_RETURNED', 0)
        for idx in range(cnt):
            all_raw_pairs.append({
                'fwd_seq': res_global[f'PRIMER_LEFT_{idx}_SEQUENCE'],
                'rev_seq': res_global[f'PRIMER_RIGHT_{idx}_SEQUENCE'],
                'fwd_pos': res_global[f'PRIMER_LEFT_{idx}'][0],
                'fwd_len': res_global[f'PRIMER_LEFT_{idx}'][1],
                'rev_pos': res_global[f'PRIMER_RIGHT_{idx}'][0],
                'rev_len': res_global[f'PRIMER_RIGHT_{idx}'][1],
                'fwd_tm': res_global[f'PRIMER_LEFT_{idx}_TM'],
                'rev_tm': res_global[f'PRIMER_RIGHT_{idx}_TM'],
                'fwd_gc': res_global[f'PRIMER_LEFT_{idx}_GC_PERCENT'],
                'rev_gc': res_global[f'PRIMER_RIGHT_{idx}_GC_PERCENT'],
                'prod_size': res_global[f'PRIMER_PAIR_{idx}_PRODUCT_SIZE']
            })
    except Exception:
        pass

    # Run 2: Targeted at differential positions (for allele-specific 3' landing)
    for u_pos, _ in ungapped_diff_positions[:10]: # test up to top 10 loci
        # Target region where forward or reverse primer 3' end overlaps u_pos
        # Left primer landing near u_pos: sequence range [u_pos - 25, u_pos + 1]
        start_inc = max(0, u_pos - 30)
        len_inc = min(template_len - start_inc, req.max_product_size + 50)
        if len_inc >= req.min_product_size:
            targeted_args = dict(base_p3_global_args)
            targeted_args['PRIMER_NUM_RETURN'] = 10
            targeted_seq_args = {
                'SEQUENCE_ID': f'Target_{u_pos}',
                'SEQUENCE_TEMPLATE': ungapped_template,
                'SEQUENCE_INCLUDED_REGION': [start_inc, len_inc],
                'SEQUENCE_TARGET': [u_pos, 1]
            }
            try:
                res_tgt = primer3.design_primers(targeted_seq_args, targeted_args)
                cnt = res_tgt.get('PRIMER_PAIR_NUM_RETURNED', 0)
                for idx in range(cnt):
                    all_raw_pairs.append({
                        'fwd_seq': res_tgt[f'PRIMER_LEFT_{idx}_SEQUENCE'],
                        'rev_seq': res_tgt[f'PRIMER_RIGHT_{idx}_SEQUENCE'],
                        'fwd_pos': res_tgt[f'PRIMER_LEFT_{idx}'][0],
                        'fwd_len': res_tgt[f'PRIMER_LEFT_{idx}'][1],
                        'rev_pos': res_tgt[f'PRIMER_RIGHT_{idx}'][0],
                        'rev_len': res_tgt[f'PRIMER_RIGHT_{idx}'][1],
                        'fwd_tm': res_tgt[f'PRIMER_LEFT_{idx}_TM'],
                        'rev_tm': res_tgt[f'PRIMER_RIGHT_{idx}_TM'],
                        'fwd_gc': res_tgt[f'PRIMER_LEFT_{idx}_GC_PERCENT'],
                        'rev_gc': res_tgt[f'PRIMER_RIGHT_{idx}_GC_PERCENT'],
                        'prod_size': res_tgt[f'PRIMER_PAIR_{idx}_PRODUCT_SIZE']
                    })
            except Exception:
                pass

    # Deduplicate candidate pairs
    seen_pairs = set()
    unique_raw_pairs = []
    for p in all_raw_pairs:
        pair_key = (p['fwd_seq'], p['rev_seq'])
        if pair_key not in seen_pairs:
            seen_pairs.add(pair_key)
            unique_raw_pairs.append(p)

    candidates: List[CandidatePrimerPair] = []

    for p in unique_raw_pairs:
        fwd_seq = p['fwd_seq']
        rev_seq = p['rev_seq']
        fwd_pos_u = p['fwd_pos']
        fwd_len = p['fwd_len']
        rev_pos_u = p['rev_pos']
        rev_len = p['rev_len']

        fwd_3p_u = fwd_pos_u + fwd_len - 1
        rev_3p_u = rev_pos_u

        # Aligned coords
        fwd_start_aln = ungapped_to_aln[fwd_pos_u]
        fwd_end_aln = ungapped_to_aln[fwd_3p_u]
        rev_start_aln = ungapped_to_aln[rev_pos_u - rev_len + 1]
        rev_end_aln = ungapped_to_aln[rev_pos_u]

        # 3' end check: exact match at diff locus gives full score, within 3bp gives partial score
        fwd_3p_diff = 1.0 if fwd_3p_u in diff_pos_set else (0.6 if any(abs(fwd_3p_u - pos) <= 3 for pos in diff_pos_set) else 0.0)
        rev_3p_diff = 1.0 if rev_3p_u in diff_pos_set else (0.6 if any(abs(rev_3p_u - pos) <= 3 for pos in diff_pos_set) else 0.0)

        # In silico verification against in-group and out-group
        in_amps = 0
        for s in in_group_items:
            f_b = find_best_binding_site(fwd_seq, s.sequence, is_reverse=False)
            r_b = find_best_binding_site(rev_seq, s.sequence, is_reverse=True)
            if f_b and r_b and f_b.is_amplified and r_b.is_amplified and f_b.start < r_b.end:
                in_amps += 1

        out_amps = 0
        for s in out_group_items:
            f_b = find_best_binding_site(fwd_seq, s.sequence, is_reverse=False)
            r_b = find_best_binding_site(rev_seq, s.sequence, is_reverse=True)
            if f_b and r_b and f_b.is_amplified and r_b.is_amplified and f_b.start < r_b.end:
                out_amps += 1

        in_cov_pct = round((in_amps / len(in_group_items)) * 100, 2)
        out_cr_pct = round((out_amps / len(out_group_items)) * 100, 2)

        # High specificity if in_cov is high and out_cr is low
        # Specificity score formula:
        # base = (in_cov - out_cr)
        # bonus for 3' differential variant anchor (+15 pt each)
        # penalty if out_cr > 0
        spec_score = (in_cov_pct - (out_cr_pct * 1.5)) * 0.7 + ((fwd_3p_diff + rev_3p_diff) * 15.0)
        spec_score = max(0.0, min(100.0, round(spec_score, 1)))

        fwd_tm = round(p['fwd_tm'], 2)
        rev_tm = round(p['rev_tm'], 2)
        fwd_gc = round(p['fwd_gc'], 2)
        rev_gc = round(p['rev_gc'], 2)
        prod_size = p['prod_size']

        fwd_thermo = calculate_thermodynamics(fwd_seq)
        rev_thermo = calculate_thermodynamics(rev_seq)
        hetero_res = primer3.calc_heterodimer(fwd_seq, rev_seq)
        hetero_dg = round(hetero_res.dg / 1000.0, 2)

        features = []
        if fwd_3p_diff >= 1.0:
            features.append("Forward 3'末端が特異的変異部位に完全に合致 (アレル特異的)")
        elif fwd_3p_diff > 0:
            features.append("Forward 3'近傍に変異部位が存在")
            
        if rev_3p_diff >= 1.0:
            features.append("Reverse 3'末端が特異的変異部位に完全に合致 (アレル特異的)")
        elif rev_3p_diff > 0:
            features.append("Reverse 3'近傍に変異部位が存在")

        if out_cr_pct == 0.0:
            features.append("Out-group交差反応 0% (完全特異的)")
        if in_cov_pct == 100.0:
            features.append("In-group網羅率 100%")

        candidates.append(CandidatePrimerPair(
            rank=0,
            fwd_seq=fwd_seq,
            rev_seq=rev_seq,
            fwd_tm=fwd_tm,
            rev_tm=rev_tm,
            delta_tm=round(abs(fwd_tm - rev_tm), 2),
            fwd_gc=fwd_gc,
            rev_gc=rev_gc,
            fwd_hairpin_dg=fwd_thermo.hairpin_dg,
            rev_hairpin_dg=rev_thermo.hairpin_dg,
            heterodimer_dg=hetero_dg,
            expected_product_size=prod_size,
            fwd_start_alignment=fwd_start_aln,
            fwd_end_alignment=fwd_end_aln,
            rev_start_alignment=rev_start_aln,
            rev_end_alignment=rev_end_aln,
            in_group_coverage=in_cov_pct,
            out_group_cross_reaction=out_cr_pct,
            specificity_score=spec_score,
            fwd_3prime_diff_score=fwd_3p_diff,
            rev_3prime_diff_score=rev_3p_diff,
            features_description="; ".join(features) if features else "標準的なプライマー候補"
        ))

    # Sort candidates by specificity score desc, then in-group coverage desc, then -out_cr, then -delta_tm
    candidates.sort(key=lambda c: (c.specificity_score, c.in_group_coverage, -c.out_group_cross_reaction, -c.delta_tm), reverse=True)

    for idx, c in enumerate(candidates):
        c.rank = idx + 1

    return PrimerDesignResponse(
        candidates=candidates[:25],
        differential_loci=diff_loci,
        in_group_consensus=in_consensus_aln,
        out_group_consensus=out_consensus_aln,
        total_candidates_evaluated=len(unique_raw_pairs)
    )
