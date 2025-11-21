#!/usr/bin/env python3
"""
Enhanced RAG Storage Module for Apple Notes MCP Server
Provides advanced semantic search capabilities with improved chunking and filtering
"""
import logging
import os
import re
import html
from typing import List, Dict, Optional, Tuple
from datetime import datetime

try:
    import chromadb
    from chromadb.config import Settings
    from sentence_transformers import SentenceTransformer
    RAG_AVAILABLE = True
except ImportError:
    RAG_AVAILABLE = False

logger = logging.getLogger("applenotes-rag-enhanced")


class NotesRAG:
    """Enhanced RAG system for Apple Notes with semantic search capabilities."""
    
    def __init__(self, persist_directory: str = "./notes_rag_db"):
        """
        Initialize the enhanced RAG system.
        
        Args:
            persist_directory: Directory to store the ChromaDB database
        """
        if not RAG_AVAILABLE:
            raise ImportError(
                "RAG dependencies not installed. "
                "Install with: pip install chromadb sentence-transformers"
            )
        
        self.persist_directory = persist_directory
        logger.info(f"Initializing Enhanced RAG with storage at: {persist_directory}")
        
        # Initialize embedding model (lightweight and fast)
        try:
            self.model = SentenceTransformer('all-MiniLM-L6-v2')
            logger.info("Loaded embedding model: all-MiniLM-L6-v2")
        except Exception as e:
            logger.error(f"Failed to load embedding model: {e}")
            raise
        
        # Initialize ChromaDB with persistence
        try:
            self.client = chromadb.PersistentClient(
                path=persist_directory,
                settings=Settings(
                    anonymized_telemetry=False,
                    allow_reset=True
                )
            )
            
            # Get or create collection
            self.collection = self.client.get_or_create_collection(
                name="apple_notes",
                metadata={"hnsw:space": "cosine"}  # Use cosine similarity
            )
            logger.info(f"ChromaDB collection ready. Current size: {self.collection.count()}")
        except Exception as e:
            logger.error(f"Failed to initialize ChromaDB: {e}")
            raise
    
    def chunk_text_semantic(
        self, 
        text: str,
        note_title: str = "",
        chunk_size: int = 1000, 
        overlap: int = 200
    ) -> List[Dict]:
        """
        Split text into semantically meaningful chunks respecting paragraph boundaries.
        
        This enhanced chunking:
        - Respects paragraph boundaries (splits on \\n\\n)
        - Keeps semantic units together
        - Adds note title context to first chunk
        - Tracks paragraph count per chunk
        
        Args:
            text: The text to chunk
            note_title: Title of the note (added as context to first chunk)
            chunk_size: Maximum characters per chunk
            overlap: Number of characters to overlap between chunks
            
        Returns:
            List of dictionaries with 'text', 'paragraph_count', 'has_title_context'
        """
        if not text or not text.strip():
            return []
        
        # Split by paragraph boundaries
        paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]
        
        if not paragraphs:
            # Fallback to simple chunking if no paragraphs found
            return self._simple_chunk(text, chunk_size, overlap)
        
        chunks = []
        current_chunk = []
        current_size = 0
        paragraph_count = 0
        
        # Add title context to first chunk
        if note_title:
            title_context = f"Note: {note_title}\n\n"
            current_chunk.append(title_context)
            current_size = len(title_context)
        
        first_chunk = True
        
        for para in paragraphs:
            para_size = len(para)
            
            # If adding this paragraph would exceed chunk_size
            if current_size + para_size > chunk_size and current_chunk:
                # Save current chunk
                chunk_text = ''.join(current_chunk).strip()
                if chunk_text:
                    chunks.append({
                        'text': chunk_text,
                        'paragraph_count': paragraph_count,
                        'has_title_context': first_chunk and bool(note_title)
                    })
                    first_chunk = False
                
                # Start new chunk with overlap
                # Include last paragraph for context if it's small enough
                if current_chunk and len(current_chunk[-1]) < overlap:
                    current_chunk = [current_chunk[-1] + '\n\n']
                    current_size = len(current_chunk[0])
                    paragraph_count = 1
                else:
                    current_chunk = []
                    current_size = 0
                    paragraph_count = 0
            
            # Add paragraph to current chunk
            if current_chunk:
                current_chunk.append(para + '\n\n')
            else:
                current_chunk.append(para + '\n\n')
            current_size += para_size + 2  # +2 for \n\n
            paragraph_count += 1
        
        # Add final chunk if any content remains
        if current_chunk:
            chunk_text = ''.join(current_chunk).strip()
            if chunk_text:
                chunks.append({
                    'text': chunk_text,
                    'paragraph_count': paragraph_count,
                    'has_title_context': first_chunk and bool(note_title)
                })
        
        return chunks
    
    def _simple_chunk(
        self, 
        text: str, 
        chunk_size: int, 
        overlap: int
    ) -> List[Dict]:
        """
        Fallback simple chunking when no paragraphs are detected.
        
        Args:
            text: The text to chunk
            chunk_size: Maximum characters per chunk
            overlap: Number of characters to overlap between chunks
            
        Returns:
            List of chunk dictionaries
        """
        chunks = []
        start = 0
        text_length = len(text)
        
        while start < text_length:
            end = start + chunk_size
            chunk = text[start:end].strip()
            
            if chunk:
                chunks.append({
                    'text': chunk,
                    'paragraph_count': 1,
                    'has_title_context': False
                })
            
            start += chunk_size - overlap
            
            if start <= 0:
                break
        
        return chunks
    
    def chunk_text(
        self, 
        text: str, 
        chunk_size: int = 1000, 
        overlap: int = 200
    ) -> List[str]:
        """
        Legacy method for backward compatibility.
        Uses semantic chunking but returns just the text strings.
        
        Args:
            text: The text to chunk
            chunk_size: Maximum characters per chunk
            overlap: Number of characters to overlap between chunks
            
        Returns:
            List of text chunks
        """
        chunk_dicts = self.chunk_text_semantic(text, "", chunk_size, overlap)
        return [c['text'] for c in chunk_dicts]
    
    def _create_chunk_id(
        self,
        account: str,
        folder: str,
        note_name: str,
        chunk_index: int
    ) -> str:
        """
        Create a deterministic, sanitized chunk ID.
        
        Args:
            account: Account name
            folder: Folder name
            note_name: Note name
            chunk_index: Index of the chunk
            
        Returns:
            Sanitized chunk ID
        """
        # Sanitize special characters
        safe_account = account.replace(':', '_').replace('/', '_')
        safe_folder = folder.replace(':', '_').replace('/', '_') if folder else 'root'
        safe_note = note_name.replace(':', '_').replace('/', '_')
        
        return f"{safe_account}:{safe_folder}:{safe_note}:chunk_{chunk_index}"
    
    def _remove_existing_note(
        self,
        note_name: str,
        account: str,
        folder: str
    ) -> int:
        """
        Remove existing chunks for a note before re-indexing.
        Enables automatic re-indexing without manual deletion.
        
        Args:
            note_name: Name of the note
            account: Account name
            folder: Folder name
            
        Returns:
            Number of chunks removed
        """
        try:
            results = self.collection.get(
                where={
                    'note_name': note_name,
                    'account': account,
                    'folder': folder
                }
            )
            
            if results['ids']:
                self.collection.delete(ids=results['ids'])
                logger.info(f"Removed {len(results['ids'])} existing chunks for '{note_name}'")
                return len(results['ids'])
            
            return 0
        except Exception as e:
            logger.warning(f"Error removing existing note chunks: {e}")
            return 0
    
    def index_note(
        self,
        note_name: str,
        note_body: str,
        account: str = "iCloud",
        folder: str = "",
        metadata: Optional[Dict] = None
    ) -> Dict[str, any]:
        """
        Index a note into the RAG system with automatic re-indexing.
        
        Args:
            note_name: Name of the note
            note_body: Full body content of the note
            account: Apple Notes account name
            folder: Folder containing the note
            metadata: Additional metadata to store
            
        Returns:
            Dictionary with indexing results
        """
        try:
            # Remove existing chunks (automatic re-indexing)
            removed_chunks = self._remove_existing_note(note_name, account, folder)
            
            # Clean the note body (remove HTML if present)
            clean_body = self._clean_html(note_body)
            
            # Chunk the note with semantic awareness
            chunk_dicts = self.chunk_text_semantic(
                clean_body,
                note_title=note_name
            )
            
            if not chunk_dicts:
                logger.warning(f"No chunks generated for note: {note_name}")
                return {
                    'success': False,
                    'error': 'Note content is empty or could not be chunked',
                    'chunks_indexed': 0,
                    'chunks_replaced': removed_chunks
                }
            
            # Extract just the text for embedding
            chunks = [c['text'] for c in chunk_dicts]
            
            # Generate embeddings with batching
            embeddings = self.model.encode(
                chunks, 
                show_progress_bar=False,
                batch_size=32
            ).tolist()
            
            # Prepare metadata for each chunk
            base_metadata = {
                'note_name': note_name,
                'account': account,
                'folder': folder,
                'indexed_at': datetime.now().isoformat(),
                **(metadata or {})
            }
            
            # Create unique IDs and metadata for each chunk
            chunk_ids = [
                self._create_chunk_id(account, folder, note_name, i) 
                for i in range(len(chunks))
            ]
            chunk_metadatas = [
                {
                    **base_metadata, 
                    'chunk_index': i, 
                    'total_chunks': len(chunks),
                    'paragraph_count': chunk_dicts[i]['paragraph_count'],
                    'has_title_context': chunk_dicts[i]['has_title_context']
                }
                for i in range(len(chunks))
            ]
            
            # Add to collection
            self.collection.add(
                embeddings=embeddings,
                documents=chunks,
                ids=chunk_ids,
                metadatas=chunk_metadatas
            )
            
            logger.info(f"Indexed note '{note_name}' with {len(chunks)} chunks (replaced {removed_chunks})")
            
            return {
                'success': True,
                'note_name': note_name,
                'chunks_indexed': len(chunks),
                'chunks_replaced': removed_chunks,
                'collection_size': self.collection.count()
            }
            
        except Exception as e:
            logger.error(f"Error indexing note '{note_name}': {e}")
            return {
                'success': False,
                'error': str(e),
                'chunks_indexed': 0
            }
    
    def search(
        self,
        query: str,
        n_results: int = 5,
        account_filter: Optional[str] = None,
        folder_filter: Optional[str] = None,
        min_relevance: float = 0.0
    ) -> List[Dict]:
        """
        Search for relevant note chunks using semantic similarity with relevance filtering.
        
        Args:
            query: The search query
            n_results: Maximum number of results to return
            account_filter: Optional account name to filter results
            folder_filter: Optional folder name to filter results
            min_relevance: Minimum relevance score (0.0-1.0) to include in results
            
        Returns:
            List of search results with content and metadata
        """
        try:
            # Generate query embedding
            query_embedding = self.model.encode([query], show_progress_bar=False).tolist()
            
            # Build where filter
            where_filter = {}
            if account_filter:
                where_filter['account'] = account_filter
            if folder_filter:
                where_filter['folder'] = folder_filter
            
            # Retrieve more results if filtering by relevance
            retrieve_count = n_results * 2 if min_relevance > 0 else n_results
            
            # Search
            results = self.collection.query(
                query_embeddings=query_embedding,
                n_results=retrieve_count,
                where=where_filter if where_filter else None
            )
            
            # Format results
            formatted_results = []
            if results['documents'] and results['documents'][0]:
                for i, (doc, metadata, distance) in enumerate(zip(
                    results['documents'][0],
                    results['metadatas'][0],
                    results['distances'][0]
                )):
                    relevance_score = 1 - distance  # Convert distance to similarity
                    
                    # Apply relevance filter
                    if relevance_score < min_relevance:
                        continue
                    
                    formatted_results.append({
                        'rank': len(formatted_results) + 1,
                        'note_name': metadata.get('note_name', 'Unknown'),
                        'account': metadata.get('account', 'Unknown'),
                        'folder': metadata.get('folder', ''),
                        'content': doc,
                        'relevance_score': round(relevance_score, 4),
                        'chunk_index': metadata.get('chunk_index', 0),
                        'total_chunks': metadata.get('total_chunks', 1),
                        'paragraph_count': metadata.get('paragraph_count', 1)
                    })
                    
                    # Stop if we have enough results
                    if len(formatted_results) >= n_results:
                        break
            
            logger.info(f"Search for '{query}' returned {len(formatted_results)} results (min_relevance: {min_relevance})")
            return formatted_results
            
        except Exception as e:
            logger.error(f"Error searching: {e}")
            return []
    
    def get_note_context(
        self,
        note_name: str,
        account: str = "iCloud",
        folder: str = ""
    ) -> Optional[str]:
        """
        Get the full context of a note by retrieving all its chunks and combining them.
        
        This is useful when you've found a relevant note via search and want to
        read its complete content.
        
        Args:
            note_name: Name of the note
            account: Account name
            folder: Folder name
            
        Returns:
            Full note text or None if not found
        """
        try:
            # Get all chunks for this note
            results = self.collection.get(
                where={
                    'note_name': note_name,
                    'account': account,
                    'folder': folder
                }
            )
            
            if not results['ids']:
                logger.warning(f"No chunks found for note: {note_name}")
                return None
            
            # Sort by chunk index to maintain order
            chunks_with_index = list(zip(
                results['documents'],
                results['metadatas']
            ))
            chunks_with_index.sort(key=lambda x: x[1].get('chunk_index', 0))
            
            # Combine chunks, removing title context from first chunk if present
            full_text = []
            for i, (doc, metadata) in enumerate(chunks_with_index):
                # Remove title context from first chunk if present
                if i == 0 and metadata.get('has_title_context'):
                    # Remove "Note: {title}\n\n" prefix
                    lines = doc.split('\n', 2)
                    if len(lines) > 2 and lines[0].startswith('Note: '):
                        doc = lines[2]
                
                full_text.append(doc)
            
            combined_text = '\n\n'.join(full_text).strip()
            logger.info(f"Retrieved full context for '{note_name}' ({len(combined_text)} chars)")
            
            return combined_text
            
        except Exception as e:
            logger.error(f"Error getting note context for '{note_name}': {e}")
            return None
    
    def delete_note(
        self,
        note_name: str,
        account: str = "iCloud",
        folder: str = ""
    ) -> Dict[str, any]:
        """
        Remove all chunks of a note from the index.
        
        Args:
            note_name: Name of the note to remove
            account: Account name
            folder: Folder name
            
        Returns:
            Dictionary with deletion results
        """
        try:
            chunks_deleted = self._remove_existing_note(note_name, account, folder)
            
            if chunks_deleted == 0:
                return {
                    'success': True,
                    'chunks_deleted': 0,
                    'message': 'Note not found in index'
                }
            
            return {
                'success': True,
                'chunks_deleted': chunks_deleted,
                'collection_size': self.collection.count()
            }
            
        except Exception as e:
            logger.error(f"Error deleting note '{note_name}': {e}")
            return {
                'success': False,
                'error': str(e),
                'chunks_deleted': 0
            }
    
    def get_stats(self) -> Dict[str, any]:
        """
        Get enhanced statistics about the RAG index.
        
        Returns:
            Dictionary with detailed index statistics
        """
        try:
            total_chunks = self.collection.count()
            
            if total_chunks == 0:
                return {
                    'total_chunks': 0,
                    'unique_notes': 0,
                    'accounts': [],
                    'folders': [],
                    'avg_chunks_per_note': 0,
                    'collection_name': self.collection.name,
                    'storage_path': self.persist_directory
                }
            
            # Get all metadata
            all_metadata = self.collection.get(limit=total_chunks)
            
            unique_notes = set()
            accounts = set()
            folders = set()
            
            if all_metadata['metadatas']:
                for metadata in all_metadata['metadatas']:
                    account = metadata.get('account', '')
                    folder = metadata.get('folder', '')
                    note_name = metadata.get('note_name', '')
                    
                    note_key = (account, folder, note_name)
                    unique_notes.add(note_key)
                    
                    if account:
                        accounts.add(account)
                    if folder:
                        folders.add(folder)
            
            avg_chunks = total_chunks / len(unique_notes) if unique_notes else 0
            
            return {
                'total_chunks': total_chunks,
                'unique_notes': len(unique_notes),
                'accounts': sorted(list(accounts)),
                'folders': sorted(list(folders)),
                'avg_chunks_per_note': round(avg_chunks, 2),
                'collection_name': self.collection.name,
                'storage_path': self.persist_directory
            }
            
        except Exception as e:
            logger.error(f"Error getting stats: {e}")
            return {
                'error': str(e)
            }
    
    def reindex_all(self) -> Dict[str, any]:
        """
        Clear the entire index. Use with caution!
        
        Returns:
            Dictionary with reset results
        """
        try:
            # Delete the collection
            self.client.delete_collection(name="apple_notes")
            
            # Recreate it
            self.collection = self.client.get_or_create_collection(
                name="apple_notes",
                metadata={"hnsw:space": "cosine"}
            )
            
            logger.info("RAG index cleared and recreated")
            
            return {
                'success': True,
                'message': 'Index cleared successfully'
            }
            
        except Exception as e:
            logger.error(f"Error clearing index: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    @staticmethod
    def _clean_html(html_content: str) -> str:
        """
        Enhanced HTML cleaning that preserves document structure.
        
        Improvements over basic cleaning:
        - Removes <style> and <script> tags entirely
        - Converts block elements to newlines
        - Converts headers to markdown-style
        - Preserves paragraph breaks
        - Better whitespace normalization
        
        Args:
            html_content: HTML content from Apple Notes
            
        Returns:
            Plain text content with preserved structure
        """
        if not html_content:
            return ""
        
        text = html_content
        
        # Remove style and script tags with their content
        text = re.sub(r'<style[^>]*>.*?</style>', '', text, flags=re.DOTALL | re.IGNORECASE)
        text = re.sub(r'<script[^>]*>.*?</script>', '', text, flags=re.DOTALL | re.IGNORECASE)
        
        # Convert headers to markdown-style
        for i in range(1, 7):
            text = re.sub(
                rf'<h{i}[^>]*>(.*?)</h{i}>',
                lambda m: '\n\n' + '#' * i + ' ' + m.group(1) + '\n\n',
                text,
                flags=re.DOTALL | re.IGNORECASE
            )
        
        # Convert block elements to paragraph breaks
        block_elements = ['div', 'p', 'br', 'li', 'tr']
        for elem in block_elements:
            text = re.sub(rf'<{elem}[^>]*>', '\n', text, flags=re.IGNORECASE)
            text = re.sub(rf'</{elem}>', '\n', text, flags=re.IGNORECASE)
        
        # Remove all remaining HTML tags
        text = re.sub(r'<[^>]+>', '', text)
        
        # Decode HTML entities
        text = html.unescape(text)
        
        # Normalize whitespace while preserving paragraph breaks
        # Replace multiple spaces with single space
        text = re.sub(r'[ \t]+', ' ', text)
        
        # Normalize newlines - preserve double newlines (paragraph breaks)
        text = re.sub(r'\n[ \t]*\n[ \t]*\n+', '\n\n', text)
        text = re.sub(r'\n[ \t]+', '\n', text)
        
        # Clean up leading/trailing whitespace
        text = text.strip()
        
        return text


def check_rag_availability() -> Tuple[bool, str]:
    """
    Check if RAG dependencies are available.
    
    Returns:
        Tuple of (is_available, message)
    """
    if not RAG_AVAILABLE:
        return False, "RAG dependencies not installed. Install with: pip install chromadb sentence-transformers"
    
    try:
        # Try to initialize to check for any issues
        test_rag = NotesRAG(persist_directory="./test_rag_check")
        stats = test_rag.get_stats()
        return True, f"RAG system available. Current index: {stats.get('total_chunks', 0)} chunks"
    except Exception as e:
        return False, f"RAG system initialization failed: {str(e)}"
