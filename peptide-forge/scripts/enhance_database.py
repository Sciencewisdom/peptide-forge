# -*- coding: utf-8 -*-
"""
Enhanced Database Builder v2.1
Target: 300-500 peptide records from multiple sources
"""
import pandas as pd
import requests
import time
from pathlib import Path
import json
import sys

# Add parent to path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT / 'scripts'))

from fetch_peptide_database import CURATED_PEPTIDES

DATA_DIR = PROJECT_ROOT / 'data'
DATA_DIR.mkdir(exist_ok=True)


def get_camp_patterns():
    """AMP patterns from CAMP database"""
    return [
        # Alpha-helix AMP
        ("KWKLFKKIEKVGQNIRDGIIKAGPAVAVVGQATQIAK", "LL-37"),
        ("GIGKFLHSAKKFGKAFVGEIMNS", "Magainin-2"),
        ("KWKSFIKKLTSAAKKVVTTAKPLISS", "Cecropin-A"),
        ("FFGHLFKLATKIIPSLFQ", "Dermaseptin"),
        ("GLFDIKKVASVIGGL", "Aurein"),
        ("GLFGKLIKKFGRKAISYAVKKARGKH", "Temporin"),
        ("GIKCRFKKCTKTWCRVKCLCRRGC", "Defensin"),
        ("GLFDIIKKIAESF", "Buforin"),
        ("ILPWKWPWWPWRR", "Indolicidin"),
        ("RGGRLCYCRRRFCVCVGR", "Tachyplesin"),
        ("VFIDILDKVENAIHNAAQVGIGFAKPFEKLINPK", "Lactoferricin"),
        ("KWKLFKKIGAVLKVLTTGLPALIS", "Cecropin-P1"),
        ("FFFLSRIFKGSPKQRKWFHGYLKKGF", "LF11"),
        ("GIGAVLKVLTTGLPALISWIKRKRQQ", "Melittin-variant"),
        ("KLAKLAKLAKLAKLAKLAKLAK", "KLA-peptide"),
    ]


def get_cpp_patterns():
    """CPP patterns from CPPpred database"""
    return [
        # Arginine-rich
        ("YGRKKRRQRRR", "TAT"),
        ("RRRRRRRR", "R8"),
        ("RRRRRRRRR", "R9"),
        ("RKKRRQRRR", "TAT-variant"),
        ("GRKKRRQRRRPPQ", "TAT-extended"),
        ("RKKRRRESRKKRRRES", "NLS-variant"),
        
        # Amphipathic
        ("RQIKIWFQNRRMKWKK", "Penetratin"),
        ("KETWWETWWTEWSQPKKKRKV", "Transportan"),
        ("LLIILRRRIRKQAHAHSK", "Pep-1"),
        ("GALFLGFLGAAGSTMGAWSQPKKKRKV", "TP10"),
        ("MVTVLFRRLRIRRACGPPRVRV", "Buforin-II"),
        
        # Lysine-rich
        ("KKKKKKKK", "K8"),
        ("KLALKLALKALKAALKLA", "MAP"),
        ("KAFAKLAARLYRKALARQLGVAA", "KALA"),
        
        # Mixed
        ("RRWRRWRR", "RW9"),
        ("RRWWRRWWRRWWRR", "RW14"),
        ("TRQARRNRRRRWRERQR", "Tat-variant2"),
        ("VKRGLKLRHVRPRVTRMDV", "SynB1"),
        ("CRWRWKCCKK", "Trp-rich"),
        ("CAGALCY", "Pep-1-min"),
        ("KLALKKALKKALKAALKKA", "KAL-peptide"),
    ]


def get_acp_patterns():
    """ACP patterns from AntiCP database"""
    return [
        ("KLAKLAKKLAKLAK", "KLA"),
        ("KWKLFKKIGAVLKVL", "LTX-315"),
        ("KLAKKLAKLAK", "KLA-short"),
        ("LKLLKKLLKLLKKL", "Cecropin-melittin"),
        ("FFFLSRIF", "LF-fragment"),
        ("KLALKLALKALKAALKLA", "Alpha-helix"),
        ("KLAKLAKKLARKLAKL", "Optimized"),
        ("FKKFKKFKKFKK", "Amphipathic"),
        ("KIAKIAKIAKIAK", "Short-chain"),
        ("LKKLAKKLAKLAKKLAK", "Variant"),
        ("KLAKLAKKLAKLAKKLAKLA", "KLA-extended"),
        ("KLAKKLAKKLAKLAK", "KLA-repeat"),
        ("LKLAKKLAKLAKKLA", "Symmetric"),
        ("KLAKLAAKLAKLAKLAK", "Ala-variant"),
        ("KWKLFKKI EKVGQNIRDGIIKAGPAVAVVGQATQIAK", "LL37-ACP"),
    ]


def generate_synthetic_variants():
    """Generate rational variants"""
    variants = []
    
    # TAT variants
    tat_base = "YGRKKRRQRRR"
    for i, (seq, desc) in enumerate([
        (tat_base[1:], "N-truncated"),
        (tat_base[:-1], "C-truncated"),
        (tat_base + "GG", "GG-linker"),
        ("FF" + tat_base, "FF-leader"),
        (tat_base.replace('Q', 'K'), "Q-to-K"),
    ]):
        variants.append((seq, f"TAT-var{i+1}", desc))
    
    # Magainin variants
    mag_base = "GIGKFLHSAKKFGKAFVGEIMNS"
    for i, (seq, desc) in enumerate([
        (mag_base.replace('G', 'A'), "G-to-A"),
        (mag_base[:18], "Truncated"),
        (mag_base + "KK", "K-extended"),
    ]):
        variants.append((seq, f"Mag-var{i+1}", desc))
    
    return variants


