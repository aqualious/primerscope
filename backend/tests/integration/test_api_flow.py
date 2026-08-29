"""
Integration Test for PrimerScope Full MVP Flow
"""
import unittest
import urllib.request
import json


class TestPrimerScopeAPIFlow(unittest.TestCase):
    BASE_URL = "http://127.0.0.1:8000/api/v1"

    def test_01_health(self):
        req = urllib.request.Request("http://127.0.0.1:8000/health")
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read().decode())
            self.assertEqual(data["status"], "healthy")
            self.assertEqual(data["version"], "1.0.0-mvp")

    def test_02_demos(self):
        req = urllib.request.Request(f"{self.BASE_URL}/demos")
        with urllib.request.urlopen(req) as resp:
            demos = json.loads(resp.read().decode())
            self.assertTrue(len(demos) >= 2)
            sftsv = next(d for d in demos if d["id"] == "sftsv-l-segment")
            self.assertIn("GGGTCCCTGAAGGAGTTGTAAA", sftsv["forward_primer"])

    def test_03_quick_validate_sftsv_multi_fasta(self):
        payload = {
            "forward_primer": "GGGTCCCTGAAGGAGTTGTAAA",
            "reverse_primer": "TGCCTTCACCAAGACTATCAAT",
            "probe": "TTGATGAGTGCTGCCTCGTGC",
            "target_input": """>SFTSV_Standard_Strain_HB29
AAGCGTCCGGGTCCCTGAAGGAGTTGTAAACCGCGAATTTGATGAGTGCTGCCTCGTGCAAAAGCTGATCGGATTGATAGTCTTGGTGAAGGCATTTGCCTA
>SFTSV_Variant_Strain_2023 1bp mismatch
AAGCGTCCGGGTCCCTGAAGGAGCTGTAAACCGCGAATTTGATGAGTGCTGCCTCGTGCAAAAGCTGATCGGATTGATAGTCTTGGTGAAGGCATTTGCCTA
>SFTSV_Variant_Strain_3prime 3prime-near mutation
AAGCGTCCGGGTCCCTGAAGGAGTTGCAACCGCGAATTTGATGAGTGCTGCCTCGTGCAAAAGCTGATCGGATTGATAGTCTTGGTGAAGGCATTTGCCTA
""",
            "min_amplicon_size": 50,
            "max_amplicon_size": 3000,
            "max_mismatches": 3,
            "max_3prime_mismatches": 2
        }
        
        req = urllib.request.Request(
            f"{self.BASE_URL}/analyses/quick-validate",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"}
        )
        with urllib.request.urlopen(req) as resp:
            res = json.loads(resp.read().decode())
            self.assertTrue(res["success"])
            summary = res["summary"]
            self.assertEqual(summary["total_sequences"], 3)
            self.assertEqual(summary["candidates_count"], 3)
            self.assertEqual(summary["perfect_match_count"], 1)
            self.assertEqual(summary["amplicon_length_range"], [85, 86])

    def test_04_save_and_reproduce(self):
        # 1. プロジェクト作成
        proj_payload = {"name": "SFTSV 2026 Surveillance Project", "description": "Testing"}
        req_proj = urllib.request.Request(
            f"{self.BASE_URL}/projects",
            data=json.dumps(proj_payload).encode("utf-8"),
            headers={"Content-Type": "application/json"}
        )
        with urllib.request.urlopen(req_proj) as resp:
            proj = json.loads(resp.read().decode())
            proj_id = proj["id"]

        # 2. 解析を実行・保存
        val_payload = {
            "forward_primer": "GGGTCCCTGAAGGAGTTGTAAA",
            "reverse_primer": "TGCCTTCACCAAGACTATCAAT",
            "target_input": ">Seq1\nAAGCGTCCGGGTCCCTGAAGGAGTTGTAAACCGCGAATTTGATGAGTGCTGCCTCGTGCAAAAGCTGATCGGATTGATAGTCTTGGTGAAGGCATTTGCCTA",
            "name": "Surveillance Run 1"
        }
        req_val = urllib.request.Request(
            f"{self.BASE_URL}/analyses/save-and-validate?project_id={proj_id}",
            data=json.dumps(val_payload).encode("utf-8"),
            headers={"Content-Type": "application/json"}
        )
        with urllib.request.urlopen(req_val) as resp:
            val_res = json.loads(resp.read().decode())
            job_id = val_res["job_id"]

        # 3. 保存された解析をIDから取得（再現性確認）
        req_get = urllib.request.Request(f"{self.BASE_URL}/analyses/{job_id}")
        with urllib.request.urlopen(req_get) as resp:
            loaded_res = json.loads(resp.read().decode())
            self.assertEqual(loaded_res["job_id"], job_id)
            self.assertEqual(loaded_res["job_name"], "Surveillance Run 1")
            self.assertEqual(loaded_res["summary"]["total_sequences"], 1)

        # 4. CSVエクスポート
        req_csv = urllib.request.Request(f"{self.BASE_URL}/analyses/{job_id}/export/csv")
        with urllib.request.urlopen(req_csv) as resp:
            csv_text = resp.read().decode("utf-8-sig")
            self.assertIn("Sequence ID", csv_text)
            self.assertIn("Seq1", csv_text)
            self.assertIn("86", csv_text)

        # 5. FASTAエクスポート
        req_fasta = urllib.request.Request(f"{self.BASE_URL}/analyses/{job_id}/export/fasta")
        with urllib.request.urlopen(req_fasta) as resp:
            fasta_text = resp.read().decode("utf-8")
            self.assertIn(">Seq1_amplicon_86bp", fasta_text)


if __name__ == "__main__":
    unittest.main()
