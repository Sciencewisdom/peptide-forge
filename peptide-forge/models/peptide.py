"""
Peptide data model with properties calculation.
"""

from dataclasses import dataclass, field
from typing import Dict, Optional, List, Any
import numpy as np


@dataclass
class PeptideSequence:
    """
    Represents a peptide sequence with computed properties.
    
    Attributes:
        sequence: Amino acid sequence in single-letter code (e.g., "ALAPEPTIDE")
        properties: Dictionary of computed physicochemical properties
        score: Overall quality score (0-100)
        embedding: Optional ESM-2 embedding vector
        structure_pdb: Optional 3D structure in PDB format
        similar_peptides: List of similar known peptides
        secondary_structure: Secondary structure prediction results
        source_template: Source template if generated from template
    """
    sequence: str
    properties: Dict[str, float] = field(default_factory=dict)
    score: float = 0.0
    embedding: Optional[np.ndarray] = None
    structure_pdb: Optional[str] = None
    similar_peptides: Optional[List[Any]] = None
    secondary_structure: Optional[Any] = None
    source_template: Optional[str] = None
    
    def __post_init__(self):
        """Validate sequence format."""
        self.sequence = self.sequence.upper().strip()
    
    def to_dict(self) -> dict:
        """
        Convert to dictionary for serialization.
        
        Returns:
            Dictionary with sequence, properties, and score
        """
        return {
            'sequence': self.sequence,
            'length': len(self.sequence),
            'score': round(self.score, 2),
            **{k: round(v, 3) if isinstance(v, float) else v 
               for k, v in self.properties.items()}
        }
    
    def to_fasta(self, name: Optional[str] = None) -> str:
        """
        Convert to FASTA format.
        
        Args:
            name: Sequence name/ID (default: use score)
        
        Returns:
            FASTA format string
        """
        if name is None:
            name = f"peptide_score_{self.score:.1f}"
        
        return f">{name}\n{self.sequence}\n"
    
    def __str__(self) -> str:
        """String representation."""
        return f"PeptideSequence('{self.sequence}', score={self.score:.2f})"
    
    def __repr__(self) -> str:
        """Repr representation."""
        return self.__str__()
    
    def __len__(self) -> int:
        """Length of sequence."""
        return len(self.sequence)
    
    def __eq__(self, other) -> bool:
        """Equality comparison based on sequence."""
        if not isinstance(other, PeptideSequence):
            return False
        return self.sequence == other.sequence
    
    def __hash__(self) -> int:
        """Hash based on sequence."""
        return hash(self.sequence)
