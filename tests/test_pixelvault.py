#!/usr/bin/env python3
"""
PixelVault - Test Suite
Zero external dependencies
"""

import sys
import os
import tempfile
import shutil
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from src.crypto import CryptoEngine
from src.image_processor import ImageProcessor
from src.password import PasswordChecker
from src.vault import VaultManager


class TestCryptoEngine(unittest.TestCase):
    """Test AES-256-GCM encryption/decryption."""

    def test_encrypt_decrypt_bytes(self):
        """Test basic encrypt/decrypt cycle."""
        data = b"Hello, PixelVault! This is a secret message."
        password = "test_password_123"
        encrypted = CryptoEngine.encrypt(data, password)
        self.assertNotEqual(data, encrypted)
        decrypted = CryptoEngine.decrypt(encrypted, password)
        self.assertEqual(data, decrypted)

    def test_wrong_password(self):
        """Test decryption with wrong password returns None."""
        data = b"Secret data"
        encrypted = CryptoEngine.encrypt(data, "correct_password")
        result = CryptoEngine.decrypt(encrypted, "wrong_password")
        self.assertIsNone(result)

    def test_empty_data(self):
        """Test encrypting empty data."""
        encrypted = CryptoEngine.encrypt(b"", "password")
        decrypted = CryptoEngine.decrypt(encrypted, "password")
        self.assertEqual(b"", decrypted)

    def test_large_data(self):
        """Test encrypting large data (1MB)."""
        data = os.urandom(1024 * 1024)
        password = "large_data_password"
        encrypted = CryptoEngine.encrypt(data, password)
        decrypted = CryptoEngine.decrypt(encrypted, password)
        self.assertEqual(data, decrypted)

    def test_binary_data(self):
        """Test encrypting binary data."""
        data = bytes(range(256)) * 100
        encrypted = CryptoEngine.encrypt(data, "binary_pw")
        decrypted = CryptoEngine.decrypt(encrypted, "binary_pw")
        self.assertEqual(data, decrypted)

    def test_encrypt_decrypt_file(self):
        """Test file encryption/decryption."""
        with tempfile.NamedTemporaryFile(delete=False, suffix='.txt') as f:
            f.write(b"File content for testing")
            input_path = f.name

        enc_path = input_path + '.enc'
        dec_path = input_path + '.dec'

        try:
            self.assertTrue(CryptoEngine.encrypt_file(input_path, enc_path, "file_pw"))
            self.assertTrue(os.path.isfile(enc_path))
            self.assertTrue(CryptoEngine.decrypt_file(enc_path, dec_path, "file_pw"))

            with open(dec_path, 'rb') as f:
                self.assertEqual(b"File content for testing", f.read())
        finally:
            for p in [input_path, enc_path, dec_path]:
                if os.path.exists(p):
                    os.unlink(p)

    def test_password_hash_verify(self):
        """Test password hashing and verification."""
        hashed = CryptoEngine.hash_password("my_password")
        self.assertTrue(CryptoEngine.verify_password("my_password", hashed))
        self.assertFalse(CryptoEngine.verify_password("wrong_password", hashed))

    def test_different_encryptions_differ(self):
        """Test that encrypting same data twice produces different ciphertexts."""
        data = b"Same data"
        pw = "same_password"
        enc1 = CryptoEngine.encrypt(data, pw)
        enc2 = CryptoEngine.encrypt(data, pw)
        self.assertNotEqual(enc1, enc2)
        # But both should decrypt correctly
        self.assertEqual(data, CryptoEngine.decrypt(enc1, pw))
        self.assertEqual(data, CryptoEngine.decrypt(enc2, pw))

    def test_tampered_data(self):
        """Test that tampering with encrypted data is detected."""
        data = b"Important data"
        encrypted = bytearray(CryptoEngine.encrypt(data, "password"))
        # Tamper with ciphertext
        encrypted[-1] ^= 0xFF
        result = CryptoEngine.decrypt(bytes(encrypted), "password")
        self.assertIsNone(result)


