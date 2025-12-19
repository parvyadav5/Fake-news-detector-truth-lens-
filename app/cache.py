"""
Caching Module for Fake News Detection.
FileSystem-based caching for analysis results.
"""

import hashlib
import json
import os
from pathlib import Path
from typing import Any, Optional
from datetime import datetime, timedelta

from config.settings import FlaskConfig


class FileSystemCache:
    """
    File-based cache for analysis results.
    
    Features:
    - Persistent across restarts
    - Configurable TTL
    - Hash-based keys
    """
    
    def __init__(self, cache_dir: str = None, ttl_seconds: int = None):
        """
        Initialize the cache.
        
        Args:
            cache_dir: Directory for cache files
            ttl_seconds: Time-to-live in seconds
        """
        self.cache_dir = Path(cache_dir or FlaskConfig.CACHE_DIR)
        self.ttl = ttl_seconds or FlaskConfig.CACHE_DEFAULT_TIMEOUT
        
        # Create cache directory
        self.cache_dir.mkdir(parents=True, exist_ok=True)
    
    def _hash_key(self, text: str) -> str:
        """Generate hash key for text."""
        return hashlib.sha256(text.encode()).hexdigest()[:32]
    
    def _get_cache_path(self, key: str) -> Path:
        """Get file path for cache key."""
        return self.cache_dir / f"{key}.json"
    
    def get(self, text: str) -> Optional[dict]:
        """
        Get cached result for text.
        
        Args:
            text: Original text input
            
        Returns:
            Cached result or None if not found/expired
        """
        key = self._hash_key(text)
        cache_path = self._get_cache_path(key)
        
        if not cache_path.exists():
            return None
        
        try:
            with open(cache_path, 'r') as f:
                cached = json.load(f)
            
            # Check expiration
            cached_time = datetime.fromisoformat(cached.get("_cached_at", ""))
            if datetime.now() - cached_time > timedelta(seconds=self.ttl):
                # Expired - delete
                cache_path.unlink()
                return None
            
            # Remove metadata before returning
            result = {k: v for k, v in cached.items() if not k.startswith("_")}
            return result
            
        except (json.JSONDecodeError, ValueError, OSError):
            return None
    
    def set(self, text: str, result: dict) -> bool:
        """
        Cache result for text.
        
        Args:
            text: Original text input
            result: Analysis result to cache
            
        Returns:
            True if cached successfully
        """
        key = self._hash_key(text)
        cache_path = self._get_cache_path(key)
        
        try:
            # Add metadata
            cached = result.copy()
            cached["_cached_at"] = datetime.now().isoformat()
            cached["_text_hash"] = key
            
            with open(cache_path, 'w') as f:
                json.dump(cached, f)
            
            return True
            
        except (OSError, TypeError):
            return False
    
    def delete(self, text: str) -> bool:
        """Delete cached result."""
        key = self._hash_key(text)
        cache_path = self._get_cache_path(key)
        
        if cache_path.exists():
            cache_path.unlink()
            return True
        return False
    
    def clear(self) -> int:
        """
        Clear all cached results.
        
        Returns:
            Number of entries deleted
        """
        count = 0
        for cache_file in self.cache_dir.glob("*.json"):
            cache_file.unlink()
            count += 1
        return count
    
    def cleanup_expired(self) -> int:
        """
        Remove expired entries.
        
        Returns:
            Number of entries removed
        """
        count = 0
        for cache_file in self.cache_dir.glob("*.json"):
            try:
                with open(cache_file, 'r') as f:
                    cached = json.load(f)
                
                cached_time = datetime.fromisoformat(cached.get("_cached_at", ""))
                if datetime.now() - cached_time > timedelta(seconds=self.ttl):
                    cache_file.unlink()
                    count += 1
            except:
                # Remove invalid cache files
                cache_file.unlink()
                count += 1
        
        return count
    
    def stats(self) -> dict:
        """Get cache statistics."""
        cache_files = list(self.cache_dir.glob("*.json"))
        total_size = sum(f.stat().st_size for f in cache_files)
        
        return {
            "entries": len(cache_files),
            "size_bytes": total_size,
            "size_mb": round(total_size / (1024 * 1024), 2),
            "cache_dir": str(self.cache_dir),
            "ttl_seconds": self.ttl
        }


# Singleton instance
_cache: Optional[FileSystemCache] = None


def get_cache() -> FileSystemCache:
    """Get or create cache instance."""
    global _cache
    if _cache is None:
        _cache = FileSystemCache()
    return _cache
