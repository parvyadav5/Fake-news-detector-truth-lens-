"""
Dataset Merger Script
Merges multiple datasets: LIAR, FakeNewsNet, original data, and user feedback.
"""

import pandas as pd
from pathlib import Path
import json
import sys

# Paths
DATA_DIR = Path(__file__).parent.parent / "data"
LIAR_DIR = DATA_DIR / "liar"
FAKENEWSNET_DIR = DATA_DIR / "fakenewsnet"
ISOT_DIR = DATA_DIR / "isot"
FEEDBACK_FILE = DATA_DIR / "feedback" / "user_feedback.jsonl"
OUTPUT_FILE = DATA_DIR / "merged_dataset.csv"


def load_liar_dataset():
    """
    Load LIAR dataset and convert to binary labels.
    
    LIAR labels:
    - pants-fire, false, barely-true -> FAKE (0)
    - half-true, mostly-true, true -> REAL (1)
    """
    print("📂 Loading LIAR dataset...")
    
    # LIAR TSV format: ID, label, statement, subject, speaker, job, state, party, ...
    columns = ['id', 'label', 'statement', 'subject', 'speaker', 'job', 
               'state', 'party', 'barely_true', 'false', 'half_true', 
               'mostly_true', 'pants_fire', 'context']
    
    all_data = []
    
    for file in ['train.tsv', 'valid.tsv', 'test.tsv']:
        filepath = LIAR_DIR / file
        if filepath.exists():
            df = pd.read_csv(filepath, sep='\t', header=None, names=columns)
            print(f"   Loaded {len(df)} samples from {file}")
            all_data.append(df)
    
    if not all_data:
        print("❌ No LIAR data files found!")
        return pd.DataFrame()
    
    liar_df = pd.concat(all_data, ignore_index=True)
    
    # Convert labels to binary
    # FAKE: pants-fire, false, barely-true
    # REAL: half-true, mostly-true, true
    fake_labels = ['pants-fire', 'false', 'barely-true']
    real_labels = ['half-true', 'mostly-true', 'true']
    
    def convert_label(label):
        if label in fake_labels:
            return 0
        elif label in real_labels:
            return 1
        else:
            return None
    
    liar_df['binary_label'] = liar_df['label'].apply(convert_label)
    liar_df = liar_df.dropna(subset=['binary_label'])
    liar_df['binary_label'] = liar_df['binary_label'].astype(int)
    
    # Keep only text and label
    result = pd.DataFrame({
        'text': liar_df['statement'],
        'label': liar_df['binary_label'],
        'source': 'liar'
    })
    
    print(f"   Total LIAR samples: {len(result)}")
    print(f"   Label distribution: Fake={len(result[result['label']==0])}, Real={len(result[result['label']==1])}")
    
    return result


def load_fakenewsnet_dataset():
    """
    Load FakeNewsNet dataset (PolitiFact + GossipCop headlines).
    
    Uses titles as text since full articles require API access.
    Great for training on short statements/headlines.
    """
    print("\n📂 Loading FakeNewsNet dataset...")
    
    if not FAKENEWSNET_DIR.exists():
        print("   FakeNewsNet directory not found")
        return pd.DataFrame()
    
    all_data = []
    
    # Load fake news headlines
    fake_files = ['politifact_fake.csv', 'gossipcop_fake.csv']
    for filename in fake_files:
        filepath = FAKENEWSNET_DIR / filename
        if filepath.exists():
            try:
                df = pd.read_csv(filepath)
                if 'title' in df.columns:
                    df = df[['title']].copy()
                    df['label'] = 0  # Fake
                    df['source'] = 'fakenewsnet'
                    df = df.rename(columns={'title': 'text'})
                    df = df.dropna(subset=['text'])
                    all_data.append(df)
                    print(f"   Loaded {len(df)} fake headlines from {filename}")
            except Exception as e:
                print(f"   Error loading {filename}: {e}")
    
    # Load real news headlines
    real_files = ['politifact_real.csv', 'gossipcop_real.csv']
    for filename in real_files:
        filepath = FAKENEWSNET_DIR / filename
        if filepath.exists():
            try:
                df = pd.read_csv(filepath)
                if 'title' in df.columns:
                    df = df[['title']].copy()
                    df['label'] = 1  # Real
                    df['source'] = 'fakenewsnet'
                    df = df.rename(columns={'title': 'text'})
                    df = df.dropna(subset=['text'])
                    all_data.append(df)
                    print(f"   Loaded {len(df)} real headlines from {filename}")
            except Exception as e:
                print(f"   Error loading {filename}: {e}")
    
    if not all_data:
        print("   No FakeNewsNet data loaded")
        return pd.DataFrame()
    
    result = pd.concat(all_data, ignore_index=True)
    print(f"   Total FakeNewsNet samples: {len(result)}")
    print(f"   Label distribution: Fake={len(result[result['label']==0])}, Real={len(result[result['label']==1])}")
    
    return result


