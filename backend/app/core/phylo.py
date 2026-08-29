import io
import uuid
from typing import List, Dict, Tuple, Any
from Bio.Phylo.TreeConstruction import DistanceCalculator, DistanceTreeConstructor, _DistanceMatrix
from Bio import Phylo
from Bio.Align import MultipleSeqAlignment
from Bio.SeqRecord import SeqRecord
from Bio.Seq import Seq

from ..models.schemas import SequenceItem, TreeNode, TreeResponse

def build_phylo_tree(aligned_sequences: List[SequenceItem], method: str = "nj", distance_model: str = "identity") -> TreeResponse:
    if len(aligned_sequences) < 2:
        raise ValueError("系統樹を構築するには2配列以上必要です。")

    records = [SeqRecord(Seq(s.sequence), id=s.id, description=s.description or "") for s in aligned_sequences]
    alignment = MultipleSeqAlignment(records)

    # 1. Calculate distance matrix
    model_name = distance_model.lower()
    if model_name not in ["identity", "blastn", "transversion"]:
        model_name = "identity"
    
    calculator = DistanceCalculator(model_name)
    dm = calculator.get_distance(alignment)

    # Format distance matrix dict
    names = dm.names
    matrix_dict: Dict[str, Dict[str, float]] = {}
    for i, n1 in enumerate(names):
        matrix_dict[n1] = {}
        for j, n2 in enumerate(names):
            matrix_dict[n1][n2] = round(float(dm[i, j]), 4)

    # 2. Construct Tree
    constructor = DistanceTreeConstructor(calculator, method=method.lower())
    tree = constructor.build_tree(alignment)
    tree.ladderize()

    # 3. Export Newick string
    newick_stream = io.StringIO()
    Phylo.write(tree, newick_stream, "newick")
    newick_str = newick_stream.getvalue().strip()

    # 4. Convert to TreeNode JSON format for D3 / frontend
    node_id_counter = 0

    def clade_to_node(clade) -> TreeNode:
        nonlocal node_id_counter
        node_id_counter += 1
        
        is_leaf = clade.is_terminal()
        node_name = clade.name if clade.name else (f"Node_{node_id_counter}" if not is_leaf else f"Leaf_{node_id_counter}")
        node_id = f"node_{node_id_counter}"
        
        branch_len = float(clade.branch_length) if clade.branch_length is not None else 0.01

        children = []
        if not is_leaf and clade.clades:
            children = [clade_to_node(c) for c in clade.clades]

        metadata: Dict[str, Any] = {
            "confidence": float(clade.confidence) if clade.confidence is not None else None
        }
        
        # Match description if leaf
        if is_leaf:
            matched_seq = next((s for s in aligned_sequences if s.id == clade.name), None)
            if matched_seq:
                metadata["description"] = matched_seq.description
                metadata["length"] = matched_seq.length

        return TreeNode(
            id=node_id,
            name=node_name,
            branch_length=round(branch_len, 5),
            children=children if children else None,
            is_leaf=is_leaf,
            metadata=metadata
        )

    root_node = clade_to_node(tree.root)
    leaf_ids = [s.id for s in aligned_sequences]

    return TreeResponse(
        newick=newick_str,
        tree_json=root_node,
        distance_matrix=matrix_dict,
        leaf_ids=leaf_ids
    )
