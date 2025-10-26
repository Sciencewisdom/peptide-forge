"""
Amino acid constants and properties.
"""

# Standard 20 amino acids
AMINO_ACIDS = "ACDEFGHIKLMNPQRSTVWY"

# Amino acid properties
AA_PROPERTIES = {
    'A': {'name': 'Alanine', 'hydrophobic': True, 'polar': False, 'charge': 0},
    'C': {'name': 'Cysteine', 'hydrophobic': True, 'polar': True, 'charge': 0},
    'D': {'name': 'Aspartic acid', 'hydrophobic': False, 'polar': True, 'charge': -1},
    'E': {'name': 'Glutamic acid', 'hydrophobic': False, 'polar': True, 'charge': -1},
    'F': {'name': 'Phenylalanine', 'hydrophobic': True, 'polar': False, 'charge': 0},
    'G': {'name': 'Glycine', 'hydrophobic': False, 'polar': False, 'charge': 0},
    'H': {'name': 'Histidine', 'hydrophobic': False, 'polar': True, 'charge': 0.1},
    'I': {'name': 'Isoleucine', 'hydrophobic': True, 'polar': False, 'charge': 0},
    'K': {'name': 'Lysine', 'hydrophobic': False, 'polar': True, 'charge': 1},
    'L': {'name': 'Leucine', 'hydrophobic': True, 'polar': False, 'charge': 0},
    'M': {'name': 'Methionine', 'hydrophobic': True, 'polar': False, 'charge': 0},
    'N': {'name': 'Asparagine', 'hydrophobic': False, 'polar': True, 'charge': 0},
    'P': {'name': 'Proline', 'hydrophobic': True, 'polar': False, 'charge': 0},
    'Q': {'name': 'Glutamine', 'hydrophobic': False, 'polar': True, 'charge': 0},
    'R': {'name': 'Arginine', 'hydrophobic': False, 'polar': True, 'charge': 1},
    'S': {'name': 'Serine', 'hydrophobic': False, 'polar': True, 'charge': 0},
    'T': {'name': 'Threonine', 'hydrophobic': False, 'polar': True, 'charge': 0},
    'V': {'name': 'Valine', 'hydrophobic': True, 'polar': False, 'charge': 0},
    'W': {'name': 'Tryptophan', 'hydrophobic': True, 'polar': False, 'charge': 0},
    'Y': {'name': 'Tyrosine', 'hydrophobic': True, 'polar': True, 'charge': 0},
}

# Conservative mutation preferences
MUTATION_PREFERENCES = {
    # Hydrophobic
    'I': ['L', 'V', 'M', 'A'],
    'L': ['I', 'V', 'M', 'A'],
    'V': ['I', 'L', 'A'],
    'M': ['L', 'I', 'V'],
    'A': ['V', 'G', 'S'],
    
    # Aromatic
    'F': ['Y', 'W', 'L'],
    'Y': ['F', 'W'],
    'W': ['Y', 'F'],
    
    # Positive
    'K': ['R', 'H'],
    'R': ['K', 'H'],
    'H': ['K', 'R'],
    
    # Negative
    'D': ['E', 'N'],
    'E': ['D', 'Q'],
    
    # Polar
    'S': ['T', 'A', 'C'],
    'T': ['S', 'A'],
    'N': ['D', 'Q', 'S'],
    'Q': ['E', 'N'],
    
    # Special
    'C': ['S', 'A'],
    'G': ['A', 'S'],
    'P': ['A', 'G'],
}

# Hydrophobicity scales (Kyte-Doolittle)
HYDROPHOBICITY = {
    'I': 4.5, 'V': 4.2, 'L': 3.8, 'F': 2.8, 'C': 2.5,
    'M': 1.9, 'A': 1.8, 'G': -0.4, 'T': -0.7, 'S': -0.8,
    'W': -0.9, 'Y': -1.3, 'P': -1.6, 'H': -3.2, 'E': -3.5,
    'Q': -3.5, 'D': -3.5, 'N': -3.5, 'K': -3.9, 'R': -4.5,
}


def is_valid_sequence(sequence: str) -> bool:
    """
    Check if sequence contains only valid amino acids.
    
    Args:
        sequence: Peptide sequence
    
    Returns:
        True if valid, False otherwise
    """
    if not sequence:
        return False
    return all(aa in AMINO_ACIDS for aa in sequence.upper())


def get_amino_acid_composition(sequence: str) -> dict:
    """
    Calculate amino acid composition.
    
    Args:
        sequence: Peptide sequence
    
    Returns:
        Dictionary with AA frequencies, e.g. {'A': 0.2, 'C': 0.1, ...}
    """
    if not sequence:
        return {}
    
    sequence = sequence.upper()
    total = len(sequence)
    composition = {}
    
    for aa in AMINO_ACIDS:
        count = sequence.count(aa)
        if count > 0:
            composition[aa] = count / total
    
    return composition


def calculate_net_charge(sequence: str, ph: float = 7.4) -> float:
    """
    Calculate approximate net charge at given pH.
    
    Args:
        sequence: Peptide sequence
        ph: pH value (default 7.4)
    
    Returns:
        Net charge (positive or negative)
    """
    sequence = sequence.upper()
    charge = 0.0
    
    # Count charged residues
    charge += sequence.count('K')  # +1
    charge += sequence.count('R')  # +1
    charge += sequence.count('H') * 0.1  # partially positive at pH 7.4
    charge -= sequence.count('D')  # -1
    charge -= sequence.count('E')  # -1
    
    # Add terminal charges (simplified)
    charge += 1  # N-terminus
    charge -= 1  # C-terminus
    
    return charge
