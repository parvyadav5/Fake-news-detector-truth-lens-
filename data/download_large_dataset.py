"""
Large Dataset Collector for Fake News Detection.

REQUIREMENT: Minimum 50,000 samples
APPROACH: Combine multiple verified public datasets

Datasets Used:
1. ISOT Fake News Dataset (~44,000 samples) - from working GitHub source
2. Fake-Real News Dataset (~6,300 samples)

Total Expected: ~50,000+ samples
"""

import os
import io
import pandas as pd
import requests
from pathlib import Path


# ===========================================
# WORKING DATASET SOURCES (Verified Dec 2024)
# ===========================================

# ISOT Dataset - Combined version from verified repository
ISOT_COMBINED_URL = "https://raw.githubusercontent.com/Reinforz/Fake-News-detection-with-ISOT-Dataset/main/news_articles.csv"

# Alternative: Separate True/Fake files from different repositories
ISOT_SEPARATE_URLS = [
    {
        "fake": "https://raw.githubusercontent.com/hassonor/ml-projects/main/fake-news-detector/Fake.csv",
        "true": "https://raw.githubusercontent.com/hassonor/ml-projects/main/fake-news-detector/True.csv",
    },
    {
        "fake": "https://raw.githubusercontent.com/biswabuddha14/Fake-News-Detection/master/Fake.csv",
        "true": "https://raw.githubusercontent.com/biswabuddha14/Fake-News-Detection/master/True.csv",
    },
]

# Fake or Real News dataset
FAKE_REAL_URL = "https://raw.githubusercontent.com/lutzhamel/fake-news/master/data/fake_or_real_news.csv"

# Minimum required samples
MIN_SAMPLES = 50000


def download_with_retry(url, max_retries=3, timeout=120):
    """Download content with retry logic."""
    for attempt in range(max_retries):
        try:
            print(f"   Downloading: {url[:60]}...")
            response = requests.get(url, timeout=timeout)
            response.raise_for_status()
            print(f"   ✓ Success!")
            return response.text
        except Exception as e:
            print(f"   ✗ Attempt {attempt + 1} failed: {str(e)[:40]}")
            if attempt == max_retries - 1:
                return None
    return None


def download_isot_combined():
    """Download ISOT combined dataset."""
    print("\n📥 Downloading ISOT Combined Dataset...")
    
    content = download_with_retry(ISOT_COMBINED_URL, timeout=180)
    if content is None:
        return None
    
    try:
        df = pd.read_csv(io.StringIO(content))
        print(f"   Downloaded: {len(df)} samples")
        print(f"   Columns: {df.columns.tolist()}")
        
        # Standardize columns
        if 'label' not in df.columns:
            # Look for class/category column
            for col in ['class', 'category', 'type', 'fake']:
                if col in df.columns:
                    df['label'] = df[col]
                    break
        
        # Ensure text column exists
        if 'text' not in df.columns:
            if 'content' in df.columns:
                df['text'] = df['content']
            elif 'title' in df.columns:
                df['text'] = df['title']
        
        # Convert label to 0/1 if needed
        if df['label'].dtype == object:
            label_map = {'fake': 0, 'real': 1, 'FAKE': 0, 'REAL': 1, 
                         'Fake': 0, 'Real': 1, 0: 0, 1: 1}
            df['label'] = df['label'].map(lambda x: label_map.get(x, x))
        
        return df[['text', 'label']]
        
    except Exception as e:
        print(f"   ❌ Error parsing: {str(e)}")
        return None


def download_isot_separate():
    """Download ISOT as separate Fake/True files."""
    print("\n📥 Downloading ISOT Separate Files...")
    
    for source_idx, urls in enumerate(ISOT_SEPARATE_URLS):
        print(f"\n   Trying source #{source_idx + 1}...")
        
        try:
            # Download Fake.csv
            fake_content = download_with_retry(urls["fake"], timeout=180)
            if fake_content is None:
                continue
            
            # Download True.csv
            true_content = download_with_retry(urls["true"], timeout=180)
            if true_content is None:
                continue
            
            # Parse CSVs
            fake_df = pd.read_csv(io.StringIO(fake_content))
            true_df = pd.read_csv(io.StringIO(true_content))
            
            print(f"   Fake samples: {len(fake_df)}")
            print(f"   True samples: {len(true_df)}")
            
            # Add labels
            fake_df['label'] = 0  # Fake = 0
            true_df['label'] = 1  # Real = 1
            
            # Combine title + text
            for df in [fake_df, true_df]:
                if 'title' in df.columns and 'text' in df.columns:
                    df['text'] = df['title'].fillna('') + ' ' + df['text'].fillna('')
                elif 'title' in df.columns:
                    df['text'] = df['title']
            
            # Combine
            combined = pd.concat([fake_df[['text', 'label']], true_df[['text', 'label']]], 
                                ignore_index=True)
            
            print(f"   ✅ Total ISOT samples: {len(combined)}")
            return combined
            
        except Exception as e:
            print(f"   ❌ Source failed: {str(e)[:40]}")
            continue
    
    return None