class TestImageProcessor(unittest.TestCase):
    """Test image processing utilities."""

    def test_format_size(self):
        """Test file size formatting."""
        self.assertEqual("100.0 B", ImageProcessor.format_size(100))
        self.assertEqual("1.0 KB", ImageProcessor.format_size(1024))
        self.assertEqual("1.0 MB", ImageProcessor.format_size(1024 * 1024))
        self.assertEqual("1.0 GB", ImageProcessor.format_size(1024 ** 3))

    def test_is_image_file(self):
        """Test image file detection."""
        self.assertTrue(ImageProcessor.is_image_file("test.png"))
        self.assertTrue(ImageProcessor.is_image_file("photo.JPG"))
        self.assertTrue(ImageProcessor.is_image_file("image.webp"))
        self.assertFalse(ImageProcessor.is_image_file("document.pdf"))
        self.assertFalse(ImageProcessor.is_image_file("script.py"))

    def test_get_format(self):
        """Test format detection."""
        self.assertEqual("PNG", ImageProcessor.get_format("test.png"))
        self.assertEqual("JPEG", ImageProcessor.get_format("photo.jpg"))
        self.assertEqual("JPEG", ImageProcessor.get_format("photo.jpeg"))
        self.assertEqual("GIF", ImageProcessor.get_format("anim.gif"))
        self.assertIsNone(ImageProcessor.get_format("file.txt"))

    def test_minimal_png_creation(self):
        """Test minimal PNG creation."""
        png = ImageProcessor._create_minimal_png(255, 0, 0)
        self.assertTrue(png.startswith(b'\x89PNG'))
        self.assertGreater(len(png), 0)

    def test_generate_thumbnail(self):
        """Test thumbnail generation."""
        # Create a fake image data
        data = bytes([255, 0, 0] * 1000)
        thumb = ImageProcessor.generate_thumbnail_data(data)
        self.assertIsNotNone(thumb)
        self.assertTrue(thumb.startswith(b'\x89PNG'))

    def test_file_hash(self):
        """Test file hash calculation."""
        with tempfile.NamedTemporaryFile(delete=False, mode='wb') as f:
            f.write(b"test content")
            path = f.name
        try:
            h1 = ImageProcessor.get_file_hash(path)
            h2 = ImageProcessor.get_file_hash(path)
            self.assertEqual(h1, h2)
            self.assertEqual(64, len(h1))  # SHA-256 hex
        finally:
            os.unlink(path)


class TestPasswordChecker(unittest.TestCase):
    """Test password strength evaluation."""

    def test_empty_password(self):
        """Test empty password."""
        result = PasswordChecker.evaluate("")
        self.assertEqual(0, result['score'])

    def test_weak_password(self):
        """Test weak password."""
        result = PasswordChecker.evaluate("123456")
        self.assertLess(result['score'], 40)

    def test_moderate_password(self):
        """Test moderate password."""
        result = PasswordChecker.evaluate("Hello123")
        self.assertGreaterEqual(result['score'], 40)
        self.assertLess(result['score'], 80)

    def test_strong_password(self):
        """Test strong password."""
        result = PasswordChecker.evaluate("MyStr0ng!P@ssw0rd#2024")
        self.assertGreaterEqual(result['score'], 80)

    def test_common_password(self):
        """Test common password penalty."""
        result = PasswordChecker.evaluate("password")
        self.assertLess(result['score'], 30)

    def test_keyboard_pattern(self):
        """Test keyboard pattern penalty."""
        result = PasswordChecker.evaluate("qwerty123")
        self.assertLess(result['score'], 50)


