"""
Peptide scoring system to rank candidates.
"""

from typing import Dict, List, Optional
import numpy as np
from models.peptide import PeptideSequence
from core.predictor import PropertyPredictor


class PeptideScorer:
    """
    Scores and ranks peptide candidates based on multiple criteria.
    """
    
    def __init__(self, weights: Optional[Dict[str, float]] = None):
        """
        Initialize scorer with custom weights.
        
        Args:
            weights: Dictionary of scoring weights, e.g.:
            {
                'solubility': 0.3,
                'stability': 0.3,
                'synthesizability': 0.2,
                'novelty': 0.2
            }
        """
        self.weights = weights or {
            'solubility': 0.3,
            'stability': 0.3,
            'synthesizability': 0.2,
            'novelty': 0.2
        }
        
        self.predictor = PropertyPredictor()
    
    def score_peptide(
        self,
        peptide: PeptideSequence,
        requirements: Optional[Dict[str, any]] = None
    ) -> float:
        """
        Calculate overall score for a peptide.
        
        Args:
            peptide: PeptideSequence object with computed properties
            requirements: Optional user requirements, e.g.:
            {
                'min_charge': 0,
                'max_length': 20,
                'require_cpp': True
            }
        
        Returns:
            Score from 0-100
        
        Algorithm:
            1. Calculate subscores for each criterion
            2. Apply weighted average
            3. Apply penalties for violating requirements
        """
        # Ensure properties are computed
        if not peptide.properties:
            peptide = self.predictor.enrich_peptide_with_properties(peptide)
        
        # Calculate subscores
        solubility_score = self._calculate_solubility_subscore(peptide.properties)
        stability_score = self._calculate_stability_subscore(peptide.properties)
        synthesizability_score = self._calculate_synthesizability_subscore(peptide.sequence)
        novelty_score = self._calculate_novelty_subscore(peptide.sequence, None)
        
        # Weighted sum
        total_score = (
            self.weights['solubility'] * solubility_score +
            self.weights['stability'] * stability_score +
            self.weights['synthesizability'] * synthesizability_score +
            self.weights['novelty'] * novelty_score
        )
        
        # Apply requirement penalties
        if requirements:
            total_score = self._apply_requirements_penalties(
                total_score, peptide, requirements
            )
        
        # Ensure score is in valid range
        return max(0.0, min(100.0, total_score))
    
    def _calculate_solubility_subscore(self, properties: Dict) -> float:
        """
        Convert solubility properties to 0-100 score.
        
        Logic:
        - Optimal charge: -1 to +2
        - Optimal hydrophobicity: < 0 (hydrophilic)
        """
        charge = properties.get('charge', 0)
        hydrophob = properties.get('hydrophobicity', 0)
        
        score = 50.0
        
        # Charge contribution
        if -1 <= charge <= 2:
            score += 30
        elif -2 <= charge <= 3:
            score += 15
        else:
            score -= 15
        
        # Hydrophobicity contribution
        if hydrophob < -0.5:
            score += 20
        elif hydrophob < 0:
            score += 10
        elif hydrophob < 0.5:
            score += 0
        else:
            score -= 15
        
        return max(0, min(100, score))
    
    def _calculate_stability_subscore(self, properties: Dict) -> float:
        """
        Convert stability properties to 0-100 score.
        
        Logic:
        - Instability index < 40 is good
        - Higher aliphatic index is better
        """
        instability = properties.get('instability_index', 40)
        aliphatic = properties.get('aliphatic_index', 50)
        
        # Base score from instability index
        if instability < 40:
            score = 100 - instability  # 100 to 60
        else:
            score = max(0, 60 - (instability - 40))  # 60 to 0
        
        # Bonus from aliphatic index
        if aliphatic > 80:
            score += 10
        elif aliphatic > 60:
            score += 5
        
        return max(0, min(100, score))
    
    def _calculate_synthesizability_subscore(self, sequence: str) -> float:
        """
        Score based on synthesis difficulty.
        
        Penalties:
        - Length > 25: -10 points
        - High C/M content: -5 points per residue
        - Consecutive hydrophobic: -10 points
        """
        sequence = sequence.upper()
        length = len(sequence)
        
        score = 100.0
        
        # Length penalty
        if length > 30:
            score -= 30
        elif length > 25:
            score -= 20
        elif length > 20:
            score -= 10
        
        # Oxidation-prone residues
        c_count = sequence.count('C')
        m_count = sequence.count('M')
        score -= c_count * 5
        score -= m_count * 3
        
        # Consecutive hydrophobic residues
        hydrophobic = set(['I', 'L', 'V', 'M', 'F', 'W', 'A', 'P'])
        consecutive_count = 0
        max_consecutive = 0
        for aa in sequence:
            if aa in hydrophobic:
                consecutive_count += 1
                max_consecutive = max(max_consecutive, consecutive_count)
            else:
                consecutive_count = 0
        
        if max_consecutive >= 5:
            score -= 20
        elif max_consecutive >= 4:
            score -= 10
        
        return max(0, min(100, score))
    
    def _calculate_novelty_subscore(
        self,
        sequence: str,
        known_sequences: Optional[List[str]] = None
    ) -> float:
        """
        Score based on novelty (dissimilarity to known peptides).
        
        Uses simple Hamming distance or sequence similarity.
        If no known sequences provided, returns neutral score.
        """
        if not known_sequences:
            return 50.0  # Neutral score when no reference
        
        # Calculate minimum similarity to known sequences
        min_similarity = 100.0
        
        for known in known_sequences:
            if len(sequence) != len(known):
                # Different lengths - use normalized comparison
                continue
            
            # Calculate Hamming distance
            matches = sum(a == b for a, b in zip(sequence, known))
            similarity = (matches / len(sequence)) * 100
            min_similarity = min(min_similarity, similarity)
        
        # Higher dissimilarity = higher novelty
        novelty_score = 100 - min_similarity
        
        return max(0, min(100, novelty_score))
    
    def _apply_requirements_penalties(
        self,
        score: float,
        peptide: PeptideSequence,
        requirements: Dict[str, any]
    ) -> float:
        """
        Apply penalties for not meeting user requirements.
        
        Args:
            score: Current score
            peptide: PeptideSequence object
            requirements: Dictionary of requirements
        
        Returns:
            Modified score
        """
        # Length requirements
        if 'min_length' in requirements:
            if len(peptide.sequence) < requirements['min_length']:
                score *= 0.5
        
        if 'max_length' in requirements:
            if len(peptide.sequence) > requirements['max_length']:
                score *= 0.5
        
        # Charge requirements
        if 'min_charge' in requirements:
            charge = peptide.properties.get('charge', 0)
            if charge < requirements['min_charge']:
                score *= 0.7
        
        if 'max_charge' in requirements:
            charge = peptide.properties.get('charge', 0)
            if charge > requirements['max_charge']:
                score *= 0.7
        
        # Molecular weight requirements
        if 'max_molecular_weight' in requirements:
            mw = peptide.properties.get('molecular_weight', 0)
            if mw > requirements['max_molecular_weight']:
                score *= 0.6
        
        # CPP requirement
        if requirements.get('require_cpp', False):
            cpp_result = self.predictor.predict_cell_penetration(peptide.sequence)
            if cpp_result['cpp_score'] < 50:
                score *= 0.5
        
        return score
    
    def rank_peptides(
        self,
        peptides: List[PeptideSequence],
        top_k: int = 10,
        requirements: Optional[Dict[str, any]] = None
    ) -> List[PeptideSequence]:
        """
        Rank peptides by score and return top K.
        
        Args:
            peptides: List of PeptideSequence objects
            top_k: Number of top candidates to return
            requirements: Optional requirements for scoring
        
        Returns:
            Sorted list of top K peptides
        """
        # Score all peptides
        for peptide in peptides:
            peptide.score = self.score_peptide(peptide, requirements)
        
        # Sort by score descending
        sorted_peptides = sorted(peptides, key=lambda p: p.score, reverse=True)
        
        # Return top K
        return sorted_peptides[:top_k]
    
    def score_and_rank_batch(
        self,
        peptides: List[PeptideSequence],
        top_k: Optional[int] = None,
        requirements: Optional[Dict[str, any]] = None
    ) -> List[PeptideSequence]:
        """
        Score and rank a batch of peptides efficiently.
        
        Args:
            peptides: List of PeptideSequence objects
            top_k: Number of top candidates to return (None = all)
            requirements: Optional requirements for scoring
        
        Returns:
            Sorted list of peptides
        """
        # Ensure all have properties
        peptides = self.predictor.enrich_peptides_batch(peptides)
        
        # Rank them
        if top_k:
            return self.rank_peptides(peptides, top_k, requirements)
        else:
            return self.rank_peptides(peptides, len(peptides), requirements)
    
    def get_score_breakdown(self, peptide: PeptideSequence) -> Dict[str, float]:
        """
        Get detailed score breakdown for a peptide.
        
        Args:
            peptide: PeptideSequence object
        
        Returns:
            Dictionary with individual subscores
        """
        if not peptide.properties:
            peptide = self.predictor.enrich_peptide_with_properties(peptide)
        
        return {
            'solubility': self._calculate_solubility_subscore(peptide.properties),
            'stability': self._calculate_stability_subscore(peptide.properties),
            'synthesizability': self._calculate_synthesizability_subscore(peptide.sequence),
            'novelty': self._calculate_novelty_subscore(peptide.sequence, None),
            'total': peptide.score
        }
