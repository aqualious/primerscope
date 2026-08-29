import io
import re
from typing import List, Tuple
from Bio import SeqIO
from Bio.SeqRecord import SeqRecord
from ..models.schemas import SequenceItem, ParseResponse

VALID_NUCLEOTIDES = set("ATCGUN-RYSWKMBDHVN.")

def clean_sequence(seq_str: str) -> str:
    return re.sub(r"\s+", "", seq_str).upper()

def parse_sequence_file(raw_content: str, file_type: str = "fasta") -> ParseResponse:
    raw_content = raw_content.strip()
    if not raw_content:
        return ParseResponse(sequences=[], count=0, validation_warnings=["入力内容が空です。"])

    warnings: List[str] = []
    records: List[SeqRecord] = []
    
    stream = io.StringIO(raw_content)
    
    # Try parsing according to requested format or auto-detect
    detected_format = file_type.lower()
    if detected_format not in ["fasta", "genbank"]:
        if raw_content.startswith(">"):
            detected_format = "fasta"
        elif "LOCUS" in raw_content or "ORIGIN" in raw_content:
            detected_format = "genbank"
        else:
            detected_format = "fasta"

    try:
        if detected_format == "genbank":
            records = list(SeqIO.parse(stream, "genbank"))
        else:
            # First attempt standard SeqIO
            records = list(SeqIO.parse(stream, "fasta"))
    except Exception as e:
        warnings.append(f"{detected_format.upper()} パース時にエラーが発生しました: {str(e)}")

    # Fallback manual fasta parser if SeqIO parsed 0 records from FASTA-like content
    if not records and raw_content.startswith(">"):
        lines = raw_content.splitlines()
        cur_id = ""
        cur_desc = ""
        cur_seq_parts = []
        for line in lines:
            line_str = line.strip()
            if not line_str:
                continue
            if line_str.startswith(">"):
                if cur_id:
                    full_seq = "".join(cur_seq_parts)
                    records.append(SeqRecord(id=cur_id, description=cur_desc, seq=clean_sequence(full_seq)))
                header = line_str[1:].strip()
                parts = header.split(maxsplit=1)
                cur_id = parts[0] if parts else f"seq_{len(records)+1}"
                cur_desc = parts[1] if len(parts) > 1 else ""
                cur_seq_parts = []
            else:
                cur_seq_parts.append(line_str)
        if cur_id:
            full_seq = "".join(cur_seq_parts)
            records.append(SeqRecord(id=cur_id, description=cur_desc, seq=clean_sequence(full_seq)))

    # If raw plain text sequence without header
    if not records and raw_content:
        clean_seq = clean_sequence(raw_content)
        if clean_seq:
            records.append(SeqRecord(id="Sequence_1", description="Raw sequence input", seq=clean_seq))

    # Validate and build response items
    seen_ids = set()
    sequences: List[SequenceItem] = []
    
    for idx, rec in enumerate(records):
        raw_id = rec.id.strip() or f"Seq_{idx+1}"
        # Sanitize id for tree and tool compatibility (remove problematic punctuation)
        clean_id = re.sub(r"[\(\)\[\]:,;'\"]", "_", raw_id)
        if clean_id in seen_ids:
            clean_id = f"{clean_id}_{idx+1}"
            warnings.append(f"重複するID '{raw_id}' を一意なID '{clean_id}' にリネームしました。")
        seen_ids.add(clean_id)

        seq_str = clean_sequence(str(rec.seq))
        
        # Check invalid characters
        invalid_chars = set(seq_str) - VALID_NUCLEOTIDES
        if invalid_chars:
            warnings.append(f"配列 '{clean_id}' に非標準塩基が含まれています: {', '.join(sorted(invalid_chars))}")

        sequences.append(SequenceItem(
            id=clean_id,
            description=str(rec.description).strip() if rec.description else "",
            sequence=seq_str,
            length=len(seq_str)
        ))

    if len(sequences) < 2:
        warnings.append("系統樹作成および多重配列アライメントには少なくとも2本以上の配列が必要です。")

    return ParseResponse(
        sequences=sequences,
        count=len(sequences),
        validation_warnings=warnings
    )
