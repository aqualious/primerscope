import shutil
import subprocess
import tempfile
import os
from typing import List, Tuple
from collections import Counter
from Bio import SeqIO
from Bio.SeqRecord import SeqRecord
from Bio.Seq import Seq
from Bio.Align import PairwiseAligner
import numpy as np

from ..models.schemas import SequenceItem, MsaResponse

def run_mafft_msa(sequences: List[SequenceItem]) -> Tuple[List[SequenceItem], bool]:
    """Runs MAFFT via subprocess if installed."""
    mafft_bin = shutil.which("mafft")
    if not mafft_bin:
        return [], False

    with tempfile.NamedTemporaryFile(mode="w", suffix=".fasta", delete=False) as in_f:
        in_path = in_f.name
        for s in sequences:
            in_f.write(f">{s.id}\n{s.sequence.replace('-', '')}\n")

    out_path = in_path + ".aligned.fasta"
    try:
        cmd = [mafft_bin, "--auto", "--quiet", in_path]
        res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
        aligned_records = list(SeqIO.parse(io.StringIO(res.stdout), "fasta"))
        aligned_items = []
        for r in aligned_records:
            seq_str = str(r.seq).upper()
            aligned_items.append(SequenceItem(
                id=r.id,
                description=str(r.description),
                sequence=seq_str,
                length=len(seq_str)
            ))
        return aligned_items, True
    except Exception:
        return [], False
    finally:
        if os.path.exists(in_path):
            os.remove(in_path)
        if os.path.exists(out_path):
            os.remove(out_path)

def pure_python_progressive_msa(sequences: List[SequenceItem]) -> List[SequenceItem]:
    """
    Robust Pure-Python progressive multiple sequence alignment.
    Uses Biopython PairwiseAligner with affine gap penalties and progressive profile alignment.
    """
    clean_seqs = [(s.id, s.description, s.sequence.replace("-", "").upper()) for s in sequences]
    n = len(clean_seqs)
    if n == 0:
        return []
    if n == 1:
        return [SequenceItem(id=clean_seqs[0][0], description=clean_seqs[0][1], sequence=clean_seqs[0][2], length=len(clean_seqs[0][2]))]

    aligner = PairwiseAligner()
    aligner.mode = 'global'
    aligner.match_score = 2.0
    aligner.mismatch_score = -1.0
    aligner.open_gap_score = -3.0
    aligner.extend_gap_score = -0.5

    # 1. Pairwise distance estimation
    # Pick the longest / most central sequence as initial master profile
    lengths = [len(s[2]) for s in clean_seqs]
    ref_idx = int(np.argmax(lengths))
    
    # Progressive profile accumulator
    # Master alignment representation: list of aligned strings
    ref_id, ref_desc, ref_seq = clean_seqs[ref_idx]
    
    # Align all other sequences progressively against master
    # and adjust gaps across the profile
    # For robust consistency, pairwise align each sequence to the reference
    profile_aligned: List[Tuple[str, str, str]] = [] # (id, desc, aligned_seq)
    
    # First pairwise alignment of all sequences against ref_seq
    pair_alignments = []
    for i in range(n):
        if i == ref_idx:
            pair_alignments.append((ref_seq, ref_seq))
            continue
        tgt_seq = clean_seqs[i][2]
        try:
            alns = aligner.align(ref_seq, tgt_seq)
            best_aln = alns[0]
            # formatted alignment gives aligned strings
            aln_ref_str = best_aln[0]
            aln_tgt_str = best_aln[1]
            pair_alignments.append((aln_ref_str, aln_tgt_str))
        except Exception:
            # Fallback simple pad
            max_l = max(len(ref_seq), len(tgt_seq))
            pair_alignments.append((ref_seq.ljust(max_l, '-'), tgt_seq.ljust(max_l, '-')))

    # Merge all pairwise alignments by projecting gaps onto the reference sequence
    # Collect all gap insertion positions into ref_seq
    # ref_seq length = L. Between base k and k+1, what is the max gap inserted by any sequence?
    ref_len = len(ref_seq)
    # gaps_before[k]: max number of gaps inserted before ref_seq[k] (k from 0 to ref_len)
    gaps_before = [0] * (ref_len + 1)
    
    # Track per sequence how gaps are distributed
    seq_gap_maps = []
    for i in range(n):
        if i == ref_idx:
            seq_gap_maps.append([(0, ref_seq[k]) for k in range(ref_len)] + [(0, '')])
            continue
        aln_ref_str, aln_tgt_str = pair_alignments[i]
        
        # Parse alignment
        cur_ref_pos = 0
        cur_gaps = 0
        cur_tgt_chars = []
        mapping = [] # for each pos in ref_seq, (gaps_inserted_before, tgt_char_matching_ref)
        
        for r_ch, t_ch in zip(aln_ref_str, aln_tgt_str):
            if r_ch == '-':
                cur_gaps += 1
                cur_tgt_chars.append(t_ch)
            else:
                mapping.append((cur_gaps, cur_tgt_chars, t_ch))
                if cur_gaps > gaps_before[cur_ref_pos]:
                    gaps_before[cur_ref_pos] = cur_gaps
                cur_ref_pos += 1
                cur_gaps = 0
                cur_tgt_chars = []
        # trailing gaps
        if cur_gaps > gaps_before[cur_ref_pos]:
            gaps_before[cur_ref_pos] = cur_gaps
        mapping.append((cur_gaps, cur_tgt_chars, ''))
        seq_gap_maps.append(mapping)

    # Build final aligned strings
    final_aligned_seqs = []
    for i in range(n):
        seq_id, seq_desc, raw_seq = clean_seqs[i]
        if i == ref_idx:
            parts = []
            for k in range(ref_len):
                parts.append('-' * gaps_before[k])
                parts.append(ref_seq[k])
            parts.append('-' * gaps_before[ref_len])
            final_aligned_seqs.append(SequenceItem(
                id=seq_id,
                description=seq_desc,
                sequence="".join(parts),
                length=len("".join(parts))
            ))
        else:
            mapping = seq_gap_maps[i]
            parts = []
            for k in range(ref_len):
                cur_gaps, cur_tgt_chars, t_ch = mapping[k]
                # Insert tgt characters that aligned to gaps in ref
                inserted = "".join(cur_tgt_chars)
                pad = '-' * (gaps_before[k] - len(inserted))
                parts.append(inserted + pad)
                parts.append(t_ch)
            # trailing
            cur_gaps, cur_tgt_chars, _ = mapping[ref_len]
            inserted = "".join(cur_tgt_chars)
            pad = '-' * (gaps_before[ref_len] - len(inserted))
            parts.append(inserted + pad)
            
            res_str = "".join(parts)
            final_aligned_seqs.append(SequenceItem(
                id=seq_id,
                description=seq_desc,
                sequence=res_str,
                length=len(res_str)
            ))

    return final_aligned_seqs