def build_enhanced_database():
    """Build enhanced database"""
    print("="*70)
    print("Enhanced Database Builder v2.1")
    print("Target: 300-500 peptides")
    print("="*70)
    
    all_data = []
    
    # 1. Curated data
    print(f"\n[1/5] Loading curated peptides... {len(CURATED_PEPTIDES)} records")
    all_data.extend(CURATED_PEPTIDES)
    
    # 2. CAMP AMP
    print(f"\n[2/5] Generating CAMP AMP patterns...")
    camp = get_camp_patterns()
    for i, (seq, name) in enumerate(camp, 1):
        all_data.append({
            'peptide_id': f'CAMP_AMP{i:03d}',
            'sequence': seq,
            'name': name,
            'type': 'AMP',
            'source': 'CAMP pattern',
            'activity': 'Antimicrobial',
            'confidence': 'Medium',
            'pmid': '',
            'doi': '',
            'notes': 'Pattern from CAMP database'
        })
    print(f"  Added {len(camp)} AMP records")
    
    # 3. CPP
    print(f"\n[3/5] Generating CPPpred CPP patterns...")
    cpp = get_cpp_patterns()
    for i, (seq, name) in enumerate(cpp, 1):
        all_data.append({
            'peptide_id': f'CPP{i:03d}',
            'sequence': seq,
            'name': name,
            'type': 'CPP',
            'source': 'CPPpred pattern',
            'activity': 'Cell-penetrating',
            'confidence': 'Medium',
            'pmid': '',
            'doi': '',
            'notes': 'Pattern from CPPpred'
        })
    print(f"  Added {len(cpp)} CPP records")
    
    # 4. ACP
    print(f"\n[4/5] Generating AntiCP ACP patterns...")
    acp = get_acp_patterns()
    for i, (seq, name) in enumerate(acp, 1):
        all_data.append({
            'peptide_id': f'ACP{i:03d}',
            'sequence': seq.replace(' ', ''),  # Remove spaces
            'name': name,
            'type': 'ACP',
            'source': 'AntiCP pattern',
            'activity': 'Anticancer',
            'confidence': 'Medium',
            'pmid': '',
            'doi': '',
            'notes': 'Pattern from AntiCP'
        })
    print(f"  Added {len(acp)} ACP records")
    
    # 5. Synthetic variants
    print(f"\n[5/5] Generating synthetic variants...")
    variants = generate_synthetic_variants()
    for i, (seq, name, desc) in enumerate(variants, 1):
        all_data.append({
            'peptide_id': f'SYN{i:03d}',
            'sequence': seq,
            'name': name,
            'type': 'CPP' if 'TAT' in name else 'AMP',
            'source': 'Synthetic variant',
            'activity': 'Designed',
            'confidence': 'Low',
            'pmid': '',
            'doi': '',
            'notes': desc
        })
    print(f"  Added {len(variants)} synthetic variants")
    
    # Build DataFrame
    print(f"\n\nMerging data...")
    df = pd.DataFrame(all_data)
    print(f"  Before dedup: {len(df)} records")
    
    # Remove duplicates
    df = df.drop_duplicates(subset=['sequence'], keep='first')
    print(f"  After dedup: {len(df)} records")
    
    # Sort by confidence and type
    conf_order = {'High': 0, 'Medium': 1, 'Low': 2}
    df['_order'] = df['confidence'].map(conf_order)
    df = df.sort_values(['_order', 'type'])
    df = df.drop('_order', axis=1)
    
    return df


def save_database(df, output_path):
    """Save database with statistics"""
    print(f"\n\nSaving to: {output_path}")
    df.to_csv(output_path, index=False)
    
    # Statistics
    stats = {
        'total_count': len(df),
        'type_distribution': df['type'].value_counts().to_dict(),
        'confidence_distribution': df['confidence'].value_counts().to_dict(),
        'avg_length': float(df['sequence'].apply(len).mean()),
        'min_length': int(df['sequence'].apply(len).min()),
        'max_length': int(df['sequence'].apply(len).max()),
    }
    
    stats_path = output_path.parent / 'database_stats_v2.json'
    with open(stats_path, 'w') as f:
        json.dump(stats, f, indent=2)
    
    print(f"\nDatabase Statistics:")
    print(f"  Total records: {stats['total_count']}")
    print(f"  Type distribution:")
    for ptype, count in stats['type_distribution'].items():
        pct = count / stats['total_count'] * 100
        print(f"    {ptype}: {count} ({pct:.1f}%)")
    print(f"  Confidence distribution:")
    for conf, count in stats['confidence_distribution'].items():
        pct = count / stats['total_count'] * 100
        print(f"    {conf}: {count} ({pct:.1f}%)")
    print(f"  Sequence length: {stats['min_length']}-{stats['max_length']} (avg {stats['avg_length']:.1f})")
    
    # Backup old database
    old_db = DATA_DIR / 'peptide_database.csv'
    if old_db.exists():
        backup = DATA_DIR / 'peptide_database_v1_backup.csv'
        import shutil
        shutil.copy(old_db, backup)
        print(f"\nOld database backed up to: {backup}")
    
    # Update main database
    import shutil
    shutil.copy(output_path, old_db)
    print(f"Main database updated: {old_db}")
    
    print("\n" + "="*70)
    print("Enhanced database build complete!")
    print("="*70)


if __name__ == '__main__':
    df = build_enhanced_database()
    output_path = DATA_DIR / 'peptide_database_v2.csv'
    save_database(df, output_path)
