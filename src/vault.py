"""
PixelVault - Vault storage manager
Handles encrypted image storage, metadata, and vault operations
"""

import json
import os
import time
import shutil
from typing import Optional, List, Dict, Any

from .crypto import CryptoEngine
from .image_processor import ImageProcessor


class VaultItem:
    """Represents a single item in the vault."""

    def __init__(self, item_id: str, name: str, original_name: str,
                 format: str, size: int, width: int = 0, height: int = 0,
                 tags: List[str] = None, file_hash: str = "",
                 thumbnail_b64: str = "", added_at: float = None,
                 encrypted_path: str = ""):
        self.id = item_id
        self.name = name
        self.original_name = original_name
        self.format = format
        self.size = size
        self.width = width
        self.height = height
        self.tags = tags or []
        self.file_hash = file_hash
        self.thumbnail_b64 = thumbnail_b64
        self.added_at = added_at or time.time()
        self.encrypted_path = encrypted_path

    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'name': self.name,
            'original_name': self.original_name,
            'format': self.format,
            'size': self.size,
            'width': self.width,
            'height': self.height,
            'tags': self.tags,
            'file_hash': self.file_hash,
            'thumbnail_b64': self.thumbnail_b64,
            'added_at': self.added_at,
            'encrypted_path': self.encrypted_path,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'VaultItem':
        # Map 'id' key to 'item_id' parameter
        if 'id' in data and 'item_id' not in data:
            data['item_id'] = data.pop('id')
        return cls(**data)