def compute_conservation_and_consensus(aligned_sequences: List[SequenceItem]) -> Tuple[List[float], str]:
    if not aligned_sequences:
        return [], ""
    
    aln_len = len(aligned_sequences[0].sequence)
    num_seqs = len(aligned_sequences)
    conservation = []
    consensus_chars = []

    for pos in range(aln_len):
        col_chars = [s.sequence[pos].upper() for s in aligned_sequences]
        # Ignore purely non-nucleotide or count non-gaps
        valid_chars = [c for c in col_chars if c not in "-."]
        if not valid_chars:
            conservation.append(0.0)
            consensus_chars.append("-")
            continue

        counter = Counter(valid_chars)
        most_common_char, most_common_count = counter.most_common(1)[0]
        score = most_common_count / num_seqs
        conservation.append(round(score, 4))
        consensus_chars.append(most_common_char if score >= 0.5 else "N")

    return conservation, "".join(consensus_chars)

def perform_msa(sequences: List[SequenceItem], method: str = "auto") -> MsaResponse:
    if len(sequences) <= 1:
        aln = [SequenceItem(id=s.id, description=s.description, sequence=s.sequence, length=len(s.sequence)) for s in sequences]
        cons, consensus_seq = compute_conservation_and_consensus(aln)
        return MsaResponse(
            aligned_sequences=aln,
            alignment_length=len(aln[0].sequence) if aln else 0,
            method_used="direct",
            conservation=cons,
            consensus=consensus_seq
        )

    aligned_items = []
    method_used = ""

    if method in ["auto", "mafft"]:
        aligned_items, ok = run_mafft_msa(sequences)
        if ok:
            method_used = "MAFFT v7"
    
    if not aligned_items:
        aligned_items = pure_python_progressive_msa(sequences)
        method_used = "Progressive Profile MSA (Pure-Python)"

    conservation, consensus_seq = compute_conservation_and_consensus(aligned_items)
    aln_len = len(aligned_items[0].sequence) if aligned_items else 0

    return MsaResponse(
        aligned_sequences=aligned_items,
        alignment_length=aln_len,
        method_used=method_used,
        conservation=conservation,
        consensus=consensus_seq
    )
