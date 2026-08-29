"""
Unit Tests for PrimerScope Analysis Engine (unittest & pytest compatible)
"""
import unittest
from app.engine.normalizer import normalize_sequence, reverse_complement, matches_base
from app.engine.properties import calculate_gc_content, calculate_tm_wallace, evaluate_oligo_properties
from app.engine.fasta_parser import parse_fasta_or_raw
from app.engine.binding import find_binding_sites
from app.engine.insilico_pcr import run_insilico_pcr
from app.engine.validator_service import validate_primers_against_sequences


class TestPrimerScopeEngine(unittest.TestCase):

    def test_normalizer(self):
        # 小文字、空白、U->T変換
        seq, warns, errs = normalize_sequence("  augc tact gaa \n ")
        self.assertEqual(seq, "ATGCTACTGAA")
        self.assertEqual(len(errs), 0)
        self.assertTrue(any("RNA塩基" in w for w in warns))

        # 不正文字
        seq2, warns2, errs2 = normalize_sequence("ATGXZT")
        self.assertEqual(len(errs2), 2)  # X, Z

    def test_reverse_complement(self):
        self.assertEqual(reverse_complement("ATGC"), "GCAT")
        self.assertEqual(reverse_complement("AATTCCGG"), "CCGGAATT")
        # IUPAC
        self.assertEqual(reverse_complement("R"), "Y")

    def test_iupac_matching(self):
        self.assertTrue(matches_base("A", "A"))
        self.assertTrue(matches_base("A", "R"))  # R is A or G
        self.assertFalse(matches_base("C", "R"))

    def test_oligo_properties(self):
        props = evaluate_oligo_properties("ATGCGATCGATCGATC")
        self.assertEqual(props["length"], 16)
        self.assertEqual(props["gc_content"], 50.0)
        self.assertTrue(props["basic_tm"] > 0)

    def test_fasta_parser(self):
        fasta_text = """>Seq1 SARS-CoV-2 Spike
ATGCGATCGATCGATCGATC
>Seq2 Mutant
ATGCGATCGATAGATCGATC
"""
        seqs, errs = parse_fasta_or_raw(fasta_text)
        self.assertEqual(len(errs), 0)
        self.assertEqual(len(seqs), 2)
        self.assertEqual(seqs[0].seq_id, "Seq1")
        self.assertEqual(seqs[1].seq_id, "Seq2")

    def test_insilico_pcr_perfect_match(self):
        # ターゲット配列: 100bp
        # 1..20: Forward Primer
        # 81..100: Reverse Primer の逆相補 (RC)
        fwd = "ATGCGATCGATCGATCGATC"  # 20bp
        rev = "GCTAGCTAGCTAGCTAGCTA"  # 20bp
        rev_rc = reverse_complement(rev)
        
        middle = "A" * 60
        target = fwd + middle + rev_rc  # 20 + 60 + 20 = 100bp
        
        pcr_res = run_insilico_pcr(
            target_seq=target,
            forward_seq=fwd,
            reverse_seq=rev
        )
        
        self.assertEqual(pcr_res["forward_sites_count"], 1)
        self.assertEqual(pcr_res["reverse_sites_count"], 1)
        self.assertEqual(len(pcr_res["amplicon_candidates"]), 1)
        
        amp = pcr_res["primary_amplicon"]
        self.assertEqual(amp["length"], 100)
        self.assertEqual(amp["start_pos"], 1)
        self.assertEqual(amp["end_pos"], 100)
        self.assertEqual(amp["forward_binding"]["mismatch_count"], 0)
        self.assertEqual(amp["reverse_binding"]["mismatch_count"], 0)

    def test_validator_service_full_flow(self):
        fwd = "ATGCGATCGATCGATCGATC"
        rev = "GCTAGCTAGCTAGCTAGCTA"
        rev_rc = reverse_complement(rev)
        
        # Seq1: 完全一致 (100bp)
        # Seq2: Forwardの3'末端ミスマッチ (100bp)
        target1 = fwd + "A" * 60 + rev_rc
        target2 = fwd[:-1] + "T" + "A" * 60 + rev_rc
        
        fasta_input = f">Seq1\n{target1}\n>Seq2\n{target2}"
        
        res = validate_primers_against_sequences(
            forward_primer=fwd,
            reverse_primer=rev,
            target_input=fasta_input
        )
        
        self.assertTrue(res["success"])
        summary = res["summary"]
        self.assertEqual(summary["total_sequences"], 2)
        self.assertEqual(summary["candidates_count"], 2)
        self.assertEqual(summary["perfect_match_count"], 1)
        self.assertEqual(summary["three_prime_mismatch_count"], 1)


if __name__ == "__main__":
    unittest.main()
