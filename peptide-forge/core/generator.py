"""
Peptide sequence generator using mutation-based approach.
Generates candidate sequences from template peptides.
"""

from typing import List, Optional, Set
import random
import numpy as np
from models.peptide import PeptideSequence
from utils.amino_acids import AMINO_ACIDS, MUTATION_PREFERENCES


class PeptideGenerator:
    """
    Generates peptide sequences using intelligent mutation strategies.
    
    Methods:
        generate_from_template: Mutate existing peptide
        generate_random: Create random sequences
        generate_focused: Generate sequences targeting specific properties
    """
    
    def __init__(self, seed: Optional[int] = None):
        """
        Initialize generator with optional random seed.
        
        Args:
            seed: Random seed for reproducibility
        """
        if seed is not None:
            random.seed(seed)
            np.random.seed(seed)
        
        self.amino_acids_list = list(AMINO_ACIDS)
    
    def generate_from_template(
        self,
        template: str,
        num_candidates: int = 100,
        mutation_rate: float = 0.3,
        max_mutations: int = 3,
        allowed_positions: Optional[List[int]] = None
    ) -> List[PeptideSequence]:
        """
        Generate candidate peptides by mutating a template sequence.
        
        Args:
            template: Template peptide sequence (e.g., "YGRKKRRQRRR")
            num_candidates: Number of variants to generate
            mutation_rate: Probability of mutating each position (0-1)
            max_mutations: Maximum mutations per candidate
            allowed_positions: Specific positions to mutate (None = all)
        
        Returns:
            List of PeptideSequence objects
        
        Algorithm:
            1. For each candidate:
                - Randomly select 1-max_mutations positions
                - Replace with conservative substitution
            2. Remove duplicates
            3. Create PeptideSequence objects
        """
        template = template.upper().strip()
        candidates = []
        seen_sequences = {template}  # Include template to avoid regenerating it
        
        attempts = 0
        max_attempts = num_candidates * 10  # Avoid infinite loop
        
        while len(candidates) < num_candidates and attempts < max_attempts:
            attempts += 1
            
            # Select mutation positions
            positions = self._select_mutation_positions(
                len(template),
                mutation_rate,
                max_mutations,
                allowed_positions
            )
            
            if not positions:
                # No mutations, skip
                continue
            
            # Create mutated sequence
            sequence_list = list(template)
            for pos in positions:
                original_aa = template[pos]
                new_aa = self._get_conservative_mutation(original_aa)
                sequence_list[pos] = new_aa
            
            new_sequence = ''.join(sequence_list)
            
            # Check for duplicates
            if new_sequence not in seen_sequences:
                seen_sequences.add(new_sequence)
                peptide = PeptideSequence(sequence=new_sequence)
                candidates.append(peptide)
        
        return candidates
    
    def _select_mutation_positions(
        self,
        sequence_length: int,
        mutation_rate: float,
        max_mutations: int,
        allowed_positions: Optional[List[int]] = None
    ) -> List[int]:
        """
        Select positions to mutate based on mutation rate.
        
        Returns:
            List of position indices to mutate
        """
        if allowed_positions is not None:
            available_positions = allowed_positions
        else:
            available_positions = list(range(sequence_length))
        
        if not available_positions:
            return []
        
        # Determine number of mutations
        num_mutations = random.randint(1, min(max_mutations, len(available_positions)))
        
        # Select positions with mutation_rate probability
        selected = []
        for _ in range(num_mutations):
            if random.random() < mutation_rate and available_positions:
                pos = random.choice(available_positions)
                selected.append(pos)
                available_positions.remove(pos)
        
        return selected
    
    def _get_conservative_mutation(self, original_aa: str) -> str:
        """
        Get a conservative amino acid substitution.
        
        Args:
            original_aa: Original amino acid (single letter)
        
        Returns:
            Substitute amino acid (biased towards similar properties)
        
        Conservative substitution rules:
        - Hydrophobic -> Hydrophobic (I, L, V, M)
        - Positive -> Positive (K, R, H)
        - Negative -> Negative (D, E)
        - Polar -> Polar (S, T, N, Q)
        - Aromatic -> Aromatic (F, Y, W)
        """
        original_aa = original_aa.upper()
        
        if original_aa in MUTATION_PREFERENCES:
            # 80% chance of conservative mutation
            if random.random() < 0.8:
                return random.choice(MUTATION_PREFERENCES[original_aa])
        
        # 20% chance of random mutation (more exploration)
        all_aa = [aa for aa in self.amino_acids_list if aa != original_aa]
        return random.choice(all_aa)
    
    def generate_random(
        self,
        length: int,
        num_sequences: int = 100,
        amino_acid_distribution: Optional[dict] = None
    ) -> List[PeptideSequence]:
        """
        Generate completely random peptide sequences.
        
        Args:
            length: Sequence length
            num_sequences: Number to generate
            amino_acid_distribution: Custom AA frequency (None = uniform)
        
        Returns:
            List of random PeptideSequence objects
        """
        sequences = []
        seen_sequences = set()
        
        # Prepare weights for sampling
        if amino_acid_distribution:
            aa_list = list(amino_acid_distribution.keys())
            weights = [amino_acid_distribution[aa] for aa in aa_list]
        else:
            aa_list = self.amino_acids_list
            weights = None
        
        attempts = 0
        max_attempts = num_sequences * 10
        
        while len(sequences) < num_sequences and attempts < max_attempts:
            attempts += 1
            
            # Generate random sequence
            if weights:
                sequence = ''.join(np.random.choice(aa_list, size=length, p=weights))
            else:
                sequence = ''.join(random.choices(aa_list, k=length))
            
            # Check for duplicates
            if sequence not in seen_sequences:
                seen_sequences.add(sequence)
                peptide = PeptideSequence(sequence=sequence)
                sequences.append(peptide)
        
        return sequences
    
    def generate_focused(
        self,
        target_property: str,
        target_value: float,
        length: int,
        num_sequences: int = 100
    ) -> List[PeptideSequence]:
        """
        Generate sequences targeting specific property values.
        
        Args:
            target_property: Property to optimize ('charge', 'hydrophobicity', etc.)
            target_value: Desired property value
            length: Sequence length
            num_sequences: Number to generate
        
        Returns:
            List of PeptideSequence objects biased towards target
        
        Example:
            generator.generate_focused('charge', 5.0, 15)
            # Generates sequences with net charge ~+5
        """
        sequences = []
        
        if target_property == 'charge':
            # Bias towards charged residues
            if target_value > 0:
                # Positive charge: use more K, R
                distribution = {aa: 0.03 for aa in AMINO_ACIDS}
                distribution['K'] = 0.25
                distribution['R'] = 0.25
                distribution['H'] = 0.15
            elif target_value < 0:
                # Negative charge: use more D, E
                distribution = {aa: 0.03 for aa in AMINO_ACIDS}
                distribution['D'] = 0.25
                distribution['E'] = 0.25
            else:
                # Neutral
                distribution = None
        
        elif target_property == 'hydrophobicity':
            # Bias towards hydrophobic residues
            if target_value > 0:
                # More hydrophobic
                distribution = {aa: 0.02 for aa in AMINO_ACIDS}
                for aa in ['I', 'L', 'V', 'M', 'F', 'W', 'A']:
                    distribution[aa] = 0.12
            else:
                # More hydrophilic
                distribution = {aa: 0.02 for aa in AMINO_ACIDS}
                for aa in ['K', 'R', 'D', 'E', 'N', 'Q', 'S', 'T']:
                    distribution[aa] = 0.12
        
        else:
            # Unknown property, use uniform distribution
            distribution = None
        
        # Normalize distribution if needed
        if distribution:
            total = sum(distribution.values())
            distribution = {aa: v/total for aa, v in distribution.items()}
        
        # Generate sequences
        sequences = self.generate_random(
            length=length,
            num_sequences=num_sequences,
            amino_acid_distribution=distribution
        )
        
        return sequences
    
    def generate_from_multiple_templates(
        self,
        templates: List[str],
        num_candidates_per_template: int = 50,
        **kwargs
    ) -> List[PeptideSequence]:
        """
        Generate candidates from multiple template sequences.
        
        Args:
            templates: List of template sequences
            num_candidates_per_template: Number to generate per template
            **kwargs: Additional arguments for generate_from_template
        
        Returns:
            Combined list of PeptideSequence objects
        """
        all_candidates = []
        seen_sequences = set()
        
        for template in templates:
            candidates = self.generate_from_template(
                template=template,
                num_candidates=num_candidates_per_template,
                **kwargs
            )
            
            # Filter duplicates across all templates
            for peptide in candidates:
                if peptide.sequence not in seen_sequences:
                    seen_sequences.add(peptide.sequence)
                    all_candidates.append(peptide)
        
        return all_candidates
