"""
PrimerScope - FASTA and Sequence Parsing Module
"""
from typing import List, Dict, Any, Tuple
from app.engine.normalizer import normalize_sequence


class ParsedSequence:
    def __init__(self, seq_id: str, description: str, raw_sequence: str, normalized_sequence: str, warnings: List[str], invalid_chars: List[Dict[str, Any]]):
        self.seq_id = seq_id
        self.description = description
        self.raw_sequence = raw_sequence
        self.normalized_sequence = normalized_sequence
        self.warnings = warnings
        self.invalid_chars = invalid_chars
        self.length = len(normalized_sequence)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "seq_id": self.seq_id,
            "description": self.description,
            "raw_sequence": self.raw_sequence,
            "normalized_sequence": self.normalized_sequence,
            "length": self.length,
            "warnings": self.warnings,
            "invalid_chars": self.invalid_chars
        }


def parse_fasta_or_raw(text: str, default_name: str = "Target_Sequence") -> Tuple[List[ParsedSequence], List[str]]:
    """
    FASTA形式または素の塩基配列テキストを解析し、ParsedSequenceのリストを返す。
    Multi-FASTAにも対応。
    """
    global_errors: List[str] = []
    results: List[ParsedSequence] = []
    
    cleaned_input = text.strip()
    if not cleaned_input:
        return [], ["入力データが空です。"]

    lines = cleaned_input.splitlines()
    
    # FASTA形式かどうか判定（最初の有効行が '>' で始まるか）
    is_fasta = any(line.strip().startswith(">") for line in lines)
    
    if not is_fasta:
        # 単一のプレーンテキスト配列
        norm_seq, warnings, invalid_chars = normalize_sequence(cleaned_input)
        if not norm_seq and not invalid_chars:
            global_errors.append("有効な塩基配列が見つかりませんでした。")
        else:
            results.append(ParsedSequence(
                seq_id=default_name,
                description="Plain text input",
                raw_sequence=cleaned_input,
                normalized_sequence=norm_seq,
                warnings=warnings,
                invalid_chars=invalid_chars
            ))
        return results, global_errors

    # FASTA / Multi-FASTA パース
    current_header = ""
    current_desc = ""
    current_seq_chunks = []
    seen_ids = set()
    
    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.startswith(">"):
            # 前のエントリを確定
            if current_header or current_seq_chunks:
                raw_seq = "".join(current_seq_chunks)
                norm_seq, warnings, invalid_chars = normalize_sequence(raw_seq)
                
                seq_id = current_header
                if seq_id in seen_ids:
                    warnings.append(f"Sequence ID '{seq_id}' が重複していたため自動識別子を付与しました。")
                    idx = 2
                    while f"{seq_id}_{idx}" in seen_ids:
                        idx += 1
                    seq_id = f"{seq_id}_{idx}"
                seen_ids.add(seq_id)
                
                results.append(ParsedSequence(
                    seq_id=seq_id,
                    description=current_desc,
                    raw_sequence=raw_seq,
                    normalized_sequence=norm_seq,
                    warnings=warnings,
                    invalid_chars=invalid_chars
                ))
            
            # 新しいヘッダー
            header_content = stripped[1:].strip()
            parts = header_content.split(None, 1)
            current_header = parts[0] if parts else f"Sequence_{len(results)+1}"
            current_desc = parts[1] if len(parts) > 1 else ""
            current_seq_chunks = []
        else:
            current_seq_chunks.append(stripped)

    # 最後のブロックを追加
    if current_header or current_seq_chunks:
        raw_seq = "".join(current_seq_chunks)
        norm_seq, warnings, invalid_chars = normalize_sequence(raw_seq)
        seq_id = current_header if current_header else f"Sequence_{len(results)+1}"
        if seq_id in seen_ids:
            warnings.append(f"Sequence ID '{seq_id}' が重複していたため自動識別子を付与しました。")
            idx = 2
            while f"{seq_id}_{idx}" in seen_ids:
                idx += 1
            seq_id = f"{seq_id}_{idx}"
        seen_ids.add(seq_id)
        
        results.append(ParsedSequence(
            seq_id=seq_id,
            description=current_desc,
            raw_sequence=raw_seq,
            normalized_sequence=norm_seq,
            warnings=warnings,
            invalid_chars=invalid_chars
        ))

    if not results:
        global_errors.append("FASTA形式から有効な配列レコードを抽出できませんでした。")

    return results, global_errors
