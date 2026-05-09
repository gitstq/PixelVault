"""
PixelVault - Beautiful Terminal UI
Zero external dependencies - pure Python standard library
"""

import os
import sys
import time
import getpass
from typing import Optional, List, Callable

from .crypto import CryptoEngine
from .vault import VaultManager, VaultItem
from .password import PasswordChecker
from .image_processor import ImageProcessor


class Colors:
    """ANSI color codes for terminal UI."""
    RESET = '\033[0m'
    BOLD = '\033[1m'
    DIM = '\033[2m'
    UNDERLINE = '\033[4m'

    BLACK = '\033[30m'
    RED = '\033[31m'
    GREEN = '\033[32m'
    YELLOW = '\033[33m'
    BLUE = '\033[34m'
    MAGENTA = '\033[35m'
    CYAN = '\033[36m'
    WHITE = '\033[37m'

    BG_BLACK = '\033[40m'
    BG_RED = '\033[41m'
    BG_GREEN = '\033[42m'
    BG_BLUE = '\033[44m'

    # Bright variants
    BRIGHT_RED = '\033[91m'
    BRIGHT_GREEN = '\033[92m'
    BRIGHT_YELLOW = '\033[93m'
    BRIGHT_BLUE = '\033[94m'
    BRIGHT_MAGENTA = '\033[95m'
    BRIGHT_CYAN = '\033[96m'
    BRIGHT_WHITE = '\033[97m'


