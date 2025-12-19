"""
Dataset Download Script for Fake News Detection.

This script downloads a fake news dataset from a public source.
Alternative to manual Kaggle download.

Dataset: Combined Fake/Real news dataset
Source: Public GitHub mirrors of ISOT/Kaggle datasets
"""

import os
import pandas as pd
import requests
from pathlib import Path
import zipfile
import io

# URLs for publicly available fake news datasets
# Using publicly available mirrors
DATASET_URLS = {
    "fake": "https://raw.githubusercontent.com/KaiDMML/FakeNewsNet/old-version/Data/BuzzFeed/FakeNewsContent/BuzzFeed_fake_content_cleaned.csv",
    "real": "https://raw.githubusercontent.com/KaiDMML/FakeNewsNet/old-version/Data/BuzzFeed/RealNewsContent/BuzzFeed_real_content_cleaned.csv",
}

# Alternative: Use a combined dataset from a public source
COMBINED_URL = "https://raw.githubusercontent.com/lutzhamel/fake-news/master/data/fake_or_real_news.csv"


def download_combined_dataset():
    """Download a combined fake/real news dataset."""
    print("📥 Downloading fake news dataset...")
    print(f"   Source: {COMBINED_URL}")
    
    try:
        response = requests.get(COMBINED_URL, timeout=60)
        response.raise_for_status()
        
        # Save to file
        data_dir = Path(__file__).parent
        output_path = data_dir / "news.csv"
        
        # Load and verify
        df = pd.read_csv(io.StringIO(response.text))
        print(f"   Downloaded {len(df)} samples")
        print(f"   Columns: {df.columns.tolist()}")
        
        # Standardize column names
        if 'label' not in df.columns:
            # This dataset uses 'REAL'/'FAKE' labels
            if 'Unnamed: 0' in df.columns:
                df = df.drop('Unnamed: 0', axis=1)
            
            # Convert label to 0/1
            if 'label' in df.columns:
                df['label'] = df['label'].apply(lambda x: 1 if x == 'REAL' else 0)
        
        # Ensure we have 'text' column
        if 'text' not in df.columns and 'title' in df.columns:
            df['text'] = df['title']
        
        # Save
        df.to_csv(output_path, index=False)
        print(f"✅ Dataset saved to: {output_path}")
        print(f"   Total samples: {len(df)}")
        
        if 'label' in df.columns:
            print(f"   Label distribution:")
            print(df['label'].value_counts())
        
        return True
        
    except Exception as e:
        print(f"❌ Download failed: {str(e)}")
        return False


def create_sample_dataset():
    """Create a sample dataset for testing if download fails."""
    print("📝 Creating sample dataset for testing...")
    
    # Sample fake news patterns
    fake_samples = [
        "BREAKING: Scientists discover that the earth is actually flat, government coverup exposed!",
        "SHOCKING: Celebrity secretly died and was replaced by clone, insider reveals truth!",
        "You won't believe what this doctor discovered about miracle weight loss!",
        "Government admits to hiding aliens, mainstream media silent on bombshell!",
        "This one weird trick will make you rich overnight, banks hate it!",
    ] * 100  # Repeat for more samples
    
    # Sample real news patterns
    real_samples = [
        "The Federal Reserve announced a quarter-point interest rate increase on Wednesday.",
        "Scientists published new research findings on climate patterns in Nature journal.",
        "The stock market closed higher today following positive employment data.",
        "Local city council approved the new infrastructure development plan.",
        "International leaders met to discuss trade agreements at the summit.",
    ] * 100  # Repeat for more samples
    
    # Create DataFrame
    df = pd.DataFrame({
        'text': fake_samples + real_samples,
        'label': [0] * len(fake_samples) + [1] * len(real_samples)
    })
    
    # Shuffle
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)
    
    # Save
    data_dir = Path(__file__).parent
    output_path = data_dir / "news.csv"
    df.to_csv(output_path, index=False)
    
    print(f"✅ Sample dataset created: {output_path}")
    print(f"   Total samples: {len(df)}")
    print(f"   Label distribution:")
    print(df['label'].value_counts())
    
    return True


def main():
    print("=" * 50)
    print("🔍 FAKE NEWS DATASET DOWNLOADER")
    print("=" * 50)
    
    # Try to download real dataset first
    success = download_combined_dataset()
    
    if not success:
        print("\n⚠️  Real dataset download failed.")
        print("   Creating sample dataset for testing...\n")
        create_sample_dataset()
    
    print("\n" + "=" * 50)
    print("✅ Dataset ready! You can now train the model:")
    print("   python -m ml.trainer")
    print("=" * 50)


if __name__ == "__main__":
    main()