def load_isot_dataset():
    """
    Load ISOT Fake News dataset (full articles).
    
    Contains ~22K news articles from Reuters (real) and various fake news sites.
    """
    print("\n📂 Loading ISOT dataset...")
    
    isot_file = ISOT_DIR / "news_articles.csv"
    
    if not isot_file.exists():
        print("   ISOT dataset not found")
        return pd.DataFrame()
    
    try:
        df = pd.read_csv(isot_file)
        print(f"   Loaded {len(df)} articles")
        
        # Drop rows with missing labels
        df = df.dropna(subset=['label'])
        
        # Standardize labels - they are 'Real' or 'Fake' strings
        df['label'] = df['label'].apply(lambda x: 1 if str(x).lower() == 'real' else 0)
        
        result = pd.DataFrame({
            'text': df['text'],
            'label': df['label'],
            'source': 'isot'
        })
        
        result = result.dropna(subset=['text'])
        result = result[result['text'].str.strip() != '']
        
        print(f"   Total ISOT samples: {len(result)}")
        print(f"   Label distribution: Fake={len(result[result['label']==0])}, Real={len(result[result['label']==1])}")
        
        return result
        
    except Exception as e:
        print(f"   Error loading ISOT: {e}")
        import traceback
        traceback.print_exc()
        return pd.DataFrame()


def load_welfake_dataset():
    """
    Load WELFake dataset (72K full articles).
    
    Merged from 4 datasets: Kaggle, McIntire, Reuters, BuzzFeed Political.
    Columns: Serial Number, Title, Text, Label (0=Fake, 1=Real)
    """
    print("\n📂 Loading WELFake dataset...")
    
    welfake_file = DATA_DIR / "welfake" / "WELFake_Dataset.csv"
    
    if not welfake_file.exists():
        print("   WELFake dataset not found")
        return pd.DataFrame()
    
    try:
        # Load dataset
        df = pd.read_csv(welfake_file)
        print(f"   Loaded {len(df)} samples")
        
        # Check columns
        # Expected: Unnamed: 0, title, text, label
        # Map them standard names
        
        col_map = {}
        if 'text' in df.columns:
            col_map['text'] = 'text'
        elif 'Text' in df.columns:
            col_map['Text'] = 'text'
            
        if 'label' in df.columns:
            col_map['label'] = 'label'
        elif 'Label' in df.columns:
            col_map['Label'] = 'label'
            
        if 'title' in df.columns:
            col_map['title'] = 'title'
        elif 'Title' in df.columns:
            col_map['Title'] = 'title'
            
        df = df.rename(columns=col_map)
        
        # Combine title and text
        if 'title' in df.columns and 'text' in df.columns:
            df['text'] = df['title'].fillna('') + ' ' + df['text'].fillna('')
        elif 'title' in df.columns and 'text' not in df.columns:
            df['text'] = df['title']
            
        # Select required columns
        df = df[['text', 'label']]
        df['source'] = 'welfake'
        
        # Drop missing
        df = df.dropna(subset=['text', 'label'])
        df = df[df['text'].str.strip() != '']
        
        # Ensure label is int
        df['label'] = df['label'].astype(int)
        
        print(f"   Total WELFake samples: {len(df)}")
        print(f"   Label distribution: Fake={len(df[df['label']==0])}, Real={len(df[df['label']==1])}")
        
        return df
        
    except Exception as e:
        print(f"   Error loading WELFake: {e}")
        return pd.DataFrame()