class TestVaultManager(unittest.TestCase):
    """Test vault management operations."""

    def setUp(self):
        """Create temporary vault for testing."""
        self.temp_dir = tempfile.mkdtemp()
        self.vault_path = os.path.join(self.temp_dir, "test_vault")
        self.password = "TestP@ssw0rd!2024"
        self.vault = VaultManager(self.vault_path)
        self.vault.create_vault(self.password)

    def tearDown(self):
        """Clean up temporary files."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_create_vault(self):
        """Test vault creation."""
        self.assertTrue(os.path.isdir(self.vault_path))
        self.assertTrue(os.path.isfile(os.path.join(self.vault_path, "vault.json")))
        self.assertTrue(VaultManager.is_vault(self.vault_path))

    def test_unlock_vault(self):
        """Test vault unlocking."""
        vault2 = VaultManager(self.vault_path)
        self.assertTrue(vault2.unlock(self.password))
        self.assertFalse(vault2.unlock("wrong_password"))

    def test_import_and_export(self):
        """Test image import and export."""
        # Create a test PNG
        test_image = os.path.join(self.temp_dir, "test.png")
        png_data = ImageProcessor._create_minimal_png(128, 64, 200)
        with open(test_image, 'wb') as f:
            f.write(png_data)

        # Import
        item = self.vault.import_image(test_image, self.password, name="Test Image", tags=["test"])
        self.assertIsNotNone(item)
        self.assertEqual("Test Image", item.name)
        self.assertEqual(["test"], item.tags)
        self.assertEqual(1, self.vault.item_count)

        # Export
        export_path = os.path.join(self.temp_dir, "exported.png")
        self.assertTrue(self.vault.export_image(item.id, export_path, self.password))
        with open(export_path, 'rb') as f:
            self.assertEqual(png_data, f.read())

    def test_remove_item(self):
        """Test item removal."""
        test_image = os.path.join(self.temp_dir, "test.png")
        with open(test_image, 'wb') as f:
            f.write(ImageProcessor._create_minimal_png(0, 0, 0))

        item = self.vault.import_image(test_image, self.password)
        self.assertIsNotNone(item)
        self.assertEqual(1, self.vault.item_count)

        self.assertTrue(self.vault.remove_item(item.id))
        self.assertEqual(0, self.vault.item_count)

    def test_search(self):
        """Test search functionality."""
        for i in range(3):
            path = os.path.join(self.temp_dir, f"img{i}.png")
            with open(path, 'wb') as f:
                f.write(ImageProcessor._create_minimal_png(i * 80, 0, 0))
            self.vault.import_image(path, self.password, name=f"Image {i}", tags=[f"tag{i}"])

        results = self.vault.search("Image")
        self.assertEqual(3, len(results))

        results = self.vault.search("tag1")
        self.assertEqual(1, len(results))

        results = self.vault.search("nonexistent")
        self.assertEqual(0, len(results))

    def test_tag_management(self):
        """Test tag add/remove."""
        test_image = os.path.join(self.temp_dir, "test.png")
        with open(test_image, 'wb') as f:
            f.write(ImageProcessor._create_minimal_png(0, 0, 0))

        item = self.vault.import_image(test_image, self.password)
        self.assertTrue(self.vault.add_tag(item.id, "new_tag"))
        self.assertIn("new_tag", self.vault.items[item.id].tags)
        self.assertTrue(self.vault.remove_tag(item.id, "new_tag"))
        self.assertNotIn("new_tag", self.vault.items[item.id].tags)

    def test_stats(self):
        """Test vault statistics."""
        stats = self.vault.get_stats()
        self.assertEqual(0, stats['total_items'])
        self.assertEqual("0.0 B", stats['total_size_formatted'])

    def test_batch_import(self):
        """Test batch import."""
        paths = []
        for i in range(5):
            path = os.path.join(self.temp_dir, f"batch{i}.png")
            with open(path, 'wb') as f:
                f.write(ImageProcessor._create_minimal_png(i * 50, 0, 0))
            paths.append(path)

        imported = self.vault.batch_import(paths, self.password, tags=["batch"])
        self.assertEqual(5, len(imported))
        self.assertEqual(5, self.vault.item_count)

    def test_change_password(self):
        """Test password change."""
        test_image = os.path.join(self.temp_dir, "test.png")
        with open(test_image, 'wb') as f:
            f.write(ImageProcessor._create_minimal_png(0, 0, 0))

        self.vault.import_image(test_image, self.password)

        new_password = "NewP@ssw0rd!2024"
        self.assertTrue(self.vault.change_password(self.password, new_password))

        # Verify with new password
        vault2 = VaultManager(self.vault_path)
        self.assertTrue(vault2.unlock(new_password))

        # Export with new password should work
        export_path = os.path.join(self.temp_dir, "exported.png")
        self.assertTrue(vault2.export_image(
            list(vault2.items.values())[0].id, export_path, new_password))


class TestIntegration(unittest.TestCase):
    """Integration tests."""

    def test_full_workflow(self):
        """Test complete vault workflow."""
        temp_dir = tempfile.mkdtemp()
        try:
            vault_path = os.path.join(temp_dir, "workflow_vault")
            password = "W0rkflow!P@ss"

            # 1. Create vault
            vault = VaultManager(vault_path)
            self.assertTrue(vault.create_vault(password))

            # 2. Import multiple images
            for i in range(3):
                img_path = os.path.join(temp_dir, f"photo{i}.png")
                with open(img_path, 'wb') as f:
                    f.write(ImageProcessor._create_minimal_png(i * 85, i * 40, 200))
                item = vault.import_image(img_path, password,
                                          name=f"Photo {i}",
                                          tags=[f"album{i}", "vacation"])
                self.assertIsNotNone(item)

            # 3. Search
            results = vault.search("vacation")
            self.assertEqual(3, len(results))

            # 4. Export one
            export_dir = os.path.join(temp_dir, "exports")
            os.makedirs(export_dir)
            item_id = list(vault.items.values())[0].id
            self.assertTrue(vault.export_image(item_id,
                                               os.path.join(export_dir, "out.png"),
                                               password))

            # 5. Change password
            new_pw = "N3wP@ssw0rd!"
            self.assertTrue(vault.change_password(password, new_pw))

            # 6. Verify with new password
            vault2 = VaultManager(vault_path)
            self.assertTrue(vault2.unlock(new_pw))
            self.assertEqual(3, vault2.item_count)

        finally:
            shutil.rmtree(temp_dir, ignore_errors=True)


if __name__ == '__main__':
    print("=" * 60)
    print("  PixelVault Test Suite")
    print("  Running all tests...")
    print("=" * 60)
    unittest.main(verbosity=2)