class VaultManager:
    """Manages encrypted image vault storage."""

    VAULT_VERSION = "1.0.0"
    META_FILE = "vault.json"
    DATA_DIR = "data"
    THUMB_DIR = "thumbs"

    DEFAULT_CATEGORIES = [
        "📄 Documents", "🔑 Credentials", "📸 Screenshots",
        "🖼️ Photos", "🔒 Private", "💼 Work", "⭐ Favorites", "🏷️ Other"
    ]

    def __init__(self, vault_path: str):
        self.vault_path = os.path.abspath(vault_path)
        self.data_dir = os.path.join(self.vault_path, self.DATA_DIR)
        self.thumb_dir = os.path.join(self.vault_path, self.THUMB_DIR)
        self.meta_path = os.path.join(self.vault_path, self.META_FILE)
        self._items: Dict[str, VaultItem] = {}
        self._master_hash: str = ""
        self._is_loaded = False

    @property
    def items(self) -> Dict[str, VaultItem]:
        return self._items

    @property
    def item_count(self) -> int:
        return len(self._items)

    def create_vault(self, password: str) -> bool:
        """Create a new vault with master password."""
        if os.path.exists(self.vault_path):
            return False

        os.makedirs(self.data_dir, exist_ok=True)
        os.makedirs(self.thumb_dir, exist_ok=True)

        self._master_hash = CryptoEngine.hash_password(password)
        meta = {
            'version': self.VAULT_VERSION,
            'master_hash': self._master_hash,
            'categories': self.DEFAULT_CATEGORIES,
            'items': {},
            'created_at': time.time(),
            'updated_at': time.time(),
        }

        with open(self.meta_path, 'w', encoding='utf-8') as f:
            json.dump(meta, f, indent=2, ensure_ascii=False)

        self._is_loaded = True
        return True

    def unlock(self, password: str) -> bool:
        """Unlock vault with master password."""
        if not os.path.exists(self.meta_path):
            return False

        try:
            with open(self.meta_path, 'r', encoding='utf-8') as f:
                meta = json.load(f)

            if not CryptoEngine.verify_password(password, meta['master_hash']):
                return False

            self._master_hash = meta['master_hash']
            for item_id, item_data in meta.get('items', {}).items():
                self._items[item_id] = VaultItem.from_dict(item_data)

            self._is_loaded = True
            return True
        except Exception:
            return False

    def _save_meta(self) -> bool:
        """Save vault metadata to disk."""
        try:
            # Read existing created_at if available
            created_at = time.time()
            if os.path.exists(self.meta_path):
                try:
                    with open(self.meta_path, 'r', encoding='utf-8') as f:
                        existing = json.load(f)
                    created_at = existing.get('created_at', time.time())
                except Exception:
                    pass

            meta = {
                'version': self.VAULT_VERSION,
                'master_hash': self._master_hash,
                'categories': self.DEFAULT_CATEGORIES,
                'items': {iid: item.to_dict() for iid, item in self._items.items()},
                'created_at': created_at,
                'updated_at': time.time(),
            }
            with open(self.meta_path, 'w', encoding='utf-8') as f:
                json.dump(meta, f, indent=2, ensure_ascii=False)
            return True
        except Exception:
            return False

    def import_image(self, file_path: str, password: str,
                     name: str = "", tags: List[str] = None) -> Optional[VaultItem]:
        """Import and encrypt an image into the vault."""
        if not self._is_loaded:
            return None

        if not os.path.isfile(file_path):
            return None

        if not ImageProcessor.is_image_file(file_path):
            return None

        try:
            # Read image data
            with open(file_path, 'rb') as f:
                image_data = f.read()

            # Generate unique ID using random bytes
            item_id = os.urandom(8).hex()

            # Get metadata
            fmt = ImageProcessor.get_format(file_path) or "Unknown"
            size = len(image_data)
            dims = ImageProcessor.get_dimensions(file_path)
            width, height = dims if dims else (0, 0)
            file_hash = ImageProcessor.get_file_hash(file_path)
            original_name = os.path.basename(file_path)

            # Generate thumbnail
            thumb_data = ImageProcessor.generate_thumbnail_data(image_data)
            import base64
            thumbnail_b64 = base64.b64encode(thumb_data).decode('ascii') if thumb_data else ""

            # Encrypt and save
            encrypted_filename = f"{item_id}.enc"
            encrypted_path = os.path.join(self.data_dir, encrypted_filename)
            success = CryptoEngine.encrypt_file(file_path, encrypted_path, password)
            if not success:
                return None

            # Save thumbnail (unencrypted, tiny)
            if thumb_data:
                thumb_path = os.path.join(self.thumb_dir, f"{item_id}.png")
                with open(thumb_path, 'wb') as f:
                    f.write(thumb_data)

            # Create vault item
            item = VaultItem(
                item_id=item_id,
                name=name or os.path.splitext(original_name)[0],
                original_name=original_name,
                format=fmt,
                size=size,
                width=width,
                height=height,
                tags=tags or [],
                file_hash=file_hash,
                thumbnail_b64=thumbnail_b64,
                encrypted_path=encrypted_filename,
            )

            self._items[item_id] = item
            self._save_meta()
            return item

        except Exception:
            return None

    def export_image(self, item_id: str, output_path: str, password: str) -> bool:
        """Decrypt and export an image from the vault."""
        if not self._is_loaded or item_id not in self._items:
            return False

        item = self._items[item_id]
        encrypted_path = os.path.join(self.data_dir, item.encrypted_path)

        if not os.path.isfile(encrypted_path):
            return False

        return CryptoEngine.decrypt_file(encrypted_path, output_path, password)

    def remove_item(self, item_id: str) -> bool:
        """Remove an item from the vault."""
        if not self._is_loaded or item_id not in self._items:
            return False

        item = self._items[item_id]

        # Delete encrypted file
        enc_path = os.path.join(self.data_dir, item.encrypted_path)
        if os.path.isfile(enc_path):
            os.remove(enc_path)

        # Delete thumbnail
        thumb_path = os.path.join(self.thumb_dir, f"{item_id}.png")
        if os.path.isfile(thumb_path):
            os.remove(thumb_path)

        del self._items[item_id]
        self._save_meta()
        return True

    def search(self, query: str) -> List[VaultItem]:
        """Search items by name or tags."""
        if not query:
            return list(self._items.values())

        query_lower = query.lower()
        results = []
        for item in self._items.values():
            if (query_lower in item.name.lower() or
                query_lower in item.original_name.lower() or
                any(query_lower in tag.lower() for tag in item.tags) or
                query_lower in item.format.lower()):
                results.append(item)
        return results

    def get_items_by_tag(self, tag: str) -> List[VaultItem]:
        """Get all items with a specific tag."""
        return [item for item in self._items.values() if tag in item.tags]

    def add_tag(self, item_id: str, tag: str) -> bool:
        """Add a tag to an item."""
        if item_id not in self._items:
            return False
        if tag not in self._items[item_id].tags:
            self._items[item_id].tags.append(tag)
            self._save_meta()
        return True

    def remove_tag(self, item_id: str, tag: str) -> bool:
        """Remove a tag from an item."""
        if item_id not in self._items:
            return False
        if tag in self._items[item_id].tags:
            self._items[item_id].tags.remove(tag)
            self._save_meta()
        return True

    def get_stats(self) -> Dict[str, Any]:
        """Get vault statistics."""
        total_size = sum(item.size for item in self._items.values())
        all_tags = set()
        for item in self._items.values():
            all_tags.update(item.tags)

        return {
            'total_items': len(self._items),
            'total_size': total_size,
            'total_size_formatted': ImageProcessor.format_size(total_size),
            'tags': sorted(all_tags),
            'formats': {},
        }

    def batch_import(self, file_paths: List[str], password: str,
                     tags: List[str] = None) -> List[VaultItem]:
        """Import multiple images at once."""
        imported = []
        for path in file_paths:
            item = self.import_image(path, password, tags=tags)
            if item:
                imported.append(item)
        return imported

    def batch_export(self, item_ids: List[str], output_dir: str, password: str) -> Dict[str, bool]:
        """Export multiple items at once."""
        results = {}
        os.makedirs(output_dir, exist_ok=True)
        for item_id in item_ids:
            if item_id in self._items:
                item = self._items[item_id]
                ext = self._get_extension(item.format)
                output_path = os.path.join(output_dir, f"{item.name}{ext}")
                results[item_id] = self.export_image(item_id, output_path, password)
        return results

    def batch_remove(self, item_ids: List[str]) -> Dict[str, bool]:
        """Remove multiple items at once."""
        results = {}
        for item_id in item_ids:
            results[item_id] = self.remove_item(item_id)
        return results

    def change_password(self, old_password: str, new_password: str) -> bool:
        """Change vault master password (re-encrypts all files)."""
        if not self._is_loaded:
            return False

        if not CryptoEngine.verify_password(old_password, self._master_hash):
            return False

        # Re-encrypt all files with new password
        temp_dir = os.path.join(self.vault_path, ".rekey_temp")
        os.makedirs(temp_dir, exist_ok=True)

        try:
            for item_id, item in self._items.items():
                enc_path = os.path.join(self.data_dir, item.encrypted_path)
                temp_dec = os.path.join(temp_dir, f"{item_id}.tmp")
                temp_enc = os.path.join(temp_dir, f"{item_id}.enc")

                # Decrypt with old password
                if not CryptoEngine.decrypt_file(enc_path, temp_dec, old_password):
                    return False

                # Re-encrypt with new password
                if not CryptoEngine.encrypt_file(temp_dec, temp_enc, new_password):
                    return False

                # Replace original
                shutil.move(temp_enc, enc_path)

            # Update master hash
            self._master_hash = CryptoEngine.hash_password(new_password)
            self._save_meta()

            # Cleanup
            shutil.rmtree(temp_dir, ignore_errors=True)
            return True

        except Exception:
            shutil.rmtree(temp_dir, ignore_errors=True)
            return False

    @staticmethod
    def _get_extension(fmt: str) -> str:
        """Get file extension from format string."""
        mapping = {
            'JPEG': '.jpg', 'PNG': '.png', 'GIF': '.gif',
            'BMP': '.bmp', 'WebP': '.webp', 'TIFF': '.tiff',
            'ICO': '.ico', 'SVG': '.svg',
        }
        return mapping.get(fmt, '.bin')

    @staticmethod
    def is_vault(path: str) -> bool:
        """Check if path is a valid PixelVault."""
        return os.path.isfile(os.path.join(path, 'vault.json'))
