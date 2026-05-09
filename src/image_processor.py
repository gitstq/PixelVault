"""
PixelVault - Image processing utilities
Zero external dependencies - pure Python standard library
"""

import struct
import zlib
import hashlib
from typing import Optional, Tuple, List


class ImageProcessor:
    """Lightweight image processor for metadata extraction and thumbnail generation."""

    SUPPORTED_FORMATS = {'.png', '.jpg', '.jpeg', '.gif', '.bmp', '.webp', '.tiff', '.tif', '.ico', '.svg'}

    @staticmethod
    def get_format(file_path: str) -> Optional[str]:
        """Detect image format from file extension."""
        import os
        ext = os.path.splitext(file_path)[1].lower()
        if ext in {'.jpg', '.jpeg'}:
            return 'JPEG'
        elif ext == '.png':
            return 'PNG'
        elif ext == '.gif':
            return 'GIF'
        elif ext == '.bmp':
            return 'BMP'
        elif ext == '.webp':
            return 'WebP'
        elif ext in {'.tiff', '.tif'}:
            return 'TIFF'
        elif ext == '.ico':
            return 'ICO'
        elif ext == '.svg':
            return 'SVG'
        return None

    @staticmethod
    def get_jpeg_dimensions(data: bytes) -> Optional[Tuple[int, int]]:
        """Extract dimensions from JPEG file data."""
        i = 2
        while i < len(data):
            if data[i] != 0xFF:
                return None
            marker = data[i + 1]
            if marker in (0xC0, 0xC1, 0xC2):
                height = struct.unpack('>H', data[i + 5:i + 7])[0]
                width = struct.unpack('>H', data[i + 7:i + 9])[0]
                return width, height
            elif marker == 0xD8 or marker == 0xD9:
                i += 2
            elif marker == 0x00:
                i += 1
            else:
                length = struct.unpack('>H', data[i + 2:i + 4])[0]
                i += 2 + length
        return None

    @staticmethod
    def get_png_dimensions(data: bytes) -> Optional[Tuple[int, int]]:
        """Extract dimensions from PNG file data."""
        if data[:8] != b'\x89PNG\r\n\x1a\n':
            return None
        width = struct.unpack('>I', data[16:20])[0]
        height = struct.unpack('>I', data[20:24])[0]
        return width, height

    @staticmethod
    def get_gif_dimensions(data: bytes) -> Optional[Tuple[int, int]]:
        """Extract dimensions from GIF file data."""
        if data[:6] not in (b'GIF87a', b'GIF89a'):
            return None
        width = struct.unpack('<H', data[6:8])[0]
        height = struct.unpack('<H', data[8:10])[0]
        return width, height

    @staticmethod
    def get_bmp_dimensions(data: bytes) -> Optional[Tuple[int, int]]:
        """Extract dimensions from BMP file data."""
        if data[:2] != b'BM':
            return None
        width = struct.unpack('<i', data[18:22])[0]
        height = abs(struct.unpack('<i', data[22:26])[0])
        return width, height

    @staticmethod
    def get_webp_dimensions(data: bytes) -> Optional[Tuple[int, int]]:
        """Extract dimensions from WebP file data."""
        if data[:4] != b'RIFF' or data[8:12] != b'WEBP':
            return None
        if data[12:16] == b'VP8 ':
            width = struct.unpack('<H', data[26:28])[0] & 0x3FFF
            height = struct.unpack('<H', data[28:30])[0] & 0x3FFF
            return width, height
        elif data[12:16] == b'VP8L':
            bits = struct.unpack('<I', data[21:25])[0]
            width = (bits & 0x3FFF) + 1
            height = ((bits >> 14) & 0x3FFF) + 1
            return width, height
        elif data[12:16] == b'VP8X':
            width = struct.unpack('<I', data[24:28])[0] + 1
            height = struct.unpack('<I', data[28:32])[0] + 1
            return width, height
        return None

    @classmethod
    def get_dimensions(cls, file_path: str) -> Optional[Tuple[int, int]]:
        """Get image dimensions from file."""
        try:
            with open(file_path, 'rb') as f:
                header = f.read(64)
            fmt = cls.get_format(file_path)
            if fmt == 'JPEG':
                return cls.get_jpeg_dimensions(header)
            elif fmt == 'PNG':
                return cls.get_png_dimensions(header)
            elif fmt == 'GIF':
                return cls.get_gif_dimensions(header)
            elif fmt == 'BMP':
                return cls.get_bmp_dimensions(header)
            elif fmt == 'WebP':
                return cls.get_webp_dimensions(header)
            return None
        except Exception:
            return None

    @staticmethod
    def get_file_hash(file_path: str) -> str:
        """Calculate SHA-256 hash of a file."""
        sha256 = hashlib.sha256()
        with open(file_path, 'rb') as f:
            for chunk in iter(lambda: f.read(8192), b''):
                sha256.update(chunk)
        return sha256.hexdigest()

    @staticmethod
    def get_file_size(file_path: str) -> int:
        """Get file size in bytes."""
        import os
        return os.path.getsize(file_path)

    @staticmethod
    def format_size(size_bytes: int) -> str:
        """Format file size in human-readable format."""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.1f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.1f} TB"

    @staticmethod
    def generate_thumbnail_data(data: bytes, max_size: int = 64) -> Optional[bytes]:
        """Generate a tiny thumbnail from image data (PNG format, very small).
        This creates a minimal 1x1 PNG with the average color of the image."""
        try:
            # Calculate average color from image data
            # Skip header bytes and sample evenly
            sample_step = max(1, len(data) // 1000)
            r_sum, g_sum, b_sum, count = 0, 0, 0, 0
            for i in range(0, min(len(data), 100000), sample_step):
                r_sum += data[i]
                if i + 1 < len(data):
                    g_sum += data[i + 1]
                if i + 2 < len(data):
                    b_sum += data[i + 2]
                count += 1

            if count == 0:
                return None

            r = r_sum // count
            g = g_sum // count
            b = b_sum // count

            # Create a minimal 1x1 PNG
            png = ImageProcessor._create_minimal_png(r, g, b)
            return png
        except Exception:
            return None

    @staticmethod
    def _create_minimal_png(r: int, g: int, b: int) -> bytes:
        """Create a minimal 1x1 PNG with given RGB color."""
        # PNG signature
        signature = b'\x89PNG\r\n\x1a\n'

        # IHDR chunk: width=1, height=1, bit_depth=8, color_type=2 (RGB)
        ihdr_data = struct.pack('>IIBBBBB', 1, 1, 8, 2, 0, 0, 0)
        ihdr_crc = zlib.crc32(b'IHDR' + ihdr_data) & 0xFFFFFFFF
        ihdr = struct.pack('>I', 13) + b'IHDR' + ihdr_data + struct.pack('>I', ihdr_crc)

        # IDAT chunk: filter byte (0) + RGB pixels
        raw_data = bytes([0, r, g, b])
        compressed = zlib.compress(raw_data)
        idat_crc = zlib.crc32(b'IDAT' + compressed) & 0xFFFFFFFF
        idat = struct.pack('>I', len(compressed)) + b'IDAT' + compressed + struct.pack('>I', idat_crc)

        # IEND chunk
        iend_crc = zlib.crc32(b'IEND') & 0xFFFFFFFF
        iend = struct.pack('>I', 0) + b'IEND' + struct.pack('>I', iend_crc)

        return signature + ihdr + idat + iend

    @staticmethod
    def is_image_file(file_path: str) -> bool:
        """Check if file is a supported image format."""
        import os
        ext = os.path.splitext(file_path)[1].lower()
        return ext in ImageProcessor.SUPPORTED_FORMATS