def load_custom_datasets():
    """
    Load any custom CSV datasets from data/custom/ directory.
    
    This allows easy extension by simply dropping new CSV files.
    Expected columns: 'text' (or similar) and 'label' (0/1 or Fake/Real)
    """
    custom_dir = DATA_DIR / "custom"
    
    print("\n📂 Loading custom datasets...")
    
    if not custom_dir.exists():
        custom_dir.mkdir(parents=True, exist_ok=True)
        print(f"   Created custom directory: {custom_dir}")
        print("   Drop new CSV files here to include them in training!")
        return pd.DataFrame()
        
    csv_files = list(custom_dir.glob("*.csv"))
    if not csv_files:
        print("   No custom CSV files found in data/custom/")
        return pd.DataFrame()
        
    all_data = []
    
    for filepath in csv_files:
        try:
            print(f"   Reading {filepath.name}...")
            df = pd.read_csv(filepath)
            
            # Map columns
            text_col = None
            label_col = None
            
            for col in ['text', 'content', 'article', 'body', 'Text', 'title', 'Title']:
                if col in df.columns:
                    text_col = col
                    break
            
            for col in ['label', 'Label', 'class', 'target', 'fake', 'type']:
                if col in df.columns:
                    label_col = col
                    break
            
            if text_col and label_col:
                df = df[[text_col, label_col]].copy()
                df.columns = ['text', 'label']
                df['source'] = f"custom_{filepath.stem}"
                
                # Standardize labels
                # If string 'fake'/'real', convert to 0/1
                if df['label'].dtype == object:
                     df['label'] = df['label'].apply(
                         lambda x: 1 if str(x).lower() in ['real', 'true', '1'] else 0
                     )
                else:
                    df['label'] = df['label'].astype(int)
                
                df = df.dropna()
                all_data.append(df)
                print(f"     Loaded {len(df)} samples")
            else:
                print(f"     ❌ Skipped (missing columns): {df.columns.tolist()}")
                
        except Exception as e:
            print(f"     ❌ Error reading {filepath.name}: {e}")
            
    if not all_data:
        return pd.DataFrame()
        
    result = pd.concat(all_data, ignore_index=True)
    print(f"   Total Custom samples: {len(result)}")
    return result


def load_existing_dataset():
    """Load the existing training dataset."""
    print("\n📂 Loading existing dataset...")
    
    existing_file = DATA_DIR / "final_dataset.csv"
    if not existing_file.exists():
        # Try to find any CSV file
        csv_files = list(DATA_DIR.glob("*.csv"))
        if csv_files:
            existing_file = csv_files[0]
        else:
            print("   No existing dataset found")
            return pd.DataFrame()
    
    df = pd.read_csv(existing_file)
    print(f"   Loaded {len(df)} samples from {existing_file.name}")
    
    # Standardize columns
    text_col = None
    label_col = None
    
    for col in ['text', 'content', 'article', 'body', 'Text']:
        if col in df.columns:
            text_col = col
            break
    
    for col in ['label', 'Label', 'class', 'target', 'fake']:
        if col in df.columns:
            label_col = col
            break
    
    if text_col is None or label_col is None:
        print(f"   ❌ Could not find required columns: {df.columns.tolist()}")
        return pd.DataFrame()
    
    result = pd.DataFrame({
        'text': df[text_col],
        'label': df[label_col],
        'source': 'original'
    })
    
    print(f"   Label distribution: Fake={len(result[result['label']==0])}, Real={len(result[result['label']==1])}")
    
    return result