def download_fake_real_dataset():
    """Download Fake or Real News Dataset (~6,300 samples)."""
    print("\n📥 Downloading Fake-Real News Dataset...")
    
    content = download_with_retry(FAKE_REAL_URL)
    if content is None:
        return None
    
    try:
        df = pd.read_csv(io.StringIO(content))
        print(f"   Downloaded: {len(df)} samples")
        
        # Convert labels
        if 'label' in df.columns:
            df['label'] = df['label'].apply(lambda x: 1 if str(x).upper() == 'REAL' else 0)
        
        # Drop unnecessary columns
        cols_to_drop = [col for col in df.columns if 'Unnamed' in col or col == 'id']
        df = df.drop(columns=cols_to_drop, errors='ignore')
        
        return df[['text', 'label']]
        
    except Exception as e:
        print(f"   ❌ Error: {str(e)}")
        return None


def merge_and_clean(*datasets):
    """Merge datasets and clean data."""
    print("\n🔄 Merging and cleaning datasets...")
    
    valid = [df for df in datasets if df is not None and len(df) > 0]
    
    if not valid:
        print("   ❌ No valid datasets!")
        return None
    
    combined = pd.concat(valid, ignore_index=True)
    print(f"   Raw total: {len(combined)}")
    
    # Clean text
    combined['text'] = combined['text'].astype(str)
    combined = combined[combined['text'].str.strip() != '']
    combined = combined[combined['text'].str.strip() != 'nan']
    print(f"   After removing empty: {len(combined)}")
    
    # Remove duplicates
    combined = combined.drop_duplicates(subset=['text'], keep='first')
    print(f"   After deduplication: {len(combined)}")
    
    # Remove very short entries
    combined = combined[combined['text'].str.len() > 100]
    print(f"   After removing short (<100 chars): {len(combined)}")
    
    # Ensure label is int
    combined['label'] = combined['label'].astype(int)
    
    return combined


def print_stats(df):
    """Print dataset statistics."""
    print("\n📊 DATASET STATISTICS")
    print("=" * 40)
    
    total = len(df)
    fake = (df['label'] == 0).sum()
    real = (df['label'] == 1).sum()
    
    print(f"   Total samples: {total:,}")
    print(f"   Fake (0): {fake:,} ({fake/total*100:.1f}%)")
    print(f"   Real (1): {real:,} ({real/total*100:.1f}%)")
    print(f"   Balance ratio: {min(fake,real)/max(fake,real):.2f}")
    
    # Text length stats
    lengths = df['text'].str.len()
    print(f"\n   Avg text length: {lengths.mean():.0f} chars")
    print(f"   Min text length: {lengths.min():.0f} chars")
    print(f"   Max text length: {lengths.max():.0f} chars")
    
    if total >= MIN_SAMPLES:
        print(f"\n   ✅ MEETS MINIMUM REQUIREMENT ({MIN_SAMPLES:,}+)")
    else:
        print(f"\n   ⚠️  BELOW MINIMUM ({total:,} < {MIN_SAMPLES:,})")
    
    return total >= MIN_SAMPLES


def main():
    print("=" * 60)
    print("🔍 FAKE NEWS LARGE DATASET COLLECTOR")
    print(f"   Target: Minimum {MIN_SAMPLES:,} samples")
    print("=" * 60)
    
    # Try downloading ISOT combined first
    isot_df = download_isot_combined()
    
    # If combined fails, try separate files
    if isot_df is None or len(isot_df) < 40000:
        print("\n   ⚠️  Combined ISOT not available, trying separate files...")
        isot_df = download_isot_separate()
    
    # Download supplementary dataset
    fake_real_df = download_fake_real_dataset()
    
    # Merge all datasets
    final_df = merge_and_clean(isot_df, fake_real_df)
    
    if final_df is None:
        print("\n❌ FAILED: Could not create dataset")
        return False
    
    # Print statistics
    is_valid = print_stats(final_df)
    
    # Shuffle and save
    print("\n💾 Saving final dataset...")
    final_df = final_df.sample(frac=1, random_state=42).reset_index(drop=True)
    
    output_path = Path(__file__).parent / "news.csv"
    final_df.to_csv(output_path, index=False)
    
    file_size = os.path.getsize(output_path) / (1024*1024)
    print(f"   Saved to: {output_path}")
    print(f"   File size: {file_size:.2f} MB")
    
    print("\n" + "=" * 60)
    if is_valid:
        print("✅ SUCCESS! Dataset ready for training")
    else:
        print("⚠️  Dataset created but below minimum size")
        print("   Manual download from Kaggle may be required")
    print("=" * 60)
    print("\n🚀 Next: python -m ml.trainer")
    
    return is_valid


if __name__ == "__main__":
    main()
