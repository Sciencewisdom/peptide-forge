"""
Sequence similarity search and alignment tools.
"""

from typing import List, Dict, Optional, Tuple
import numpy as np
from dataclasses import dataclass


# BLOSUM62 substitution matrix (simplified)
BLOSUM62 = {
    'A': {'A': 4, 'R': -1, 'N': -2, 'D': -2, 'C': 0, 'Q': -1, 'E': -1, 'G': 0, 'H': -2, 'I': -1, 'L': -1, 'K': -1, 'M': -1, 'F': -2, 'P': -1, 'S': 1, 'T': 0, 'W': -3, 'Y': -2, 'V': 0},
    'R': {'A': -1, 'R': 5, 'N': 0, 'D': -2, 'C': -3, 'Q': 1, 'E': 0, 'G': -2, 'H': 0, 'I': -3, 'L': -2, 'K': 2, 'M': -1, 'F': -3, 'P': -2, 'S': -1, 'T': -1, 'W': -3, 'Y': -2, 'V': -3},
    'N': {'A': -2, 'R': 0, 'N': 6, 'D': 1, 'C': -3, 'Q': 0, 'E': 0, 'G': 0, 'H': 1, 'I': -3, 'L': -3, 'K': 0, 'M': -2, 'F': -3, 'P': -2, 'S': 1, 'T': 0, 'W': -4, 'Y': -2, 'V': -3},
    'D': {'A': -2, 'R': -2, 'N': 1, 'D': 6, 'C': -3, 'Q': 0, 'E': 2, 'G': -1, 'H': -1, 'I': -3, 'L': -4, 'K': -1, 'M': -3, 'F': -3, 'P': -1, 'S': 0, 'T': -1, 'W': -4, 'Y': -3, 'V': -3},
    'C': {'A': 0, 'R': -3, 'N': -3, 'D': -3, 'C': 9, 'Q': -3, 'E': -4, 'G': -3, 'H': -3, 'I': -1, 'L': -1, 'K': -3, 'M': -1, 'F': -2, 'P': -3, 'S': -1, 'T': -1, 'W': -2, 'Y': -2, 'V': -1},
    'Q': {'A': -1, 'R': 1, 'N': 0, 'D': 0, 'C': -3, 'Q': 5, 'E': 2, 'G': -2, 'H': 0, 'I': -3, 'L': -2, 'K': 1, 'M': 0, 'F': -3, 'P': -1, 'S': 0, 'T': -1, 'W': -2, 'Y': -1, 'V': -2},
    'E': {'A': -1, 'R': 0, 'N': 0, 'D': 2, 'C': -4, 'Q': 2, 'E': 5, 'G': -2, 'H': 0, 'I': -3, 'L': -3, 'K': 1, 'M': -2, 'F': -3, 'P': -1, 'S': 0, 'T': -1, 'W': -3, 'Y': -2, 'V': -2},
    'G': {'A': 0, 'R': -2, 'N': 0, 'D': -1, 'C': -3, 'Q': -2, 'E': -2, 'G': 6, 'H': -2, 'I': -4, 'L': -4, 'K': -2, 'M': -3, 'F': -3, 'P': -2, 'S': 0, 'T': -2, 'W': -2, 'Y': -3, 'V': -3},
    'H': {'A': -2, 'R': 0, 'N': 1, 'D': -1, 'C': -3, 'Q': 0, 'E': 0, 'G': -2, 'H': 8, 'I': -3, 'L': -3, 'K': -1, 'M': -2, 'F': -1, 'P': -2, 'S': -1, 'T': -2, 'W': -2, 'Y': 2, 'V': -3},
    'I': {'A': -1, 'R': -3, 'N': -3, 'D': -3, 'C': -1, 'Q': -3, 'E': -3, 'G': -4, 'H': -3, 'I': 4, 'L': 2, 'K': -3, 'M': 1, 'F': 0, 'P': -3, 'S': -2, 'T': -1, 'W': -3, 'Y': -1, 'V': 3},
    'L': {'A': -1, 'R': -2, 'N': -3, 'D': -4, 'C': -1, 'Q': -2, 'E': -3, 'G': -4, 'H': -3, 'I': 2, 'L': 4, 'K': -2, 'M': 2, 'F': 0, 'P': -3, 'S': -2, 'T': -1, 'W': -2, 'Y': -1, 'V': 1},
    'K': {'A': -1, 'R': 2, 'N': 0, 'D': -1, 'C': -3, 'Q': 1, 'E': 1, 'G': -2, 'H': -1, 'I': -3, 'L': -2, 'K': 5, 'M': -1, 'F': -3, 'P': -1, 'S': 0, 'T': -1, 'W': -3, 'Y': -2, 'V': -2},
    'M': {'A': -1, 'R': -1, 'N': -2, 'D': -3, 'C': -1, 'Q': 0, 'E': -2, 'G': -3, 'H': -2, 'I': 1, 'L': 2, 'K': -1, 'M': 5, 'F': 0, 'P': -2, 'S': -1, 'T': -1, 'W': -1, 'Y': -1, 'V': 1},
    'F': {'A': -2, 'R': -3, 'N': -3, 'D': -3, 'C': -2, 'Q': -3, 'E': -3, 'G': -3, 'H': -1, 'I': 0, 'L': 0, 'K': -3, 'M': 0, 'F': 6, 'P': -4, 'S': -2, 'T': -2, 'W': 1, 'Y': 3, 'V': -1},
    'P': {'A': -1, 'R': -2, 'N': -2, 'D': -1, 'C': -3, 'Q': -1, 'E': -1, 'G': -2, 'H': -2, 'I': -3, 'L': -3, 'K': -1, 'M': -2, 'F': -4, 'P': 7, 'S': -1, 'T': -1, 'W': -4, 'Y': -3, 'V': -2},
    'S': {'A': 1, 'R': -1, 'N': 1, 'D': 0, 'C': -1, 'Q': 0, 'E': 0, 'G': 0, 'H': -1, 'I': -2, 'L': -2, 'K': 0, 'M': -1, 'F': -2, 'P': -1, 'S': 4, 'T': 1, 'W': -3, 'Y': -2, 'V': -2},
    'T': {'A': 0, 'R': -1, 'N': 0, 'D': -1, 'C': -1, 'Q': -1, 'E': -1, 'G': -2, 'H': -2, 'I': -1, 'L': -1, 'K': -1, 'M': -1, 'F': -2, 'P': -1, 'S': 1, 'T': 5, 'W': -2, 'Y': -2, 'V': 0},
    'W': {'A': -3, 'R': -3, 'N': -4, 'D': -4, 'C': -2, 'Q': -2, 'E': -3, 'G': -2, 'H': -2, 'I': -3, 'L': -2, 'K': -3, 'M': -1, 'F': 1, 'P': -4, 'S': -3, 'T': -2, 'W': 11, 'Y': 2, 'V': -3},
    'Y': {'A': -2, 'R': -2, 'N': -2, 'D': -3, 'C': -2, 'Q': -1, 'E': -2, 'G': -3, 'H': 2, 'I': -1, 'L': -1, 'K': -2, 'M': -1, 'F': 3, 'P': -3, 'S': -2, 'T': -2, 'W': 2, 'Y': 7, 'V': -1},
    'V': {'A': 0, 'R': -3, 'N': -3, 'D': -3, 'C': -1, 'Q': -2, 'E': -2, 'G': -3, 'H': -3, 'I': 3, 'L': 1, 'K': -2, 'M': 1, 'F': -1, 'P': -2, 'S': -2, 'T': 0, 'W': -3, 'Y': -1, 'V': 4}
}


