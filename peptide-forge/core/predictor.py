"""
Peptide property predictor using peptides library.
"""

from typing import Dict, List, Optional
import numpy as np

try:
    from peptides import Peptide
    PEPTIDES_AVAILABLE = True
except ImportError:
    PEPTIDES_AVAILABLE = False
    print("Warning: peptides library not installed. Install with: pip install peptides")

from models.peptide import PeptideSequence
from utils.amino_acids import calculate_net_charge


class PropertyPredictor:
    """
    Predicts physicochemical properties of peptides.
    
    Uses peptides library for comprehensive property calculations.
    """
    
    def __init__(self):
        """Initialize predictor."""
        if not PEPTIDES_AVAILABLE:
            raise ImportError(
                "peptides library is required. Install with: pip install peptides==0.3.2"
            )
    
    def predict_all_properties(self, sequence: str) -> Dict[str, float]:
        """
        Predict all available properties for a sequence.
        
        Args:
            sequence: Peptide sequence (e.g., "ALAPEPTIDE")
        
        Returns:
            Dictionary with property names and values:
            {
                'molecular_weight': 843.9,
                'charge': 0.1,
                'hydrophobicity': -0.34,
                'isoelectric_point': 6.02,
                'instability_index': 38.2,
                'aliphatic_index': 75.3,
                'aromaticity': 0.1,
                'boman_index': 2.3
            }
        """
        sequence = sequence.upper().strip()
        pep = Peptide(sequence)
        
        properties = {}
        
        # Basic properties
        try:
            properties['molecular_weight'] = pep.molecular_weight()
        except:
            properties['molecular_weight'] = 0.0
        
        try:
            properties['charge'] = pep.charge(pH=7.4)
        except:
            # Fallback to simple calculation
            properties['charge'] = calculate_net_charge(sequence, ph=7.4)
        
        try:
            properties['isoelectric_point'] = pep.isoelectric_point()
        except:
            properties['isoelectric_point'] = 7.0
        
        # Hydrophobicity (Kyte-Doolittle scale)
        try:
            properties['hydrophobicity'] = pep.hydrophobicity(scale="KyteDoolittle")
        except:
            properties['hydrophobicity'] = 0.0
        
        # Stability indices
        try:
            properties['instability_index'] = pep.instability_index()
        except:
            properties['instability_index'] = 40.0
        
        try:
            properties['aliphatic_index'] = pep.aliphatic_index()
        except:
            properties['aliphatic_index'] = 50.0
        
        # Aromaticity
        try:
            properties['aromaticity'] = pep.aromaticity()
        except:
            aromatic_count = sum(sequence.count(aa) for aa in ['F', 'Y', 'W'])
            properties['aromaticity'] = aromatic_count / len(sequence) if len(sequence) > 0 else 0.0
        
        # Boman index (protein interaction potential)
        try:
            properties['boman_index'] = pep.boman()
        except:
            properties['boman_index'] = 0.0
        
        # Additional custom properties
        properties['length'] = len(sequence)
        
        return properties
    
    def predict_solubility(self, sequence: str) -> Dict[str, any]:
        """
        Predict solubility-related metrics.
        
        Returns:
            {
                'solubility_score': 0-100,
                'charge_at_ph7': float,
                'hydrophobicity': float,
                'prediction': 'High' | 'Medium' | 'Low'
            }
        
        Logic:
        - Solubility score combines charge and hydrophobicity
        - Optimal: charge between -1 and +2, negative hydrophobicity
        """
        props = self.predict_all_properties(sequence)
        
        charge = props['charge']
        hydrophob = props['hydrophobicity']
        
        # Calculate solubility score (0-100)
        score = 50.0  # Base score
        
        # Charge contribution (optimal: -1 to +2)
        if -1 <= charge <= 2:
            score += 25
        elif -2 <= charge <= 3:
            score += 15
        else:
            score -= 10
        
        # Hydrophobicity contribution (negative is better for solubility)
        if hydrophob < -0.5:
            score += 25
        elif hydrophob < 0:
            score += 15
        elif hydrophob < 0.5:
            score += 5
        else:
            score -= 15
        
        # Ensure score is in valid range
        score = max(0, min(100, score))
        
        # Classify
        if score >= 70:
            prediction = 'High'
        elif score >= 40:
            prediction = 'Medium'
        else:
            prediction = 'Low'
        
        return {
            'solubility_score': score,
            'charge_at_ph7': charge,
            'hydrophobicity': hydrophob,
            'prediction': prediction
        }
    
    def predict_stability(self, sequence: str) -> Dict[str, any]:
        """
        Predict peptide stability metrics.
        
        Returns:
            {
                'stability_score': 0-100,
                'instability_index': float,
                'aliphatic_index': float,
                'prediction': 'Stable' | 'Unstable'
            }
        
        Stable if instability_index < 40
        """
        props = self.predict_all_properties(sequence)
        
        instability = props['instability_index']
        aliphatic = props['aliphatic_index']
        
        # Calculate stability score (0-100)
        # Lower instability index is better
        if instability < 40:
            stability_score = 100 - instability
        else:
            stability_score = max(0, 60 - instability)
        
        # Aliphatic index bonus (higher is better for stability)
        if aliphatic > 70:
            stability_score += 10
        
        stability_score = max(0, min(100, stability_score))
        
        # Classify
        prediction = 'Stable' if instability < 40 else 'Unstable'
        
        return {
            'stability_score': stability_score,
            'instability_index': instability,
            'aliphatic_index': aliphatic,
            'prediction': prediction
        }
    
    def predict_cell_penetration(self, sequence: str) -> Dict[str, any]:
        """
        Predict cell-penetrating peptide (CPP) potential.
        
        Returns:
            {
                'cpp_score': 0-100,
                'charge': float,
                'hydrophobic_ratio': float,
                'prediction': 'High' | 'Low'
            }
        
        CPP characteristics:
        - Positive charge (R, K rich)
        - Length 10-30 AA
        - Moderate hydrophobicity
        """
        sequence = sequence.upper()
        props = self.predict_all_properties(sequence)
        
        charge = props['charge']
        length = len(sequence)
        
        # Count positive residues
        positive_count = sequence.count('K') + sequence.count('R') + sequence.count('H')
        positive_ratio = positive_count / length if length > 0 else 0
        
        # Count hydrophobic residues
        hydrophobic_aa = ['I', 'L', 'V', 'M', 'F', 'W', 'A']
        hydrophobic_count = sum(sequence.count(aa) for aa in hydrophobic_aa)
        hydrophobic_ratio = hydrophobic_count / length if length > 0 else 0
        
        # Calculate CPP score
        cpp_score = 0.0
        
        # Positive charge is important
        if charge > 4:
            cpp_score += 40
        elif charge > 2:
            cpp_score += 25
        elif charge > 0:
            cpp_score += 10
        
        # Moderate hydrophobicity
        if 0.3 <= hydrophobic_ratio <= 0.6:
            cpp_score += 30
        elif 0.2 <= hydrophobic_ratio <= 0.7:
            cpp_score += 15
        
        # Optimal length
        if 10 <= length <= 30:
            cpp_score += 30
        elif 8 <= length <= 35:
            cpp_score += 15
        
        cpp_score = max(0, min(100, cpp_score))
        
        # Classify
        prediction = 'High' if cpp_score >= 60 else 'Low'
        
        return {
            'cpp_score': cpp_score,
            'charge': charge,
            'positive_ratio': positive_ratio,
            'hydrophobic_ratio': hydrophobic_ratio,
            'length': length,
            'prediction': prediction
        }
    
    def predict_synthesis_difficulty(self, sequence: str) -> Dict[str, any]:
        """
        Estimate peptide synthesis difficulty.
        
        Returns:
            {
                'difficulty_score': 0-100 (higher = harder),
                'length': int,
                'problematic_residues': List[str],
                'aggregation_risk': 'High' | 'Low'
            }
        
        Difficult factors:
        - Length > 30 AA
        - High hydrophobicity (aggregation)
        - C, M (oxidation-prone)
        - Multiple consecutive hydrophobic residues
        """
        sequence = sequence.upper()
        props = self.predict_all_properties(sequence)
        
        length = len(sequence)
        hydrophob = props['hydrophobicity']
        
        difficulty_score = 0.0
        problematic = []
        
        # Length penalty
        if length > 30:
            difficulty_score += 30
        elif length > 20:
            difficulty_score += 15
        elif length > 15:
            difficulty_score += 5
        
        # Hydrophobicity (aggregation risk)
        if hydrophob > 1.0:
            difficulty_score += 30
            aggregation_risk = 'High'
        elif hydrophob > 0.5:
            difficulty_score += 15
            aggregation_risk = 'Medium'
        else:
            aggregation_risk = 'Low'
        
        # Oxidation-prone residues
        c_count = sequence.count('C')
        m_count = sequence.count('M')
        if c_count > 2:
            difficulty_score += c_count * 5
            problematic.append(f'{c_count}×C (oxidation)')
        if m_count > 2:
            difficulty_score += m_count * 3
            problematic.append(f'{m_count}×M (oxidation)')
        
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
            difficulty_score += 20
            problematic.append(f'{max_consecutive}×consecutive hydrophobic')
        
        difficulty_score = max(0, min(100, difficulty_score))
        
        return {
            'difficulty_score': difficulty_score,
            'synthesizability_score': 100 - difficulty_score,  # Inverted
            'length': length,
            'problematic_residues': problematic,
            'aggregation_risk': aggregation_risk
        }
    
    def batch_predict(self, sequences: List[str]) -> List[Dict[str, float]]:
        """
        Predict properties for multiple sequences efficiently.
        
        Args:
            sequences: List of peptide sequences
        
        Returns:
            List of property dictionaries
        """
        return [self.predict_all_properties(seq) for seq in sequences]
    
    def enrich_peptide_with_properties(self, peptide: PeptideSequence) -> PeptideSequence:
        """
        Add computed properties to a PeptideSequence object.
        
        Args:
            peptide: PeptideSequence object
        
        Returns:
            Same object with properties filled
        """
        peptide.properties = self.predict_all_properties(peptide.sequence)
        return peptide
    
    def enrich_peptides_batch(self, peptides: List[PeptideSequence]) -> List[PeptideSequence]:
        """
        Add computed properties to multiple PeptideSequence objects.
        
        Args:
            peptides: List of PeptideSequence objects
        
        Returns:
            Same objects with properties filled
        """
        for peptide in peptides:
            self.enrich_peptide_with_properties(peptide)
        return peptides
