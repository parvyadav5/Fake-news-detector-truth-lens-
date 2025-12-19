"""
Text Preprocessing Module using spaCy.
Applies consistent preprocessing for training and inference.
"""

import re
import spacy
from typing import List, Optional

# Load spaCy model (will be loaded once at module import)
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    print("=" * 50)
    print("⚠️  spaCy model not found!")
    print("Run: python -m spacy download en_core_web_sm")
    print("=" * 50)
    nlp = None


class TextPreprocessor:
    """
    Text preprocessing pipeline for fake news detection.
    
    Applies:
    - Lowercasing
    - Punctuation removal
    - Digit removal
    - Stopword removal
    - Lemmatization
    """
    
    def __init__(self):
        """Initialize the preprocessor with spaCy model."""
        if nlp is None:
            raise RuntimeError(
                "spaCy model not loaded. Run: python -m spacy download en_core_web_sm"
            )
        self.nlp = nlp
        
        # Increase max length for long articles
        self.nlp.max_length = 2000000
    
    def preprocess(self, text: str) -> str:
        """
        Apply full preprocessing pipeline to text.
        
        Args:
            text: Raw input text
            
        Returns:
            Preprocessed text string
        """
        if not text or not isinstance(text, str):
            return ""
        
        # Step 1: Lowercase
        text = text.lower()
        
        # Step 2: Remove URLs
        text = re.sub(r'http\S+|www\.\S+', '', text)
        
        # Step 3: Remove email addresses
        text = re.sub(r'\S+@\S+', '', text)
        
        # Step 4: Remove digits
        text = re.sub(r'\d+', '', text)
        
        # Step 5: Remove extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        
        # Step 6: Apply spaCy pipeline (tokenize, lemmatize, remove stopwords)
        doc = self.nlp(text)
        
        tokens = []
        for token in doc:
            # Skip stopwords
            if token.is_stop:
                continue
            # Skip punctuation
            if token.is_punct:
                continue
            # Skip whitespace
            if token.is_space:
                continue
            # Skip very short tokens
            if len(token.text) < 2:
                continue
            
            # Use lemma (base form)
            lemma = token.lemma_.strip()
            if lemma:
                tokens.append(lemma)
        
        return " ".join(tokens)
    
    def clean_text_regex(self, text: str) -> str:
        """Apply regex cleaning only."""
        if not text or not isinstance(text, str):
            return ""
        text = text.lower()
        text = re.sub(r'http\S+|www\.\S+', '', text)
        text = re.sub(r'\S+@\S+', '', text)
        text = re.sub(r'\d+', '', text)
        text = re.sub(r'\s+', ' ', text).strip()
        return text

    def preprocess_batch(self, texts: List[str], batch_size: int = 100) -> List[str]:
        """
        Preprocess a batch of texts efficiently using parallel processing.
        
        Args:
            texts: List of raw text strings
            batch_size: Number of texts to process at once
            
        Returns:
            List of preprocessed text strings
        """
        print(f"  Preparing {len(texts)} texts for parallel processing...")
        
        # Step 1: Fast Regex Cleaning (Main Thread)
        cleaned_texts = [self.clean_text_regex(t) for t in texts]
        
        # Step 2: Parallel SpaCy Processing
        # n_process=-1 uses all available cores
        preprocessed = []
        
        # Use nlp.pipe for efficiency
        # disable=["parser", "ner"] speeds up processing if you only need lemmas
        # But we check .pos_ or .is_stop which requires tagger?
        # We assume full pipeline for safety, or disable parser/ner if not needed.
        # We use token.lemma_, proper lemmatization needs tagger.
        # NER and Parser are not strictly needed for lemma?
        # Actually parser is not needed. NER is not needed. Tagger IS needed for lemma.
        
        total = len(texts)
        processed_count = 0
        
        for doc in self.nlp.pipe(cleaned_texts, batch_size=batch_size, n_process=-1, disable=["parser", "ner"]):
            tokens = []
            for token in doc:
                if token.is_stop or token.is_punct or token.is_space or len(token.text) < 2:
                    continue
                lemma = token.lemma_.strip()
                if lemma:
                    tokens.append(lemma)
            
            preprocessed.append(" ".join(tokens))
            
            processed_count += 1
            if processed_count % 5000 == 0:
                print(f"  Processed {processed_count}/{total} texts...")
        
        return preprocessed
    
    def extract_entities(self, text: str) -> List[dict]:
        """
        Extract named entities from text.
        Useful for web search verification.
        
        Args:
            text: Raw input text
            
        Returns:
            List of entity dictionaries with 'text', 'label', and 'description'
        """
        if not text:
            return []
        
        doc = self.nlp(text)
        
        entities = []
        seen = set()
        
        for ent in doc.ents:
            # Skip duplicates
            if ent.text.lower() in seen:
                continue
            seen.add(ent.text.lower())
            
            entities.append({
                "text": ent.text,
                "label": ent.label_,
                "description": spacy.explain(ent.label_) or ent.label_
            })
        
        return entities
    
    def extract_key_phrases(self, text: str, top_n: int = 5) -> List[str]:
        """
        Extract key noun phrases from text.
        Useful for generating search queries.
        
        Args:
            text: Raw input text
            top_n: Maximum number of phrases to return
            
        Returns:
            List of key phrases
        """
        if not text:
            return []
        
        doc = self.nlp(text)
        
        # Get noun chunks
        phrases = []
        for chunk in doc.noun_chunks:
            phrase = chunk.text.strip().lower()
            if len(phrase) > 3 and phrase not in phrases:
                phrases.append(phrase)
        
        return phrases[:top_n]


# Singleton instance for convenience
_preprocessor: Optional[TextPreprocessor] = None


def get_preprocessor() -> TextPreprocessor:
    """Get or create the singleton preprocessor instance."""
    global _preprocessor
    if _preprocessor is None:
        _preprocessor = TextPreprocessor()
    return _preprocessor


def preprocess_text(text: str) -> str:
    """Convenience function to preprocess a single text."""
    return get_preprocessor().preprocess(text)