def load_user_feedback():
    """Load user corrections from feedback file."""
    print("\n📂 Loading user feedback...")
    
    if not FEEDBACK_FILE.exists():
        print("   No feedback file found")
        return pd.DataFrame()
    
    corrections = []
    
    with open(FEEDBACK_FILE, 'r', encoding='utf-8') as f:
        for line in f:
            if line.strip():
                entry = json.loads(line)
                if entry.get('is_correction') and entry.get('corrected_label'):
                    corrections.append({
                        'text': entry['text'],
                        'label': 1 if entry['corrected_label'] == 'REAL' else 0,
                        'source': 'user_feedback'
                    })
    
    if not corrections:
        print("   No corrections found in feedback")
        return pd.DataFrame()
    
    result = pd.DataFrame(corrections)
    print(f"   Loaded {len(result)} user corrections")
    
    return result


def merge_datasets(liar_df, existing_df, feedback_df):
    """Merge all datasets into one."""
    print("\n🔀 Merging datasets...")
    
    dfs = [df for df in [liar_df, existing_df, feedback_df] if not df.empty]
    
    if not dfs:
        print("❌ No data to merge!")
        return pd.DataFrame()
    
    merged = pd.concat(dfs, ignore_index=True)
    
    # Remove duplicates based on text (keep first occurrence)
    original_count = len(merged)
    merged = merged.drop_duplicates(subset=['text'], keep='first')
    print(f"   Removed {original_count - len(merged)} duplicates")
    
    # Clean text
    merged = merged.dropna(subset=['text'])
    merged = merged[merged['text'].str.strip() != '']
    
    print(f"\n📊 Final merged dataset:")
    print(f"   Total samples: {len(merged)}")
    print(f"   Fake samples: {len(merged[merged['label']==0])}")
    print(f"   Real samples: {len(merged[merged['label']==1])}")
    print(f"\n   By source:")
    print(merged['source'].value_counts().to_string())
    
    return merged


def main():
    """Main merge pipeline."""
    print("=" * 60)
    print("🔀 DATASET MERGER - Combining Training Data")
    print("=" * 60)
    
    # Load all datasets
    liar_df = load_liar_dataset()
    fakenewsnet_df = load_fakenewsnet_dataset()
    isot_df = load_isot_dataset()
    welfake_df = load_welfake_dataset()
    custom_df = load_custom_datasets()
    existing_df = load_existing_dataset()
    feedback_df = load_user_feedback()
    
    # Merge all datasets
    print("\n🔀 Merging datasets...")
    
    dfs = [df for df in [liar_df, fakenewsnet_df, isot_df, welfake_df, custom_df, existing_df, feedback_df] if not df.empty]
    
    if not dfs:
        print("❌ No data to merge!")
        return
    
    merged_df = pd.concat(dfs, ignore_index=True)
    
    # Remove duplicates based on text (keep first occurrence)
    original_count = len(merged_df)
    merged_df = merged_df.drop_duplicates(subset=['text'], keep='first')
    print(f"   Removed {original_count - len(merged_df)} duplicates")
    
    # Clean text
    merged_df = merged_df.dropna(subset=['text'])
    merged_df = merged_df[merged_df['text'].str.strip() != '']
    
    print(f"\n📊 Final merged dataset:")
    print(f"   Total samples: {len(merged_df)}")
    print(f"   Fake samples: {len(merged_df[merged_df['label']==0])}")
    print(f"   Real samples: {len(merged_df[merged_df['label']==1])}")
    print(f"\n   By source:")
    print(merged_df['source'].value_counts().to_string())
    
    # Save merged dataset
    print(f"\n💾 Saving to {OUTPUT_FILE}...")
    merged_df.to_csv(OUTPUT_FILE, index=False)
    print(f"   ✅ Saved {len(merged_df)} samples")
    
    print("\n" + "=" * 60)
    print("✅ MERGE COMPLETE!")
    print("=" * 60)
    print(f"\nTo retrain the model with merged data, run:")
    print(f"   python ml/trainer.py")
    print("\nThe trainer will automatically use 'merged_dataset.csv' if present.")


if __name__ == "__main__":
    main()
