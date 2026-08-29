from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field

class SequenceItem(BaseModel):
    id: str
    description: Optional[str] = ""
    sequence: str
    length: int

class ParseRequest(BaseModel):
    raw_content: str
    file_type: str = "fasta"  # "fasta" or "genbank"

class ParseResponse(BaseModel):
    sequences: List[SequenceItem]
    count: int
    validation_warnings: List[str] = []

class MsaRequest(BaseModel):
    sequences: List[SequenceItem]
    method: str = "auto"  # "mafft" or "progressive" or "auto"

class MsaResponse(BaseModel):
    aligned_sequences: List[SequenceItem]
    alignment_length: int
    method_used: str
    conservation: List[float] = []  # position-wise conservation score (0.0 to 1.0)
    consensus: str = ""

class TreeRequest(BaseModel):
    aligned_sequences: List[SequenceItem]
    method: str = "nj"  # "nj" (Neighbor Joining) or "upgma"
    distance_model: str = "identity"  # "identity", "blastn", "transversion"

class TreeNode(BaseModel):
    id: str
    name: Optional[str] = None
    branch_length: Optional[float] = 0.0
    children: Optional[List['TreeNode']] = None
    is_leaf: bool = False
    metadata: Optional[Dict[str, Any]] = None

TreeNode.model_rebuild()

class TreeResponse(BaseModel):
    newick: str
    tree_json: TreeNode
    distance_matrix: Dict[str, Dict[str, float]]
    leaf_ids: List[str]

class PrimerValidateRequest(BaseModel):
    forward_primer: str
    reverse_primer: str
    aligned_sequences: List[SequenceItem]
    in_group_ids: List[str] = []
    out_group_ids: List[str] = []
    mv_conc: float = 50.0  # mM monovalent cations
    dv_conc: float = 1.5   # mM divalent cations (Mg2+)
    dntp_conc: float = 0.2 # mM dNTPs
    dna_conc: float = 50.0 # nM primer conc

class PrimerBindingSite(BaseModel):
    seq_id: str
    start: int
    end: int
    strand: str  # "+" or "-"
    mismatches: int
    mismatches_3prime_5bp: int
    mismatch_positions: List[int]
    aligned_primer: str
    target_subseq: str
    is_amplified: bool

class PrimerPairValidationResult(BaseModel):
    seq_id: str
    is_in_group: bool
    fwd_binding: Optional[PrimerBindingSite] = None
    rev_binding: Optional[PrimerBindingSite] = None
    is_amplified: bool
    amplicon_size: Optional[int] = None
    amplicon_start: Optional[int] = None
    amplicon_end: Optional[int] = None
    amplicon_seq: Optional[str] = None

class PrimerThermodynamics(BaseModel):
    seq: str
    length: int
    tm: float
    gc_percent: float
    hairpin_dg: float
    hairpin_tm: float
    homodimer_dg: float
    homodimer_tm: float

class PrimerValidationResponse(BaseModel):
    fwd_thermo: PrimerThermodynamics
    rev_thermo: PrimerThermodynamics
    heterodimer_dg: float
    heterodimer_tm: float
    delta_tm: float
    sequence_results: List[PrimerPairValidationResult]
    in_group_coverage_percent: float
    out_group_false_positive_percent: float
    total_coverage_percent: float
    in_group_count: int
    in_group_amplified: int
    out_group_count: int
    out_group_amplified: int
    expected_amplicon_size_range: List[int]

class PrimerDesignRequest(BaseModel):
    aligned_sequences: List[SequenceItem]
    in_group_ids: List[str]
    out_group_ids: List[str]
    min_primer_size: int = 18
    opt_primer_size: int = 20
    max_primer_size: int = 25
    min_tm: float = 57.0
    opt_tm: float = 60.0
    max_tm: float = 63.0
    max_delta_tm: float = 2.0
    min_gc: float = 40.0
    opt_gc: float = 50.0
    max_gc: float = 60.0
    min_product_size: int = 100
    max_product_size: int = 600
    conservation_threshold: float = 0.90 # in-group conservation threshold
    require_3prime_variant: bool = True # ensure 3' terminal nucleotide is cluster-specific

class CandidatePrimerPair(BaseModel):
    rank: int
    fwd_seq: str
    rev_seq: str
    fwd_tm: float
    rev_tm: float
    delta_tm: float
    fwd_gc: float
    rev_gc: float
    fwd_hairpin_dg: float
    rev_hairpin_dg: float
    heterodimer_dg: float
    expected_product_size: int
    fwd_start_alignment: int
    fwd_end_alignment: int
    rev_start_alignment: int
    rev_end_alignment: int
    in_group_coverage: float # %
    out_group_cross_reaction: float # %
    specificity_score: float # 0 - 100
    fwd_3prime_diff_score: float
    rev_3prime_diff_score: float
    features_description: str

class PrimerDesignResponse(BaseModel):
    candidates: List[CandidatePrimerPair]
    differential_loci: List[Dict[str, Any]]
    in_group_consensus: str
    out_group_consensus: str
    total_candidates_evaluated: int
