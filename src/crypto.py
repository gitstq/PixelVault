"""
PixelVault - Core cryptographic engine using AES-256-GCM
Zero external dependencies - pure Python standard library implementation
"""

import hashlib
import hmac
import os
import struct
import base64
import json
import time
from typing import Optional, Tuple


class CryptoEngine:
    """AES-256-GCM encryption engine using only Python standard library."""

    ITERATIONS = 600_000  # PBKDF2 iterations for key derivation
    SALT_SIZE = 32
    NONCE_SIZE = 12
    TAG_SIZE = 16
    KEY_SIZE = 32  # AES-256

    # AES S-Box
    SBOX = [
        0x63, 0x7C, 0x77, 0x7B, 0xF2, 0x6B, 0x6F, 0xC5, 0x30, 0x01, 0x67, 0x2B, 0xFE, 0xD7, 0xAB, 0x76,
        0xCA, 0x82, 0xC9, 0x7D, 0xFA, 0x59, 0x47, 0xF0, 0xAD, 0xD4, 0xA2, 0xAF, 0x9C, 0xA4, 0x72, 0xC0,
        0xB7, 0xFD, 0x93, 0x26, 0x36, 0x3F, 0xF7, 0xCC, 0x34, 0xA5, 0xE5, 0xF1, 0x71, 0xD8, 0x31, 0x15,
        0x04, 0xC7, 0x23, 0xC3, 0x18, 0x96, 0x05, 0x9A, 0x07, 0x12, 0x80, 0xE2, 0xEB, 0x27, 0xB2, 0x75,
        0x09, 0x83, 0x2C, 0x1A, 0x1B, 0x6E, 0x5A, 0xA0, 0x52, 0x3B, 0xD6, 0xB3, 0x29, 0xE3, 0x2F, 0x84,
        0x53, 0xD1, 0x00, 0xED, 0x20, 0xFC, 0xB1, 0x5B, 0x6A, 0xCB, 0xBE, 0x39, 0x4A, 0x4C, 0x58, 0xCF,
        0xD0, 0xEF, 0xAA, 0xFB, 0x43, 0x4D, 0x33, 0x85, 0x45, 0xF9, 0x02, 0x7F, 0x50, 0x3C, 0x9F, 0xA8,
        0x51, 0xA3, 0x40, 0x8F, 0x92, 0x9D, 0x38, 0xF5, 0xBC, 0xB6, 0xDA, 0x21, 0x10, 0xFF, 0xF3, 0xD2,
        0xCD, 0x0C, 0x13, 0xEC, 0x5F, 0x97, 0x44, 0x17, 0xC4, 0xA7, 0x7E, 0x3D, 0x64, 0x5D, 0x19, 0x73,
        0x60, 0x81, 0x4F, 0xDC, 0x22, 0x2A, 0x90, 0x88, 0x46, 0xEE, 0xB8, 0x14, 0xDE, 0x5E, 0x0B, 0xDB,
        0xE0, 0x32, 0x3A, 0x0A, 0x49, 0x06, 0x24, 0x5C, 0xC2, 0xD3, 0xAC, 0x62, 0x91, 0x95, 0xE4, 0x79,
        0xE7, 0xC8, 0x37, 0x6D, 0x8D, 0xD5, 0x4E, 0xA9, 0x6C, 0x56, 0xF4, 0xEA, 0x65, 0x7A, 0xAE, 0x08,
        0xBA, 0x78, 0x25, 0x2E, 0x1C, 0xA6, 0xB4, 0xC6, 0xE8, 0xDD, 0x74, 0x1F, 0x4B, 0xBD, 0x8B, 0x8A,
        0x70, 0x3E, 0xB5, 0x66, 0x48, 0x03, 0xF6, 0x0E, 0x61, 0x35, 0x57, 0xB9, 0x86, 0xC1, 0x1D, 0x9E,
        0xE1, 0xF8, 0x98, 0x11, 0x69, 0xD9, 0x8E, 0x94, 0x9B, 0x1E, 0x87, 0xE9, 0xCE, 0x55, 0x28, 0xDF,
        0x8C, 0xA1, 0x89, 0x0D, 0xBF, 0xE6, 0x42, 0x68, 0x41, 0x99, 0x2D, 0x0F, 0xB0, 0x54, 0xBB, 0x16,
    ]

    INV_SBOX = [0] * 256
    for _i, _v in enumerate(SBOX):
        INV_SBOX[_v] = _i

    # Round constants
    RCON = [0x01, 0x02, 0x04, 0x08, 0x10, 0x20, 0x40, 0x80, 0x1B, 0x36]

    @classmethod
    def _xtime(cls, a: int) -> int:
        """Multiply by 2 in GF(2^8)."""
        return ((a << 1) ^ 0x1B) & 0xFF if a & 0x80 else (a << 1) & 0xFF

    @classmethod
    def _mix_single_column(cls, col: list) -> list:
        """Mix a single column in the AES state."""
        t = col[0] ^ col[1] ^ col[2] ^ col[3]
        u = col[0]
        col[0] ^= t ^ cls._xtime(col[0] ^ col[1])
        col[1] ^= t ^ cls._xtime(col[1] ^ col[2])
        col[2] ^= t ^ cls._xtime(col[2] ^ col[3])
        col[3] ^= t ^ cls._xtime(col[3] ^ u)
        return col

    @classmethod
    def _inv_mix_single_column(cls, col: list) -> list:
        """Inverse mix a single column."""
        u = col[0]
        v = col[1]
        col[0] = cls._xtime(cls._xtime(u ^ v)) ^ cls._xtime(u ^ col[2]) ^ cls._xtime(v ^ col[2]) ^ col[3]
        u = col[0]
        col[0] ^= cls._xtime(cls._xtime(col[1] ^ col[3])) ^ col[1] ^ col[2] ^ col[3]
        col[1] ^= cls._xtime(cls._xtime(u ^ col[3])) ^ u ^ col[2] ^ col[3]
        col[2] ^= cls._xtime(cls._xtime(u ^ col[1])) ^ u ^ col[1] ^ col[3]
        col[3] ^= cls._xtime(cls._xtime(u ^ col[1]))
        return col

    @classmethod
    def _sub_bytes(cls, state: list) -> list:
        return [[cls.SBOX[b] for b in row] for row in state]

    @classmethod
    def _inv_sub_bytes(cls, state: list) -> list:
        return [[cls.INV_SBOX[b] for b in row] for row in state]

    @classmethod
    def _shift_rows(cls, state: list) -> list:
        state[1] = state[1][1:] + state[1][:1]
        state[2] = state[2][2:] + state[2][:2]
        state[3] = state[3][3:] + state[3][:3]
        return state

    @classmethod
    def _inv_shift_rows(cls, state: list) -> list:
        state[1] = state[1][-1:] + state[1][:-1]
        state[2] = state[2][-2:] + state[2][:-2]
        state[3] = state[3][-3:] + state[3][:-3]
        return state

    @classmethod
    def _add_round_key(cls, state: list, round_key: list) -> list:
        for i in range(4):
            for j in range(4):
                state[i][j] ^= round_key[i][j]
        return state

    @classmethod
    def _key_expansion(cls, key: bytes) -> list:
        """Expand 32-byte key into round keys."""
        nk = 8  # Key length in 32-bit words (AES-256)
        nr = 14  # Number of rounds (AES-256)
        nb = 4  # Block size in 32-bit words

        # Convert key to words
        w = []
        for i in range(nk):
            w.append(list(key[4 * i:4 * i + 4]))

        for i in range(nk, nb * (nr + 1)):
            temp = list(w[i - 1])
            if i % nk == 0:
                # RotWord
                temp = temp[1:] + temp[:1]
                # SubWord
                temp = [cls.SBOX[b] for b in temp]
                # XOR with Rcon
                temp[0] ^= cls.RCON[i // nk - 1]
            elif i % nk == 4:
                temp = [cls.SBOX[b] for b in temp]
            w.append([w[i - nk][j] ^ temp[j] for j in range(4)])

        # Convert to round keys (state format)
        round_keys = []
        for r in range(nr + 1):
            rk = [[0] * 4 for _ in range(4)]
            for j in range(4):
                for i in range(4):
                    rk[i][j] = w[r * nb + j][i]
            round_keys.append(rk)
        return round_keys

    @classmethod
    def _bytes_to_state(cls, data: bytes) -> list:
        state = [[0] * 4 for _ in range(4)]
        for i in range(16):
            state[i % 4][i // 4] = data[i]
        return state

    @classmethod
    def _state_to_bytes(cls, state: list) -> bytes:
        result = bytearray(16)
        for i in range(4):
            for j in range(4):
                result[j * 4 + i] = state[i][j]
        return bytes(result)

    @classmethod
    def _aes_encrypt_block(cls, block: bytes, round_keys: list) -> bytes:
        """Encrypt a single 16-byte block using AES-256."""
        nr = 14
        state = cls._bytes_to_state(block)
        state = cls._add_round_key(state, round_keys[0])

        for rnd in range(1, nr):
            state = cls._sub_bytes(state)
            state = cls._shift_rows(state)
            # MixColumns
            for j in range(4):
                col = [state[i][j] for i in range(4)]
                col = cls._mix_single_column(col)
                for i in range(4):
                    state[i][j] = col[i]
            state = cls._add_round_key(state, round_keys[rnd])

        state = cls._sub_bytes(state)
        state = cls._shift_rows(state)
        state = cls._add_round_key(state, round_keys[nr])
        return cls._state_to_bytes(state)

    @classmethod
    def _aes_decrypt_block(cls, block: bytes, round_keys: list) -> bytes:
        """Decrypt a single 16-byte block using AES-256."""
        nr = 14
        state = cls._bytes_to_state(block)
        state = cls._add_round_key(state, round_keys[nr])

        for rnd in range(nr - 1, 0, -1):
            state = cls._inv_shift_rows(state)
            state = cls._inv_sub_bytes(state)
            state = cls._add_round_key(state, round_keys[rnd])
            # InvMixColumns
            for j in range(4):
                col = [state[i][j] for i in range(4)]
                col = cls._inv_mix_single_column(col)
                for i in range(4):
                    state[i][j] = col[i]

        state = cls._inv_shift_rows(state)
        state = cls._inv_sub_bytes(state)
        state = cls._add_round_key(state, round_keys[0])
        return cls._state_to_bytes(state)

    @classmethod
    def _ctr_encrypt(cls, key: bytes, nonce: bytes, data: bytes) -> bytes:
        """CTR mode encryption/decryption."""
        round_keys = cls._key_expansion(key)
        result = bytearray()
        block_count = (len(data) + 15) // 16

        for counter in range(block_count):
            # Build counter block: nonce (12 bytes) + counter (4 bytes big-endian)
            counter_block = nonce + struct.pack('>I', counter)
            keystream = cls._aes_encrypt_block(counter_block, round_keys)

            offset = counter * 16
            chunk = data[offset:offset + 16]
            for i in range(len(chunk)):
                result.append(chunk[i] ^ keystream[i])

        return bytes(result)

    @classmethod
    def _ghash(cls, h: bytes, data: bytes) -> bytes:
        """GHASH function for GCM."""
        def gf_mult(x: bytes, y: bytes) -> bytes:
            """Multiply two elements in GF(2^128)."""
            z = [0] * 16
            v = list(y)
            for i in range(128):
                if x[i // 8] & (1 << (7 - (i % 8))):
                    z = [(z[j] ^ v[j]) & 0xFF for j in range(16)]
                carry = v[0] & 1
                v = [((v[j] >> 1) | ((v[j + 1] & 1) << 7)) & 0xFF if j < 15 else v[j] >> 1 for j in range(16)]
                if carry:
                    v[15] ^= 0xE1
            return bytes(z)

        # Pad data to 16-byte blocks
        if len(data) % 16 != 0:
            data = data + b'\x00' * (16 - len(data) % 16)

        y = b'\x00' * 16
        for i in range(0, len(data), 16):
            block = bytes(a ^ b for a, b in zip(y, data[i:i + 16]))
            y = gf_mult(h, block)
        return y

    @classmethod
    def _gcm_encrypt(cls, key: bytes, nonce: bytes, plaintext: bytes, aad: bytes = b'') -> Tuple[bytes, bytes]:
        """GCM encryption. Returns (ciphertext, tag)."""
        # H = AES_K(0^128)
        h = cls._aes_encrypt_block(b'\x00' * 16, cls._key_expansion(key))

        # Encrypt plaintext with CTR (starting from counter 2)
        ciphertext = cls._ctr_encrypt(key, nonce, plaintext)

        # Compute GHASH over AAD and ciphertext
        # J0 = nonce || 0^31 || 1
        j0 = nonce + b'\x00\x00\x00\x01'

        ghash_data = aad
        if len(ghash_data) % 16 != 0:
            ghash_data += b'\x00' * (16 - len(ghash_data) % 16)
        ghash_data += ciphertext
        if len(ciphertext) % 16 != 0:
            ghash_data += b'\x00' * (16 - len(ciphertext) % 16)

        # Length block: len(AAD) in bits (64-bit) || len(C) in bits (64-bit)
        len_block = struct.pack('>QQ', len(aad) * 8, len(ciphertext) * 8)
        ghash_data += len_block

        s = cls._ghash(h, ghash_data)

        # Tag = GCTR_K(inc32(J0), S)
        j0_inc = nonce + struct.pack('>I', 1)
        tag = cls._ctr_encrypt(key, j0_inc, s)[:cls.TAG_SIZE]

        return ciphertext, tag

    @classmethod
    def _gcm_decrypt(cls, key: bytes, nonce: bytes, ciphertext: bytes, tag: bytes, aad: bytes = b'') -> Optional[bytes]:
        """GCM decryption. Returns plaintext or None if authentication fails."""
        h = cls._aes_encrypt_block(b'\x00' * 16, cls._key_expansion(key))

        # Recompute tag
        ghash_data = aad
        if len(ghash_data) % 16 != 0:
            ghash_data += b'\x00' * (16 - len(ghash_data) % 16)
        ghash_data += ciphertext
        if len(ciphertext) % 16 != 0:
            ghash_data += b'\x00' * (16 - len(ciphertext) % 16)
        len_block = struct.pack('>QQ', len(aad) * 8, len(ciphertext) * 8)
        ghash_data += len_block

        s = cls._ghash(h, ghash_data)
        j0_inc = nonce + struct.pack('>I', 1)
        computed_tag = cls._ctr_encrypt(key, j0_inc, s)[:cls.TAG_SIZE]

        # Constant-time comparison
        if not hmac.compare_digest(tag, computed_tag):
            return None

        # Decrypt
        plaintext = cls._ctr_encrypt(key, nonce, ciphertext)
        return plaintext

    @classmethod
    def derive_key(cls, password: str, salt: bytes) -> bytes:
        """Derive a 32-byte key from password using PBKDF2-HMAC-SHA256."""
        return hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, cls.ITERATIONS, dklen=cls.KEY_SIZE)

    @classmethod
    def encrypt(cls, data: bytes, password: str) -> bytes:
        """Encrypt data with password. Returns: salt(32) + nonce(12) + tag(16) + ciphertext."""
        salt = os.urandom(cls.SALT_SIZE)
        nonce = os.urandom(cls.NONCE_SIZE)
        key = cls.derive_key(password, salt)
        ciphertext, tag = cls._gcm_encrypt(key, nonce, data)
        return salt + nonce + tag + ciphertext

    @classmethod
    def decrypt(cls, encrypted_data: bytes, password: str) -> Optional[bytes]:
        """Decrypt data with password. Returns plaintext or None if wrong password."""
        if len(encrypted_data) < cls.SALT_SIZE + cls.NONCE_SIZE + cls.TAG_SIZE:
            return None
        salt = encrypted_data[:cls.SALT_SIZE]
        nonce = encrypted_data[cls.SALT_SIZE:cls.SALT_SIZE + cls.NONCE_SIZE]
        tag = encrypted_data[cls.SALT_SIZE + cls.NONCE_SIZE:cls.SALT_SIZE + cls.NONCE_SIZE + cls.TAG_SIZE]
        ciphertext = encrypted_data[cls.SALT_SIZE + cls.NONCE_SIZE + cls.TAG_SIZE:]
        key = cls.derive_key(password, salt)
        return cls._gcm_decrypt(key, nonce, ciphertext, tag)

    @classmethod
    def encrypt_file(cls, input_path: str, output_path: str, password: str) -> bool:
        """Encrypt a file with password."""
        try:
            with open(input_path, 'rb') as f:
                data = f.read()
            encrypted = cls.encrypt(data, password)
            with open(output_path, 'wb') as f:
                f.write(encrypted)
            return True
        except Exception:
            return False

    @classmethod
    def decrypt_file(cls, input_path: str, output_path: str, password: str) -> bool:
        """Decrypt a file with password."""
        try:
            with open(input_path, 'rb') as f:
                encrypted = f.read()
            data = cls.decrypt(encrypted, password)
            if data is None:
                return False
            with open(output_path, 'wb') as f:
                f.write(data)
            return True
        except Exception:
            return False

    @classmethod
    def hash_password(cls, password: str) -> str:
        """Hash password for verification (stored as master hash)."""
        salt = os.urandom(16)
        key = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, cls.ITERATIONS, dklen=32)
        return base64.b64encode(salt + key).decode('ascii')

    @classmethod
    def verify_password(cls, password: str, stored_hash: str) -> bool:
        """Verify password against stored hash."""
        try:
            data = base64.b64decode(stored_hash)
            salt = data[:16]
            key = data[16:]
            computed = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, cls.ITERATIONS, dklen=32)
            return hmac.compare_digest(key, computed)
        except Exception:
            return False