class TUI:
    """PixelVault Terminal User Interface."""

    BANNER = f"""
{Colors.BRIGHT_CYAN}╔══════════════════════════════════════════════════╗
║                                              ║
║   {Colors.BRIGHT_WHITE}🔒 PixelVault{Colors.BRIGHT_CYAN}                              ║
║   {Colors.DIM}Lightweight Local-First Image Encryption Vault{Colors.BRIGHT_CYAN}   ║
║   {Colors.DIM}v1.0.0 | Zero Dependencies | AES-256-GCM{Colors.BRIGHT_CYAN}      ║
║                                              ║
╚══════════════════════════════════════════════════╝{Colors.RESET}
"""

    def __init__(self):
        self.vault: Optional[VaultManager] = None
        self.vault_path: str = ""
        self.password: str = ""
        self.running = True

    def clear(self):
        """Clear terminal screen."""
        os.system('cls' if os.name == 'nt' else 'clear')

    def print_banner(self):
        """Print the application banner."""
        print(self.BANNER)

    def print_header(self, title: str):
        """Print a section header."""
        width = 52
        print(f"\n{Colors.BRIGHT_CYAN}{'─' * width}{Colors.RESET}")
        print(f"{Colors.BRIGHT_CYAN}  {Colors.BRIGHT_WHITE}{title}{Colors.RESET}")
        print(f"{Colors.BRIGHT_CYAN}{'─' * width}{Colors.RESET}")

    def print_success(self, msg: str):
        print(f"{Colors.BRIGHT_GREEN}  ✅ {msg}{Colors.RESET}")

    def print_error(self, msg: str):
        print(f"{Colors.BRIGHT_RED}  ❌ {msg}{Colors.RESET}")

    def print_info(self, msg: str):
        print(f"{Colors.BRIGHT_BLUE}  ℹ️  {msg}{Colors.RESET}")

    def print_warning(self, msg: str):
        print(f"{Colors.BRIGHT_YELLOW}  ⚠️  {msg}{Colors.RESET}")

    def prompt(self, msg: str, password: bool = False) -> str:
        """Prompt user for input."""
        if password:
            return getpass.getpass(f"{Colors.BRIGHT_CYAN}  {msg}{Colors.RESET}")
        return input(f"{Colors.BRIGHT_CYAN}  {msg}{Colors.RESET}").strip()

    def prompt_choice(self, msg: str, choices: List[str]) -> str:
        """Prompt user to choose from options."""
        while True:
            choice = self.prompt(msg).strip().upper()
            if choice in choices:
                return choice
            valid = ', '.join(choices)
            self.print_error(f"Invalid choice. Please enter one of: {valid}")

    def press_enter(self):
        """Wait for user to press Enter."""
        self.prompt("Press Enter to continue...")

    def show_password_strength(self, password: str):
        """Display password strength meter."""
        result = PasswordChecker.evaluate(password)
        score = result['score']

        # Build meter bar
        bar_width = 30
        filled = int(bar_width * score / 100)
        empty = bar_width - filled

        if score >= 80:
            color = Colors.BRIGHT_GREEN
            bar_char = '█'
        elif score >= 60:
            color = Colors.BRIGHT_YELLOW
            bar_char = '█'
        elif score >= 40:
            color = Colors.YELLOW
            bar_char = '▓'
        else:
            color = Colors.BRIGHT_RED
            bar_char = '░'

        bar = f"{color}{bar_char * filled}{Colors.DIM}{'░' * empty}{Colors.RESET}"
        print(f"\n  Password Strength: {bar} {Colors.BOLD}{score}/100{Colors.RESET}")
        print(f"  Level: {color}{result['level']}{Colors.RESET}")

        for fb in result['feedback']:
            print(f"    {fb}")

    def show_item_card(self, item: VaultItem, index: int = 0):
        """Display a vault item as a card."""
        idx = f"{Colors.DIM}[{index}]{Colors.RESET} " if index > 0 else ""
        print(f"  {idx}{Colors.BRIGHT_WHITE}{item.name}{Colors.RESET}")
        print(f"    {Colors.DIM}Format:{Colors.RESET} {item.format}  "
              f"{Colors.DIM}Size:{Colors.RESET} {ImageProcessor.format_size(item.size)}  "
              f"{Colors.DIM}Dims:{Colors.RESET} {item.width}x{item.height}")
        if item.tags:
            tags_str = ' '.join(f"{Colors.BRIGHT_CYAN}[{t}]{Colors.RESET}" for t in item.tags)
            print(f"    Tags: {tags_str}")
        added = time.strftime('%Y-%m-%d %H:%M', time.localtime(item.added_at))
        print(f"    {Colors.DIM}Added: {added}{Colors.RESET}")

    def show_item_list(self, items: List[VaultItem], title: str = "Vault Items"):
        """Display a list of vault items."""
        self.print_header(title)
        if not items:
            self.print_info("No items found.")
            return

        for i, item in enumerate(items, 1):
            self.show_item_card(item, i)
            if i < len(items):
                print()

    def show_stats(self):
        """Display vault statistics."""
        if not self.vault:
            return

        stats = self.vault.get_stats()
        self.print_header("📊 Vault Statistics")
        print(f"  {Colors.BRIGHT_WHITE}Total Items:{Colors.RESET} {stats['total_items']}")
        print(f"  {Colors.BRIGHT_WHITE}Total Size:{Colors.RESET} {stats['total_size_formatted']}")
        if stats['tags']:
            tags_str = ', '.join(f"{Colors.BRIGHT_CYAN}{t}{Colors.RESET}" for t in stats['tags'])
            print(f"  {Colors.BRIGHT_WHITE}Tags:{Colors.RESET} {tags_str}")

    def run_create_vault(self):
        """Create a new vault."""
        self.print_header("🔐 Create New Vault")

        vault_path = self.prompt("Vault directory path: ")
        if not vault_path:
            self.print_error("Path cannot be empty.")
            return

        vault_path = os.path.expanduser(vault_path)
        if os.path.exists(vault_path):
            self.print_error("Directory already exists.")
            return

        while True:
            password = self.prompt("Set master password: ", password=True)
            self.show_password_strength(password)
            if PasswordChecker.evaluate(password)['score'] >= 40:
                break
            if self.prompt_choice("Weak password. Continue anyway? (Y/N): ", ['Y', 'N']) == 'N':
                return

            confirm = self.prompt("Confirm master password: ", password=True)
            if password != confirm:
                self.print_error("Passwords do not match!")
                continue

        self.vault = VaultManager(vault_path)
        if self.vault.create_vault(password):
            self.print_success(f"Vault created at: {vault_path}")
            self.vault_path = vault_path
            self.password = password
        else:
            self.print_error("Failed to create vault.")

    def run_unlock_vault(self):
        """Unlock an existing vault."""
        self.print_header("🔓 Unlock Vault")

        vault_path = self.prompt("Vault directory path: ")
        if not vault_path:
            self.print_error("Path cannot be empty.")
            return

        vault_path = os.path.expanduser(vault_path)
        if not VaultManager.is_vault(vault_path):
            self.print_error("Not a valid PixelVault directory.")
            return

        password = self.prompt("Master password: ", password=True)
        self.vault = VaultManager(vault_path)

        if self.vault.unlock(password):
            self.print_success("Vault unlocked!")
            self.vault_path = vault_path
            self.password = password
        else:
            self.print_error("Wrong password!")
            self.vault = None

    def run_import(self):
        """Import images into vault."""
        if not self.vault:
            self.print_error("No vault unlocked. Please unlock a vault first.")
            return

        self.print_header("📥 Import Images")

        file_path = self.prompt("Image file path (or directory): ")
        if not file_path:
            return

        file_path = os.path.expanduser(file_path)
        tags_input = self.prompt("Tags (comma-separated, optional): ")
        tags = [t.strip() for t in tags_input.split(',') if t.strip()] if tags_input else []

        if os.path.isdir(file_path):
            image_files = []
            for f in os.listdir(file_path):
                full = os.path.join(file_path, f)
                if os.path.isfile(full) and ImageProcessor.is_image_file(full):
                    image_files.append(full)

            if not image_files:
                self.print_error("No supported image files found in directory.")
                return

            self.print_info(f"Found {len(image_files)} image(s). Importing...")
            imported = self.vault.batch_import(image_files, self.password, tags=tags)
            self.print_success(f"Imported {len(imported)}/{len(image_files)} image(s).")
        elif os.path.isfile(file_path):
            if not ImageProcessor.is_image_file(file_path):
                self.print_error("Not a supported image format.")
                return

            item = self.vault.import_image(file_path, self.password, tags=tags)
            if item:
                self.print_success(f"Imported: {item.name}")
            else:
                self.print_error("Failed to import image.")
        else:
            self.print_error("Path not found.")

    def run_export(self):
        """Export images from vault."""
        if not self.vault:
            self.print_error("No vault unlocked.")
            return

        items = list(self.vault.items.values())
        if not items:
            self.print_info("Vault is empty.")
            return

        self.show_item_list(items)
        idx = self.prompt("Item number to export (0 for all): ")
        try:
            idx = int(idx)
        except ValueError:
            self.print_error("Invalid number.")
            return

        output_dir = self.prompt("Export directory: ")
        if not output_dir:
            return
        output_dir = os.path.expanduser(output_dir)

        if idx == 0:
            results = self.vault.batch_export(
                [item.id for item in items], output_dir, self.password)
            success = sum(1 for v in results.values() if v)
            self.print_success(f"Exported {success}/{len(results)} item(s) to {output_dir}")
        elif 1 <= idx <= len(items):
            item = items[idx - 1]
            output_path = os.path.join(output_dir, item.original_name)
            if self.vault.export_image(item.id, output_path, self.password):
                self.print_success(f"Exported to: {output_path}")
            else:
                self.print_error("Export failed (wrong password?).")
        else:
            self.print_error("Invalid item number.")

    def run_list(self):
        """List all items in vault."""
        if not self.vault:
            self.print_error("No vault unlocked.")
            return

        items = list(self.vault.items.values())
        self.show_item_list(items, f"📋 Vault Items ({len(items)})")

    def run_search(self):
        """Search items in vault."""
        if not self.vault:
            self.print_error("No vault unlocked.")
            return

        query = self.prompt("Search query: ")
        if not query:
            return

        results = self.vault.search(query)
        self.show_item_list(results, f"🔍 Search Results ({len(results)})")

    def run_remove(self):
        """Remove items from vault."""
        if not self.vault:
            self.print_error("No vault unlocked.")
            return

        items = list(self.vault.items.values())
        if not items:
            self.print_info("Vault is empty.")
            return

        self.show_item_list(items)
        idx = self.prompt("Item number to remove (0 to cancel): ")
        try:
            idx = int(idx)
        except ValueError:
            self.print_error("Invalid number.")
            return

        if idx == 0:
            return
        elif 1 <= idx <= len(items):
            item = items[idx - 1]
            confirm = self.prompt_choice(
                f"Remove '{item.name}'? (Y/N): ", ['Y', 'N'])
            if confirm == 'Y':
                if self.vault.remove_item(item.id):
                    self.print_success(f"Removed: {item.name}")
                else:
                    self.print_error("Failed to remove item.")
        else:
            self.print_error("Invalid item number.")

    def run_tags(self):
        """Manage item tags."""
        if not self.vault:
            self.print_error("No vault unlocked.")
            return

        items = list(self.vault.items.values())
        if not items:
            self.print_info("Vault is empty.")
            return

        self.show_item_list(items)
        idx = self.prompt("Item number: ")
        try:
            idx = int(idx)
        except ValueError:
            self.print_error("Invalid number.")
            return

        if not (1 <= idx <= len(items)):
            self.print_error("Invalid item number.")
            return

        item = items[idx - 1]
        action = self.prompt_choice("Add/Remove tag? (A/R): ", ['A', 'R'])

        if action == 'A':
            tag = self.prompt("Tag name: ")
            if tag and self.vault.add_tag(item.id, tag):
                self.print_success(f"Tag '{tag}' added.")
            else:
                self.print_error("Failed to add tag.")
        else:
            if not item.tags:
                self.print_info("No tags to remove.")
                return
            print(f"  Current tags: {', '.join(item.tags)}")
            tag = self.prompt("Tag to remove: ")
            if tag and self.vault.remove_tag(item.id, tag):
                self.print_success(f"Tag '{tag}' removed.")
            else:
                self.print_error("Tag not found.")

    def run_change_password(self):
        """Change vault master password."""
        if not self.vault:
            self.print_error("No vault unlocked.")
            return

        self.print_header("🔑 Change Master Password")

        old_pw = self.prompt("Current password: ", password=True)
        if not CryptoEngine.verify_password(old_pw, self.vault._master_hash):
            self.print_error("Wrong current password.")
            return

        new_pw = self.prompt("New password: ", password=True)
        self.show_password_strength(new_pw)

        confirm_pw = self.prompt("Confirm new password: ", password=True)
        if new_pw != confirm_pw:
            self.print_error("Passwords do not match!")
            return

        if self.vault.change_password(old_pw, new_pw):
            self.password = new_pw
            self.print_success("Password changed successfully!")
        else:
            self.print_error("Failed to change password.")

    def show_main_menu(self):
        """Display the main menu."""
        self.print_header("📋 Main Menu")
        print(f"  {Colors.BRIGHT_WHITE}Vault:{Colors.RESET} {self.vault_path or 'Not loaded'}")
        if self.vault:
            print(f"  {Colors.BRIGHT_WHITE}Items:{Colors.RESET} {self.vault.item_count}")
        print()
        print(f"  {Colors.BRIGHT_CYAN}1.{Colors.RESET} 🔓 Unlock Vault")
        print(f"  {Colors.BRIGHT_CYAN}2.{Colors.RESET} 📥 Import Images")
        print(f"  {Colors.BRIGHT_CYAN}3.{Colors.RESET} 📤 Export Images")
        print(f"  {Colors.BRIGHT_CYAN}4.{Colors.RESET} 📋 List Items")
        print(f"  {Colors.BRIGHT_CYAN}5.{Colors.RESET} 🔍 Search")
        print(f"  {Colors.BRIGHT_CYAN}6.{Colors.RESET} 🏷️  Manage Tags")
        print(f"  {Colors.BRIGHT_CYAN}7.{Colors.RESET} 🗑️  Remove Item")
        print(f"  {Colors.BRIGHT_CYAN}8.{Colors.RESET} 📊 Statistics")
        print(f"  {Colors.BRIGHT_CYAN}9.{Colors.RESET} 🔑 Change Password")
        print(f"  {Colors.BRIGHT_CYAN}0.{Colors.RESET} 🚪 Exit")
        print()

    def run(self):
        """Main application loop."""
        self.clear()
        self.print_banner()

        # Check for command line arguments
        if len(sys.argv) > 1:
            cmd = sys.argv[1].lower()
            if cmd == 'create':
                self.run_create_vault()
                if self.vault:
                    self.press_enter()
                    self.run_interactive()
                return
            elif cmd == 'unlock':
                self.run_unlock_vault()
                if self.vault:
                    self.press_enter()
                    self.run_interactive()
                return
            elif cmd == 'import' and len(sys.argv) > 2:
                self._cli_import(sys.argv[2:])
                return
            elif cmd == 'export' and len(sys.argv) > 2:
                self._cli_export(sys.argv[2:])
                return
            elif cmd in ('-h', '--help', 'help'):
                self.show_help()
                return
            elif cmd in ('-v', '--version'):
                print(f"PixelVault v1.0.0")
                return

        # Interactive mode
        self.run_interactive()

    def run_interactive(self):
        """Interactive menu loop."""
        while self.running:
            self.clear()
            self.print_banner()
            self.show_main_menu()

            choice = self.prompt("Choice: ")

            if choice == '1':
                self.run_unlock_vault()
                self.press_enter()
            elif choice == '2':
                self.run_import()
                self.press_enter()
            elif choice == '3':
                self.run_export()
                self.press_enter()
            elif choice == '4':
                self.run_list()
                self.press_enter()
            elif choice == '5':
                self.run_search()
                self.press_enter()
            elif choice == '6':
                self.run_tags()
                self.press_enter()
            elif choice == '7':
                self.run_remove()
                self.press_enter()
            elif choice == '8':
                self.show_stats()
                self.press_enter()
            elif choice == '9':
                self.run_change_password()
                self.press_enter()
            elif choice == '0':
                self.running = False
            else:
                self.print_error("Invalid choice.")
                self.press_enter()

    def _cli_import(self, args):
        """CLI import mode."""
        if len(args) < 2:
            self.print_error("Usage: pixelvault import <vault_path> <file_or_dir> [tags]")
            return

        vault_path = os.path.expanduser(args[0])
        file_path = os.path.expanduser(args[1])
        tags = [t.strip() for t in args[2:]] if len(args) > 2 else []

        if not VaultManager.is_vault(vault_path):
            self.print_error("Not a valid PixelVault.")
            return

        password = self.prompt("Master password: ", password=True)
        vault = VaultManager(vault_path)
        if not vault.unlock(password):
            self.print_error("Wrong password.")
            return

        if os.path.isdir(file_path):
            files = [os.path.join(file_path, f) for f in os.listdir(file_path)
                     if os.path.isfile(os.path.join(file_path, f)) and
                     ImageProcessor.is_image_file(os.path.join(file_path, f))]
            imported = vault.batch_import(files, password, tags=tags)
            self.print_success(f"Imported {len(imported)}/{len(files)} images.")
        elif os.path.isfile(file_path):
            item = vault.import_image(file_path, password, tags=tags)
            if item:
                self.print_success(f"Imported: {item.name}")
            else:
                self.print_error("Import failed.")
        else:
            self.print_error("File not found.")

    def _cli_export(self, args):
        """CLI export mode."""
        if len(args) < 3:
            self.print_error("Usage: pixelvault export <vault_path> <item_id> <output_path>")
            return

        vault_path = os.path.expanduser(args[0])
        item_id = args[1]
        output_path = os.path.expanduser(args[2])

        if not VaultManager.is_vault(vault_path):
            self.print_error("Not a valid PixelVault.")
            return

        password = self.prompt("Master password: ", password=True)
        vault = VaultManager(vault_path)
        if not vault.unlock(password):
            self.print_error("Wrong password.")
            return

        if vault.export_image(item_id, output_path, password):
            self.print_success(f"Exported to: {output_path}")
        else:
            self.print_error("Export failed.")

    @staticmethod
    def show_help():
        """Show help message."""
        print(f"""
{Colors.BRIGHT_CYAN}PixelVault - Lightweight Local-First Image Encryption Vault{Colors.RESET}

{Colors.BRIGHT_WHITE}USAGE:{Colors.RESET}
  pixelvault                  Interactive mode
  pixelvault create           Create a new vault
  pixelvault unlock           Unlock existing vault
  pixelvault import <vault> <file> [tags...]   Import image(s)
  pixelvault export <vault> <id> <output>      Export image
  pixelvault help             Show this help
  pixelvault version          Show version

{Colors.BRIGHT_WHITE}FEATURES:{Colors.RESET}
  🔒 AES-256-GCM encryption (zero external dependencies)
  📋 Smart tag-based organization
  🔍 Fuzzy search across names and tags
  📊 Vault statistics dashboard
  🏷️  Batch import/export operations
  🔑 Master password with strength meter
  🔄 Password change with file re-encryption

{Colors.BRIGHT_WHITE}SUPPORTED FORMATS:{Colors.RESET}
  PNG, JPEG, GIF, BMP, WebP, TIFF, ICO, SVG

{Colors.BRIGHT_WHITE}EXAMPLES:{Colors.RESET}
  pixelvault create
  pixelvault import ~/myvault ~/photos/sensitive.png "private,documents"
  pixelvault export ~/myvault abc123 ~/output/photo.jpg
""")


def main():
    """Entry point."""
    tui = TUI()
    try:
        tui.run()
    except KeyboardInterrupt:
        print(f"\n{Colors.DIM}  Goodbye! 👋{Colors.RESET}")
        sys.exit(0)
    except Exception as e:
        print(f"\n{Colors.BRIGHT_RED}  Error: {e}{Colors.RESET}")
        sys.exit(1)


if __name__ == '__main__':
    main()