@dataclass
class SimilarityMatch:
    """Similarity search result"""
    db_id: str
    name: str
    sequence: str
    peptide_type: str
    identity: float  # 0-1
    similarity: float  # 0-1
    alignment_score: float
    activity: str
    reference: str
    alignment_visual: str = ""


class SimilaritySearcher:
    """Sequence similarity searcher using BLOSUM62"""
    
    def __init__(self, known_peptides_path: str):
        """
        Initialize searcher with known peptides database.
        
        Args:
            known_peptides_path: Path to known_peptides.csv
        """
        import pandas as pd
        self.db = pd.read_csv(known_peptides_path)
        
    def find_similar(
        self, 
        query_seq: str, 
        top_k: int = 3,
        min_identity: float = 0.3
    ) -> List[SimilarityMatch]:
        """
        Find similar known peptides.
        
        Args:
            query_seq: Query peptide sequence
            top_k: Number of top matches to return
            min_identity: Minimum sequence identity threshold
            
        Returns:
            List of SimilarityMatch objects, sorted by similarity
        """
        results = []
        
        for idx, row in self.db.iterrows():
            db_seq = row['sequence']
            
            # Perform global alignment
            identity, similarity, score, alignment = self._align_sequences(
                query_seq, 
                db_seq
            )
            
            if identity >= min_identity:
                match = SimilarityMatch(
                    db_id=f"{row['function']}_{idx+1}",
                    name=row['name'],
                    sequence=db_seq,
                    peptide_type=row['function'],
                    identity=identity,
                    similarity=similarity,
                    alignment_score=score,
                    activity=row['activity'],
                    reference=row['reference'],
                    alignment_visual=alignment
                )
                results.append(match)
        
        # Sort by similarity score
        results.sort(key=lambda x: x.similarity, reverse=True)
        
        return results[:top_k]
    
    def _align_sequences(
        self, 
        seq1: str, 
        seq2: str
    ) -> Tuple[float, float, float, str]:
        """
        Perform global sequence alignment using Needleman-Wunsch algorithm.
        
        Args:
            seq1: First sequence
            seq2: Second sequence
            
        Returns:
            (identity, similarity, score, alignment_visual)
        """
        # Simple global alignment using dynamic programming
        gap_penalty = -10
        
        # Initialize matrix
        rows = len(seq1) + 1
        cols = len(seq2) + 1
        score_matrix = np.zeros((rows, cols))
        
        # Initialize first row and column
        for i in range(rows):
            score_matrix[i][0] = gap_penalty * i
        for j in range(cols):
            score_matrix[0][j] = gap_penalty * j
        
        # Fill matrix
        for i in range(1, rows):
            for j in range(1, cols):
                aa1 = seq1[i-1]
                aa2 = seq2[j-1]
                
                match_score = BLOSUM62.get(aa1, {}).get(aa2, 0)
                
                diagonal = score_matrix[i-1][j-1] + match_score
                up = score_matrix[i-1][j] + gap_penalty
                left = score_matrix[i][j-1] + gap_penalty
                
                score_matrix[i][j] = max(diagonal, up, left)
        
        # Traceback
        aligned_seq1 = []
        aligned_seq2 = []
        i, j = rows - 1, cols - 1
        
        while i > 0 or j > 0:
            current_score = score_matrix[i][j]
            
            if i > 0 and j > 0:
                aa1 = seq1[i-1]
                aa2 = seq2[j-1]
                match_score = BLOSUM62.get(aa1, {}).get(aa2, 0)
                diagonal = score_matrix[i-1][j-1] + match_score
                
                if current_score == diagonal:
                    aligned_seq1.insert(0, aa1)
                    aligned_seq2.insert(0, aa2)
                    i -= 1
                    j -= 1
                    continue
            
            if i > 0:
                up = score_matrix[i-1][j] + gap_penalty
                if current_score == up:
                    aligned_seq1.insert(0, seq1[i-1])
                    aligned_seq2.insert(0, '-')
                    i -= 1
                    continue
            
            if j > 0:
                left = score_matrix[i][j-1] + gap_penalty
                if current_score == left:
                    aligned_seq1.insert(0, '-')
                    aligned_seq2.insert(0, seq2[j-1])
                    j -= 1
                    continue
            
            break
        
        # Calculate identity and similarity
        matches = sum(1 for a, b in zip(aligned_seq1, aligned_seq2) 
                     if a == b and a != '-')
        non_gaps = sum(1 for a, b in zip(aligned_seq1, aligned_seq2) 
                      if a != '-' and b != '-')
        
        identity = matches / non_gaps if non_gaps > 0 else 0.0
        
        # Similarity: normalized BLOSUM score
        max_score = sum(BLOSUM62.get(aa, {}).get(aa, 4) for aa in seq1)
        similarity = score_matrix[rows-1][cols-1] / max_score if max_score > 0 else 0.0
        similarity = max(0.0, min(1.0, similarity))  # Clamp to [0, 1]
        
        # Create visual alignment
        alignment_visual = f"Query: {''.join(aligned_seq1)}\n"
        alignment_visual += f"Match: {''.join(['|' if a == b else ' ' for a, b in zip(aligned_seq1, aligned_seq2)])}\n"
        alignment_visual += f"Known: {''.join(aligned_seq2)}"
        
        return identity, similarity, score_matrix[rows-1][cols-1], alignment_visual


def format_alignment_html(seq1: str, seq2: str, name1: str = "Query", name2: str = "Known") -> str:
    """
    Format alignment as colored HTML.
    
    Args:
        seq1: First aligned sequence (may contain gaps)
        seq2: Second aligned sequence (may contain gaps)
        name1: Name for first sequence
        name2: Name for second sequence
        
    Returns:
        HTML string with colored alignment
    """
    html = f'<div style="font-family: monospace; font-size: 14px;">'
    html += f'<div><strong>{name1}:</strong> '
    
    # Color-code matches
    for a, b in zip(seq1, seq2):
        if a == '-' or b == '-':
            color = '#999'  # Gray for gaps
        elif a == b:
            color = '#2ecc71'  # Green for exact match
        elif BLOSUM62.get(a, {}).get(b, 0) > 0:
            color = '#f39c12'  # Orange for conservative
        else:
            color = '#e74c3c'  # Red for non-conservative
        
        html += f'<span style="color: {color};">{a}</span>'
    
    html += '</div><div><strong>{name2}:</strong> '
    
    for b in seq2:
        html += b
    
    html += '</div></div>'
    
    return html
