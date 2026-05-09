"""
PixelVault - Password strength checker
Zero external dependencies
"""

import re
import math
from typing import Dict, Any


class PasswordChecker:
    """Evaluate password strength with detailed feedback."""

    COMMON_PASSWORDS = {
        'password', '123456', '12345678', 'qwerty', 'abc123', 'monkey',
        'master', 'dragon', '111111', 'baseball', 'iloveyou', 'trustno1',
        'sunshine', 'princess', 'football', 'shadow', 'superman', 'michael',
        'letmein', 'welcome', 'admin', 'login', 'passw0rd', 'hello',
        '000000', 'charlie', 'donald', 'password1', 'qwerty123',
    }

    KEYBOARD_PATTERNS = [
        'qwerty', 'asdfgh', 'zxcvbn', 'qazwsx', '1qaz2wsx',
        '!@#$%', 'qwertz', 'azerty', '1234qwer', 'qweasdzxc',
    ]

    @classmethod
    def evaluate(cls, password: str) -> Dict[str, Any]:
        """Evaluate password strength. Returns score (0-100) and feedback."""
        if not password:
            return {'score': 0, 'level': 'EMPTY', 'feedback': ['Password cannot be empty']}

        score = 0
        feedback = []
        checks = {}

        # Length check
        length = len(password)
        checks['length'] = length
        if length >= 16:
            score += 30
        elif length >= 12:
            score += 25
        elif length >= 8:
            score += 15
        else:
            score += 5
            feedback.append("⚠️ Password should be at least 8 characters (12+ recommended)")

        # Uppercase check
        has_upper = bool(re.search(r'[A-Z]', password))
        checks['uppercase'] = has_upper
        if has_upper:
            score += 10
        else:
            feedback.append("⚠️ Add uppercase letters (A-Z)")

        # Lowercase check
        has_lower = bool(re.search(r'[a-z]', password))
        checks['lowercase'] = has_lower
        if has_lower:
            score += 10
        else:
            feedback.append("⚠️ Add lowercase letters (a-z)")

        # Digit check
        has_digit = bool(re.search(r'[0-9]', password))
        checks['digit'] = has_digit
        if has_digit:
            score += 10
        else:
            feedback.append("⚠️ Add numbers (0-9)")

        # Special character check
        has_special = bool(re.search(r'[!@#$%^&*()_+\-=\[\]{};\'\\:"|,<.>/?`~]', password))
        checks['special'] = has_special
        if has_special:
            score += 15
        else:
            feedback.append("⚠️ Add special characters (!@#$%^&*...)")

        # Character variety bonus
        variety = sum([has_upper, has_lower, has_digit, has_special])
        if variety >= 4:
            score += 10
            feedback.append("✅ Excellent character variety")
        elif variety >= 3:
            score += 5

        # Entropy calculation
        charset_size = 0
        if has_lower:
            charset_size += 26
        if has_upper:
            charset_size += 26
        if has_digit:
            charset_size += 10
        if has_special:
            charset_size += 32
        if charset_size > 0:
            entropy = length * math.log2(charset_size)
            checks['entropy'] = round(entropy, 1)
            if entropy >= 60:
                score += 15
            elif entropy >= 40:
                score += 10

        # Common password check
        is_common = password.lower() in cls.COMMON_PASSWORDS
        checks['common'] = is_common
        if is_common:
            score = max(0, score - 50)
            feedback.append("🚫 This is a commonly used password!")

        # Keyboard pattern check
        has_pattern = any(p in password.lower() for p in cls.KEYBOARD_PATTERNS)
        checks['keyboard_pattern'] = has_pattern
        if has_pattern:
            score = max(0, score - 20)
            feedback.append("⚠️ Avoid keyboard patterns (qwerty, asdfgh...)")

        # Sequential characters check
        sequential = 0
        for i in range(len(password) - 2):
            if (ord(password[i + 1]) == ord(password[i]) + 1 and
                    ord(password[i + 2]) == ord(password[i]) + 2):
                sequential += 1
        if sequential > 0:
            score = max(0, score - 10)
            feedback.append("⚠️ Avoid sequential characters (abc, 123...)")

        # Repeated characters check
        max_repeat = max((len(m.group(0)) for m in re.finditer(r'(.)\1+', password)), default=0)
        if max_repeat >= 3:
            score = max(0, score - 10)
            feedback.append("⚠️ Avoid repeated characters")

        # Clamp score
        score = max(0, min(100, score))

        # Determine level
        if score >= 80:
            level = 'STRONG'
            if not feedback or all('✅' in f for f in feedback):
                feedback.insert(0, "🛡️ Strong password!")
        elif score >= 60:
            level = 'MODERATE'
            feedback.insert(0, "⚡ Moderate password - consider improvements")
        elif score >= 40:
            level = 'WEAK'
            feedback.insert(0, "⚠️ Weak password - needs improvement")
        else:
            level = 'VERY_WEAK'
            feedback.insert(0, "🚫 Very weak password - easily crackable!")

        return {
            'score': score,
            'level': level,
            'feedback': feedback,
            'checks': checks,
        }
