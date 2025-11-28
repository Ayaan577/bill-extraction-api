"""
Document Handler - Download and manage documents from URLs
"""

import os
import logging
import tempfile
import aiohttp
import asyncio
from pathlib import Path
from urllib.parse import urlparse
from typing import Tuple

logger = logging.getLogger(__name__)

class DocumentHandler:
    def __init__(self):
        """Initialize document handler"""
        self.temp_dir = tempfile.mkdtemp(prefix="bill_extraction_")
        logger.info(f"Temporary directory created: {self.temp_dir}")
    
    async def download_document(self, url: str) -> Tuple[str, str]:
        """
        Download document from URL
        
        Args:
            url: Document URL
            
        Returns:
            Tuple of (file_path, file_type)
        """
        try:
            logger.info(f"Downloading document from: {url}")
            
            # Determine file type from URL
            file_type = self._get_file_type(url)
            
            # Create temporary file path
            temp_file = os.path.join(
                self.temp_dir,
                f"document_{os.getpid()}_{id(url)}.{file_type}"
            )
            
            # Download the file
            async with aiohttp.ClientSession() as session:
                async with session.get(url, timeout=aiohttp.ClientTimeout(total=60)) as response:
                    if response.status != 200:
                        raise ValueError(f"Failed to download document: HTTP {response.status}")
                    
                    # Write to file
                    with open(temp_file, 'wb') as f:
                        while True:
                            chunk = await response.content.read(8192)
                            if not chunk:
                                break
                            f.write(chunk)
            
            logger.info(f"Document downloaded successfully: {temp_file}")
            return temp_file, file_type
            
        except Exception as e:
            logger.error(f"Error downloading document: {str(e)}")
            raise
    
    def _get_file_type(self, url: str) -> str:
        """Determine file type from URL"""
        url_lower = url.lower()
        
        # Check for explicit file extensions
        if '.pdf' in url_lower:
            return 'pdf'
        elif '.png' in url_lower:
            return 'png'
        elif '.jpg' in url_lower or '.jpeg' in url_lower:
            return 'jpg'
        
        # Default to png for Azure blob storage URLs (common in the dataset)
        return 'png'
    
    def cleanup(self, file_path: str):
        """Clean up temporary file"""
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                logger.info(f"Cleaned up file: {file_path}")
        except Exception as e:
            logger.warning(f"Failed to cleanup file {file_path}: {str(e)}")
    
    def __del__(self):
        """Cleanup temporary directory on deletion"""
        try:
            if hasattr(self, 'temp_dir') and os.path.exists(self.temp_dir):
                import shutil
                shutil.rmtree(self.temp_dir, ignore_errors=True)
                logger.info(f"Cleaned up temporary directory: {self.temp_dir}")
        except Exception as e:
            logger.warning(f"Failed to cleanup temp directory: {str(e)}")
