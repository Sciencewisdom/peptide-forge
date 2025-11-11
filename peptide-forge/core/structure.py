"""
Secondary structure prediction and analysis.
"""

import numpy as np
from dataclasses import dataclass
from typing import List, Tuple


@dataclass
class SecondaryStructure:
    """Secondary structure prediction result"""
    helix_percentage: float
    sheet_percentage: float
    coil_percentage: float
    helix_positions: List[Tuple[int, int]]  # List of (start, end) positions
    amphipathicity: float  # 0-1, measure of amphipathic character
    helical_moment: float  # Eisenberg helical moment
    helix_scores: List[float]  # Per-residue helix propensity


class StructurePredictor:
    """
    Secondary structure predictor using Chou-Fasman algorithm.
    """
    
    def __init__(self):
        # Chou-Fasman helix propensities
        self.helix_propensity = {
            'A': 1.42, 'L': 1.21, 'M': 1.45, 'E': 1.51, 'K': 1.16,
            'R': 0.98, 'Q': 1.11, 'D': 1.01, 'N': 0.67, 'F': 1.13,
            'Y': 0.69, 'W': 1.08, 'I': 1.08, 'V': 1.06, 'S': 0.77,
            'T': 0.83, 'C': 0.70, 'P': 0.57, 'H': 1.00, 'G': 0.57
        }
        
        # Chou-Fasman sheet propensities
        self.sheet_propensity = {
            'V': 1.70, 'I': 1.60, 'Y': 1.47, 'F': 1.38, 'W': 1.37,
            'L': 1.30, 'T': 1.19, 'C': 1.19, 'Q': 1.10, 'M': 1.05,
            'A': 0.83, 'R': 0.93, 'N': 0.89, 'D': 0.54, 'E': 0.37,
            'K': 0.74, 'S': 0.75, 'H': 0.87, 'G': 0.75, 'P': 0.55
        }
        
        # Hydrophobicity scale (Kyte-Doolittle)
        self.hydrophobicity = {
            'I': 4.5, 'V': 4.2, 'L': 3.8, 'F': 2.8, 'C': 2.5,
            'M': 1.9, 'A': 1.8, 'G': -0.4, 'T': -0.7, 'W': -0.9,
            'S': -0.8, 'Y': -1.3, 'P': -1.6, 'H': -3.2, 'E': -3.5,
            'Q': -3.5, 'D': -3.5, 'N': -3.5, 'K': -3.9, 'R': -4.5
        }
    
    def predict(self, sequence: str) -> SecondaryStructure:
        """
        Predict secondary structure for a sequence.
        
        Args:
            sequence: Amino acid sequence
            
        Returns:
            SecondaryStructure object with predictions
        """
        # Calculate helix scores
        helix_scores = self._calculate_helix_scores(sequence)
        
        # Find helix regions
        helix_positions = self._find_helices(helix_scores)
        
        # Calculate percentages
        helix_residues = sum(end - start for start, end in helix_positions)
        helix_pct = helix_residues / len(sequence) if len(sequence) > 0 else 0.0
        
        # Simple estimation for sheet and coil
        sheet_pct = 0.15  # Simplified
        coil_pct = max(0.0, 1.0 - helix_pct - sheet_pct)
        
        # Calculate amphipathicity (if helical)
        amphipathicity = 0.0
        helical_moment = 0.0
        
        if helix_positions:
            amphipathicity = self._calculate_amphipathicity(sequence, helix_positions)
            helical_moment = self._calculate_helical_moment(sequence, helix_positions)
        
        return SecondaryStructure(
            helix_percentage=helix_pct,
            sheet_percentage=sheet_pct,
            coil_percentage=coil_pct,
            helix_positions=helix_positions,
            amphipathicity=amphipathicity,
            helical_moment=helical_moment,
            helix_scores=helix_scores
        )
    
    def _calculate_helix_scores(self, sequence: str, window: int = 6) -> List[float]:
        """Calculate per-residue helix propensity scores."""
        scores = []
        
        for i in range(len(sequence)):
            start = max(0, i - window // 2)
            end = min(len(sequence), i + window // 2 + 1)
            window_seq = sequence[start:end]
            
            avg_propensity = np.mean([
                self.helix_propensity.get(aa, 1.0) 
                for aa in window_seq
            ])
            scores.append(avg_propensity)
        
        return scores
    
    def _find_helices(
        self, 
        scores: List[float], 
        threshold: float = 1.03,
        min_length: int = 4
    ) -> List[Tuple[int, int]]:
        """Identify helix regions from propensity scores."""
        helices = []
        in_helix = False
        start = 0
        
        for i, score in enumerate(scores):
            if score > threshold and not in_helix:
                start = i
                in_helix = True
            elif score <= threshold and in_helix:
                if i - start >= min_length:
                    helices.append((start, i))
                in_helix = False
        
        # Check if helix extends to end
        if in_helix and len(scores) - start >= min_length:
            helices.append((start, len(scores)))
        
        return helices
    
    def _calculate_amphipathicity(
        self, 
        sequence: str, 
        helix_positions: List[Tuple[int, int]]
    ) -> float:
        """
        Calculate amphipathicity based on helical wheel projection.
        
        Returns:
            Amphipathicity score (0-1), where 1 indicates perfect separation
            of hydrophobic and hydrophilic faces.
        """
        if not helix_positions:
            return 0.0
        
        # Use longest helix
        longest_helix = max(helix_positions, key=lambda x: x[1] - x[0])
        helix_seq = sequence[longest_helix[0]:longest_helix[1]]
        
        if len(helix_seq) < 4:
            return 0.0
        
        # Project onto helical wheel (100 degrees per residue for α-helix)
        angle_per_residue = 100  # degrees
        hydrophobic_x, hydrophobic_y = 0.0, 0.0
        hydrophilic_x, hydrophilic_y = 0.0, 0.0
        
        for i, aa in enumerate(helix_seq):
            theta = np.radians(i * angle_per_residue)
            x = np.cos(theta)
            y = np.sin(theta)
            
            hydrophobicity = self.hydrophobicity.get(aa, 0.0)
            
            if hydrophobicity > 0:
                hydrophobic_x += x * hydrophobicity
                hydrophobic_y += y * hydrophobicity
            else:
                hydrophilic_x += x * abs(hydrophobicity)
                hydrophilic_y += y * abs(hydrophobicity)
        
        # Calculate vector magnitudes
        hphob_mag = np.sqrt(hydrophobic_x**2 + hydrophobic_y**2)
        hphil_mag = np.sqrt(hydrophilic_x**2 + hydrophilic_y**2)
        
        if hphob_mag < 1e-6 or hphil_mag < 1e-6:
            return 0.0
        
        # Calculate angle between vectors (0 = same direction, 180 = opposite)
        dot_product = (hydrophobic_x * hydrophilic_x + 
                      hydrophobic_y * hydrophilic_y)
        cos_angle = dot_product / (hphob_mag * hphil_mag)
        cos_angle = max(-1.0, min(1.0, cos_angle))  # Clamp
        
        # Convert to amphipathicity score (1 = perfectly opposite faces)
        amphipathicity = (1.0 - cos_angle) / 2.0
        
        return amphipathicity
    
    def _calculate_helical_moment(
        self, 
        sequence: str, 
        helix_positions: List[Tuple[int, int]]
    ) -> float:
        """
        Calculate helical moment (Eisenberg, 1982).
        
        Returns:
            Helical moment value
        """
        if not helix_positions:
            return 0.0
        
        # Use longest helix
        longest_helix = max(helix_positions, key=lambda x: x[1] - x[0])
        helix_seq = sequence[longest_helix[0]:longest_helix[1]]
        
        if len(helix_seq) < 4:
            return 0.0
        
        angle_per_residue = 100  # degrees for α-helix
        sum_x = 0.0
        sum_y = 0.0
        
        for i, aa in enumerate(helix_seq):
            theta = np.radians(i * angle_per_residue)
            hydrophobicity = self.hydrophobicity.get(aa, 0.0)
            sum_x += hydrophobicity * np.cos(theta)
            sum_y += hydrophobicity * np.sin(theta)
        
        moment = np.sqrt(sum_x**2 + sum_y**2) / len(helix_seq)
        return moment
    
    def get_helix_type_description(self, amphipathicity: float) -> str:
        """Get description of helix amphipathicity."""
        if amphipathicity > 0.6:
            return "高两亲性 (适合膜结合/CPP)"
        elif amphipathicity > 0.4:
            return "中等两亲性"
        elif amphipathicity > 0.2:
            return "低两亲性"
        else:
            return "无明显两亲性"
