"""
PrimerScope - My Primer Validator Core Service
"""
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
from app.engine.normalizer import normalize_sequence, reverse_complement
from app.engine.properties import evaluate_oligo_properties
from app.engine.fasta_parser import parse_fasta_or_raw, ParsedSequence
from app.engine.binding import find_binding_sites
from app.engine.insilico_pcr import run_insilico_pcr
from app.engine.classifier import classify_pcr_result

ALGORITHM_VERSION = "1.0.0-mvp"


def validate_primers_against_sequences(
    forward_primer: str,
    reverse_primer: str,
    target_input: str,
    probe: Optional[str] = None,
    min_amplicon_size: int = 50,
    max_amplicon_size: int = 3000,
    max_mismatches: int = 3,
    max_3prime_mismatches: int = 1,
    na_conc_mM: float = 50.0,
    primer_conc_nM: float = 200.0
) -> Dict[str, Any]:
    """
    ユーザーが入力したプライマー（+Probe）および配列群（FASTA/Text）を検証し、
    総合サマリーおよび配列別の詳細結果を返す。
    """
    timestamp = datetime.now(timezone.utc).isoformat()

    # 1. プライマーの正規化と物性評価
    fwd_norm, fwd_warns, fwd_errs = normalize_sequence(forward_primer)
    rev_norm, rev_warns, rev_errs = normalize_sequence(reverse_primer)
    
    probe_norm, probe_warns, probe_errs = ("", [], [])
    if probe and probe.strip():
        probe_norm, probe_warns, probe_errs = normalize_sequence(probe)

    if fwd_errs or rev_errs or probe_errs:
        return {
            "success": False,
            "error_type": "INVALID_PRIMER_SEQUENCE",
            "errors": {
                "forward_errors": fwd_errs,
                "reverse_errors": rev_errs,
                "probe_errors": probe_errs
            },
            "warnings": fwd_warns + rev_warns + probe_warns
        }

    fwd_props = evaluate_oligo_properties(fwd_norm, na_conc_mM, primer_conc_nM)
    rev_props = evaluate_oligo_properties(rev_norm, na_conc_mM, primer_conc_nM)
    probe_props = evaluate_oligo_properties(probe_norm, na_conc_mM, primer_conc_nM) if probe_norm else None

    # 2. 対象配列のパース
    parsed_seqs, parse_errors = parse_fasta_or_raw(target_input)
    if parse_errors:
        return {
            "success": False,
            "error_type": "INVALID_FASTA_FORMAT",
            "errors": {"sequence_errors": parse_errors},
            "warnings": []
        }

    # 3. 各配列に対する In-silico PCR と判定
    sequence_results: List[Dict[str, Any]] = []
    
    classification_counts = {
        "high_compatibility": 0,
        "compatible_with_caution": 0,
        "low_compatibility": 0,
        "no_candidate": 0,
        "inconclusive": 0
    }
    
    total_sequences = len(parsed_seqs)
    candidates_count = 0
    perfect_match_count = 0
    three_prime_mismatch_count = 0
    amplicon_lengths = []

    for seq_item in parsed_seqs:
        if not seq_item.normalized_sequence:
            classification_counts["inconclusive"] += 1
            sequence_results.append({
                "seq_id": seq_item.seq_id,
                "description": seq_item.description,
                "length": 0,
                "classification": "inconclusive",
                "classification_display": "判定不能",
                "reasons": ["有効な配列データが抽出できませんでした。"],
                "reason_codes": ["LOW_SEQUENCE_QUALITY"],
                "amplicon": None,
                "all_candidates_count": 0,
                "warnings": seq_item.warnings,
                "invalid_chars": seq_item.invalid_chars
            })
            continue

        # In-silico PCR
        pcr_res = run_insilico_pcr(
            target_seq=seq_item.normalized_sequence,
            forward_seq=fwd_norm,
            reverse_seq=rev_norm,
            probe_seq=probe_norm,
            min_amplicon_size=min_amplicon_size,
            max_amplicon_size=max_amplicon_size,
            max_mismatches=max_mismatches,
            max_3prime_mismatches=max_3prime_mismatches
        )

        # 判定区分と理由生成
        eval_res = classify_pcr_result(pcr_res, fwd_props, rev_props, probe_norm)
        
        cls_key = eval_res["classification"]
        classification_counts[cls_key] = classification_counts.get(cls_key, 0) + 1
        
        primary_amp = pcr_res.get("primary_amplicon")
        if primary_amp:
            candidates_count += 1
            amplicon_lengths.append(primary_amp["length"])
            
            fwd_b = primary_amp["forward_binding"]
            rev_b = primary_amp["reverse_binding"]
            if fwd_b["mismatch_count"] == 0 and rev_b["mismatch_count"] == 0:
                perfect_match_count += 1
            if fwd_b["three_prime_mismatches_5bp"] > 0 or rev_b["three_prime_mismatches_5bp"] > 0:
                three_prime_mismatch_count += 1

        sequence_results.append({
            "seq_id": seq_item.seq_id,
            "description": seq_item.description,
            "length": seq_item.length,
            "classification": eval_res["classification"],
            "classification_display": eval_res["classification_display"],
            "reasons": eval_res["reasons"],
            "reason_codes": eval_res["reason_codes"],
            "primary_amplicon": primary_amp,
            "all_candidates_count": len(pcr_res.get("amplicon_candidates", [])),
            "forward_binding_count": pcr_res.get("forward_sites_count", 0),
            "reverse_binding_count": pcr_res.get("reverse_sites_count", 0),
            "warnings": seq_item.warnings + ([eval_res["disclaimer"]] if eval_res.get("disclaimer") else []),
            "invalid_chars": seq_item.invalid_chars
        })

    # 4. 全体総合判定 (Overall Assessment)
    if total_sequences == 0:
        overall_classification = "inconclusive"
        overall_display = "データなし"
    elif classification_counts["high_compatibility"] == total_sequences:
        overall_classification = "high_compatibility"
        overall_display = "適合性が高い"
    elif (classification_counts["high_compatibility"] + classification_counts["compatible_with_caution"]) > 0:
        overall_classification = "compatible_with_caution"
        overall_display = "注意付きで適合"
    elif classification_counts["low_compatibility"] > 0:
        overall_classification = "low_compatibility"
        overall_display = "適合性が低い可能性"
    else:
        overall_classification = "no_candidate"
        overall_display = "増幅候補なし"

    amp_min_len = min(amplicon_lengths) if amplicon_lengths else 0
    amp_max_len = max(amplicon_lengths) if amplicon_lengths else 0

    # サマリー理由文の構築
    summary_key_points = []
    summary_key_points.append(f"{total_sequences} 配列中 {candidates_count} 配列で増幅候補を確認しました（候補率: {round((candidates_count/max(total_sequences, 1))*100, 1)}%）。")
    if candidates_count > 0:
        summary_key_points.append(f"完全一致配列数: {perfect_match_count} 件 / 3'末端ミスマッチ検出: {three_prime_mismatch_count} 件")
        if amp_min_len == amp_max_len:
            summary_key_points.append(f"予測アンプリコン長: {amp_min_len} bp")
        else:
            summary_key_points.append(f"予測アンプリコン長: {amp_min_len} ～ {amp_max_len} bp")
    
    if classification_counts["no_candidate"] > 0:
        summary_key_points.append(f"{classification_counts['no_candidate']} 配列で有効なプライマー結合対が見つかりませんでした。")

    return {
        "success": True,
        "metadata": {
            "algorithm_version": ALGORITHM_VERSION,
            "analyzed_at": timestamp,
            "parameters": {
                "min_amplicon_size": min_amplicon_size,
                "max_amplicon_size": max_amplicon_size,
                "max_mismatches": max_mismatches,
                "max_3prime_mismatches": max_3prime_mismatches,
                "na_conc_mM": na_conc_mM,
                "primer_conc_nM": primer_conc_nM
            }
        },
        "primers": {
            "forward": {
                "raw_sequence": forward_primer,
                "normalized_sequence": fwd_norm,
                "properties": fwd_props,
                "warnings": fwd_warns
            },
            "reverse": {
                "raw_sequence": reverse_primer,
                "normalized_sequence": rev_norm,
                "properties": rev_props,
                "warnings": rev_warns
            },
            "probe": {
                "raw_sequence": probe or "",
                "normalized_sequence": probe_norm,
                "properties": probe_props,
                "warnings": probe_warns
            } if probe_norm else None
        },
        "summary": {
            "total_sequences": total_sequences,
            "candidates_count": candidates_count,
            "perfect_match_count": perfect_match_count,
            "three_prime_mismatch_count": three_prime_mismatch_count,
            "overall_classification": overall_classification,
            "overall_display": overall_display,
            "classification_counts": classification_counts,
            "amplicon_length_range": [amp_min_len, amp_max_len],
            "key_points": summary_key_points,
            "disclaimer": "本判定はIn-silico解析に基づく予測であり、実際のPCR反応や増幅成功を保証または断定するものではありません。実験的検証を推奨します。"
        },
        "sequence_results": sequence_results
    }
