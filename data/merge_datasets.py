"""
Merge ISOT Dataset with existing data.

Combines:
1. ISOT Fake.csv (~23,000 samples)
2. ISOT True.csv (~21,000 samples)
3. Existing news.csv (~6,000 samples)

Target: 50,000+ samples for training
"""

import pandas as pd
from pathlib import Path
import os

# Paths
DATA_DIR = Path(__file__).parent
FAKE_PATH = DATA_DIR / "Fake.csv"
TRUE_PATH = DATA_DIR / "True.csv"
EXISTING_PATH = DATA_DIR / "news.csv"
OUTPUT_PATH = DATA_DIR / "final_dataset.csv"

MIN_SAMPLES = 50000


def load_isot_dataset():
    """Load and combine ISOT Fake and True CSVs."""
    print("\n📂 Loading ISOT Dataset...")
    
    # Load Fake.csv
    print(f"   Loading Fake.csv...")
    fake_df = pd.read_csv(FAKE_PATH)
    print(f"   ✓ Fake samples: {len(fake_df):,}")
    
    # Load True.csv
    print(f"   Loading True.csv...")
    true_df = pd.read_csv(TRUE_PATH)
    print(f"   ✓ True samples: {len(true_df):,}")
    
    # Add labels: Fake = 0, Real = 1
    fake_df['label'] = 0
    true_df['label'] = 1
    
    # Combine title + text for richer content
    for df in [fake_df, true_df]:
        if 'title' in df.columns and 'text' in df.columns:
            df['text'] = df['title'].fillna('') + ' ' + df['text'].fillna('')
        elif 'title' in df.columns:
            df['text'] = df['title']
    
    # Keep only text and label
    fake_df = fake_df[['text', 'label']]
    true_df = true_df[['text', 'label']]
    
    # Combine
    isot_combined = pd.concat([fake_df, true_df], ignore_index=True)
    print(f"   ✅ ISOT Total: {len(isot_combined):,} samples")
    
    return isot_combined


def load_existing_dataset():
    """Load existing news.csv if present."""
    if not EXISTING_PATH.exists():
        print("\n   ℹ️  No existing news.csv found")
        return None
    
    print(f"\n📂 Loading existing dataset...")
    df = pd.read_csv(EXISTING_PATH)
    print(f"   ✓ Existing samples: {len(df):,}")
    return df[['text', 'label']]


def clean_and_merge(*datasets):
    """Clean and merge all datasets."""
    print("\n🔄 Merging and cleaning...")
    
    valid = [df for df in datasets if df is not None and len(df) > 0]
    combined = pd.concat(valid, ignore_index=True)
    print(f"   Raw total: {len(combined):,}")
    
    # Clean
    combined['text'] = combined['text'].astype(str)
    combined = combined[combined['text'].str.strip() != '']
    combined = combined[combined['text'].str.strip().str.lower() != 'nan']
    print(f"   After removing empty: {len(combined):,}")
    
    # Remove duplicates
    combined = combined.drop_duplicates(subset=['text'], keep='first')
    print(f"   After deduplication: {len(combined):,}")
    
    # Remove very short entries
    combined = combined[combined['text'].str.len() > 100]
    print(f"   After removing short entries: {len(combined):,}")
    
    # Ensure label is int
    combined['label'] = combined['label'].astype(int)
    
    return combined


def print_final_stats(df):
    """Print final dataset statistics."""
    print("\n" + "=" * 60)
    print("📊 FINAL DATASET STATISTICS")
    print("=" * 60)
    
    total = len(df)
    fake = (df['label'] == 0).sum()
    real = (df['label'] == 1).sum()
    
    print(f"   Total samples: {total:,}")
    print(f"   Fake (0): {fake:,} ({fake/total*100:.1f}%)")
    print(f"   Real (1): {real:,} ({real/total*100:.1f}%)")
    print(f"   Balance ratio: {min(fake,real)/max(fake,real):.2f}")
    
    # Text length stats
    lengths = df['text'].str.len()
    print(f"\n   Avg text length: {lengths.mean():,.0f} chars")
    print(f"   Min text length: {lengths.min():,.0f} chars")
    print(f"   Max text length: {lengths.max():,.0f} chars")
    
    # Size check
    if total >= MIN_SAMPLES:
        print(f"\n   ✅ MEETS MINIMUM REQUIREMENT ({MIN_SAMPLES:,}+)")
        return True
    else:
        print(f"\n   ⚠️  BELOW MINIMUM ({total:,} < {MIN_SAMPLES:,})")
        return False


def main():
    print("=" * 60)
    print("🔍 FAKE NEWS DATASET MERGER")
    print(f"   Target: {MIN_SAMPLES:,}+ samples")
    print("=" * 60)
    
    # Load ISOT
    isot_df = load_isot_dataset()
    
    # Load existing
    existing_df = load_existing_dataset()
    
    # Merge
    final_df = clean_and_merge(isot_df, existing_df)
    
    # Stats
    is_valid = print_final_stats(final_df)
    
    # Shuffle and save
    print("\n💾 Saving final dataset...")
    final_df = final_df.sample(frac=1, random_state=42).reset_index(drop=True)
    final_df.to_csv(OUTPUT_PATH, index=False)
    
    file_size = os.path.getsize(OUTPUT_PATH) / (1024 * 1024)
    print(f"   Saved to: {OUTPUT_PATH}")
    print(f"   File size: {file_size:.2f} MB")
    
    print("\n" + "=" * 60)
    if is_valid:
        print("✅ SUCCESS! Dataset ready for training")
        print("=" * 60)
        print("\n🚀 Run training with:")
        print("   python -m ml.trainer")
    else:
        print("⚠️  Dataset below minimum - check data sources")
    print("=" * 60)
    
    return is_valid


if __name__ == "__main__":
    main()
