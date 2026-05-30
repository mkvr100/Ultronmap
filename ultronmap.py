#!/usr/bin/env python3
import os
import sys
import subprocess
import argparse
import re
import ipaddress
from datetime import datetime
import platform
import time
import random
import threading

# ANSI color codes for glowing green text
class GlowingGreen:
    START = '\033[92m'      # Bright green
    GLOW = '\033[1;92m'     # Bold bright green
    BLINK = '\033[5;92m'    # Blinking green (not supported in all terminals)
    RESET = '\033[0m'       # Reset formatting

    @staticmethod
    def print(text, glow_level=1):
        """Print text in glowing green with different intensity levels"""
        if glow_level == 2:
            prefix = GlowingGreen.BLINK
        elif glow_level == 1:
            prefix = GlowingGreen.GLOW
        else:
            prefix = GlowingGreen.START
        
        print(f"{prefix}{text}{GlowingGreen.RESET}")

    @staticmethod
    def input(prompt, glow_level=0):
        """Get input with a glowing green prompt"""
        if glow_level == 2:
            prefix = GlowingGreen.BLINK
        elif glow_level == 1:
            prefix = GlowingGreen.GLOW
        else:
            prefix = GlowingGreen.START
        
        return input(f"{prefix}{prompt}{GlowingGreen.RESET}")

    @staticmethod
    def clear():
        """Clear the screen based on OS"""
        os.system('cls' if platform.system() == 'Windows' else 'clear')

# Matrix-like effect for animation
def matrix_effect(duration=3):
    """Create a Matrix-like rain effect for a specified duration"""
    width = os.get_terminal_size().columns
    start_time = time.time()
    
    while time.time() - start_time < duration:
        line = ''
        for _ in range(width):
            if random.random() > 0.9:  # 10% chance of character
                char = random.choice("01")
                line += f"{GlowingGreen.GLOW}{char}{GlowingGreen.RESET}"
            else:
                line += " "
        print(line)
        time.sleep(0.05)
    
    GlowingGreen.clear()

# Check if nmap is installed
def check_nmap_installed():
    """Check if nmap is installed on system"""
    try:
        subprocess.run(["nmap", "--version"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        return True
    except FileNotFoundError:
        return False

# Validate IP address or hostname
def validate_target(target):
    """Validate if target is a valid IP, IP range, or hostname"""
    # Check if it's an IP address or CIDR notation
    try:
        ipaddress.ip_network(target, strict=False)
        return True
    except ValueError:
        pass
    
    # Check if it's a range like 192.168.1.1-10
    if re.match(r"^[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}-[0-9]{1,3}$", target):
        return True
    
    # Check if it's a hostname (basic check)
    if re.match(r"^[a-zA-Z0-9][-a-zA-Z0-9\.]*[a-zA-Z0-9]$", target):
        return True
    
    return False

# Execute nmap command
def run_nmap(command):
    """Execute nmap command and display output in glowing green"""
    GlowingGreen.print("\n[+] Executing: " + " ".join(command), 1)
    GlowingGreen.print("[+] Scan started at: " + datetime.now().strftime("%H:%M:%S"), 0)
    
    # Animated "loading" while scanning
    stop_animation = False
    
    def animate():
        animation = "|/-\\"
        idx = 0
        while not stop_animation:
            sys.stdout.write(f"{GlowingGreen.GLOW}[{animation[idx % len(animation)]}] Scanning...{GlowingGreen.RESET}")
            sys.stdout.flush()
            idx += 1
            sys.stdout.write('\r')
            time.sleep(0.1)
    
    # Start animation in a separate thread
    animation_thread = threading.Thread(target=animate)
    animation_thread.daemon = True
    animation_thread.start()
    
    try:
        # Execute the nmap command
        process = subprocess.Popen(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            universal_newlines=True,
            bufsize=1
        )
        
        # Get the output
        output = []
        for line in process.stdout:
            output.append(line.strip())
        
        # Wait for the process to finish
        process.wait()
        stop_animation = True
        animation_thread.join(timeout=1)
        
        # Clear the animation line
        sys.stdout.write('\r' + ' ' * 50 + '\r')
        sys.stdout.flush()
        
        GlowingGreen.print("\n[+] Scan completed at: " + datetime.now().strftime("%H:%M:%S"), 0)
        GlowingGreen.print("\n--- SCAN RESULTS ---", 1)
        
        # Print the output with different glow levels for important information
        for line in output:
            if "PORT" in line or "STATE" in line or "SERVICE" in line:
                GlowingGreen.print(line, 1)
            elif "open" in line:
                GlowingGreen.print(line, 2)
            else:
                GlowingGreen.print(line, 0)
        
        return process.returncode
    except KeyboardInterrupt:
        stop_animation = True
        animation_thread.join(timeout=1)
        GlowingGreen.print("\n[!] Scan interrupted by user", 1)
        return 1
    except Exception as e:
        stop_animation = True
        animation_thread.join(timeout=1)
        GlowingGreen.print(f"\n[!] Error executing nmap: {e}", 1)
        return 1

# Save scan results to file
def save_results(command, output_file):
    """Save nmap scan results to a file"""
    # Add output file option to the command
    if "-oN" not in command and "-oX" not in command and "-oG" not in command and "-oA" not in command:
        command.extend(["-oN", output_file])
    
    return run_nmap(command)

# Scan types
def quick_scan(target, options=None):
    """Perform a quick scan (-T4 -F)"""
    command = ["nmap", "-T4", "-F", target]
    if options:
        command.extend(options)
    return run_nmap(command)

def comprehensive_scan(target, options=None):
    """Perform a comprehensive scan (-sS -sV -sC -A -O)"""
    command = ["sudo", "nmap", "-sS", "-sV", "-sC", "-A", "-O", target]
    if options:
        command.extend(options)
    return run_nmap(command)

def stealth_scan(target, options=None):
    """Perform a stealth SYN scan (-sS -T2)"""
    command = ["sudo", "nmap", "-sS", "-T2", target]
    if options:
        command.extend(options)
    return run_nmap(command)

def udp_scan(target, options=None):
    """Perform a UDP scan (-sU)"""
    command = ["sudo", "nmap", "-sU", target]
    if options:
        command.extend(options)
    return run_nmap(command)

def vulnerability_scan(target, options=None):
    """Perform a vulnerability scan (--script vuln)"""
    command = ["nmap", "--script", "vuln", target]
    if options:
        command.extend(options)
    return run_nmap(command)

def ping_sweep(target, options=None):
    """Perform a ping sweep (-sn)"""
    command = ["nmap", "-sn", target]
    if options:
        command.extend(options)
    return run_nmap(command)

def aggressive_scan(target, options=None):
    """Perform an aggressive scan (-A -T4)"""
    command = ["sudo", "nmap", "-A", "-T4", target]
    if options:
        command.extend(options)
    return run_nmap(command)

def service_detection(target, options=None):
    """Perform service detection (-sV)"""
    command = ["nmap", "-sV", target]
    if options:
        command.extend(options)
    return run_nmap(command)

def os_detection(target, options=None):
    """Perform OS detection (-O)"""
    command = ["sudo", "nmap", "-O", target]
    if options:
        command.extend(options)
    return run_nmap(command)

def script_scan(target, script, options=None):
    """Perform a script scan (--script)"""
    command = ["nmap", "--script", script, target]
    if options:
        command.extend(options)
    return run_nmap(command)

def custom_scan(target, custom_options):
    """Perform a custom scan with user-provided options"""
    command = ["nmap"]
    command.extend(custom_options)
    command.append(target)
    return run_nmap(command)

# CLI menu
def main_menu():
    """Display the main menu"""
    GlowingGreen.clear()
    matrix_effect(1)  # Short matrix effect
    
    GlowingGreen.print("""
    ███╗   ██╗███╗   ███╗ █████╗ ██████╗     ████████╗ ██████╗  ██████╗ ██╗     
    ████╗  ██║████╗ ████║██╔══██╗██╔══██╗    ╚══██╔══╝██╔═══██╗██╔═══██╗██║     
    ██╔██╗ ██║██╔████╔██║███████║██████╔╝       ██║   ██║   ██║██║   ██║██║     
    ██║╚██╗██║██║╚██╔╝██║██╔══██║██╔═══╝        ██║   ██║   ██║██║   ██║██║     
    ██║ ╚████║██║ ╚═╝ ██║██║  ██║██║            ██║   ╚██████╔╝╚██████╔╝███████╗
    ╚═╝  ╚═══╝╚═╝     ╚═╝╚═╝  ╚═╝╚═╝            ╚═╝    ╚═════╝  ╚═════╝ ╚══════╝
    """, 2)
    
    GlowingGreen.print("\n--- NMAP SCAN TOOL ---", 1)
    GlowingGreen.print("1. Quick Scan (Fast scan of common ports)")
    GlowingGreen.print("2. Comprehensive Scan (Detailed scan with service, OS detection)")
    GlowingGreen.print("3. Stealth Scan (SYN scan, more discrete)")
    GlowingGreen.print("4. UDP Scan (Scan UDP ports)")
    GlowingGreen.print("5. Vulnerability Scan (Check for known vulnerabilities)")
    GlowingGreen.print("6. Ping Sweep (Discover hosts on network)")
    GlowingGreen.print("7. Aggressive Scan (Fast, thorough scan)")
    GlowingGreen.print("8. Service Detection Scan (Identify services running)")
    GlowingGreen.print("9. OS Detection Scan (Identify operating systems)")
    GlowingGreen.print("10. Script Scan (Run specific Nmap scripts)")
    GlowingGreen.print("11. Custom Scan (Define your own scan)")
    GlowingGreen.print("12. Exit")
    
    choice = GlowingGreen.input("\nSelect an option (1-12): ", 1)
    return choice

def get_target():
    """Prompt for and validate a target"""
    while True:
        target = GlowingGreen.input("\nEnter target IP, range, or hostname: ", 1)
        if validate_target(target):
            return target
        else:
            GlowingGreen.print("[!] Invalid target. Please use a valid IP, IP range, or hostname.", 1)

def get_additional_options():
    """Prompt for additional nmap options"""
    use_additional = GlowingGreen.input("\nDo you want to specify additional options? (y/n): ", 0).lower()
    if use_additional == 'y':
        options_str = GlowingGreen.input("Enter additional nmap options (e.g., -p 80,443 --reason): ", 0)
        return options_str.split()
    return []

def save_output_prompt():
    """Prompt for saving output to file"""
    save = GlowingGreen.input("\nDo you want to save the scan results to a file? (y/n): ", 0).lower()
    if save == 'y':
        filename = GlowingGreen.input("Enter output filename: ", 0)
        return filename
    return None

def script_scan_menu():
    """Menu for selecting nmap scripts"""
    GlowingGreen.print("\n--- SCRIPT CATEGORIES ---", 1)
    GlowingGreen.print("1. auth (Authentication related scripts)")
    GlowingGreen.print("2. broadcast (Broadcast discovery scripts)")
    GlowingGreen.print("3. default (Default scripts)")
    GlowingGreen.print("4. discovery (Host and service discovery)")
    GlowingGreen.print("5. dos (Denial of Service scripts)")
    GlowingGreen.print("6. exploit (Exploitation scripts)")
    GlowingGreen.print("7. external (External resource scripts)")
    GlowingGreen.print("8. fuzzer (Fuzzing scripts)")
    GlowingGreen.print("9. intrusive (Intrusive scripts)")
    GlowingGreen.print("10. malware (Malware detection scripts)")
    GlowingGreen.print("11. safe (Safe scripts)")
    GlowingGreen.print("12. vuln (Vulnerability detection)")
    GlowingGreen.print("13. all (All scripts)")
    GlowingGreen.print("14. Custom script selector")
    
    choice = GlowingGreen.input("\nSelect a script category (1-14): ", 1)
    
    script_categories = {
        "1": "auth",
        "2": "broadcast",
        "3": "default",
        "4": "discovery",
        "5": "dos",
        "6": "exploit",
        "7": "external",
        "8": "fuzzer",
        "9": "intrusive",
        "10": "malware",
        "11": "safe",
        "12": "vuln",
        "13": "all"
    }
    
    if choice in script_categories:
        return script_categories[choice]
    elif choice == "14":
        return GlowingGreen.input("Enter custom script name or expression: ", 0)
    else:
        GlowingGreen.print("[!] Invalid choice. Using 'default' scripts.", 1)
        return "default"

def parse_cli_args():
    """Parse command line arguments for direct scan execution"""
    parser = argparse.ArgumentParser(description="Python Nmap Tool with Glowing Green Interface")
    parser.add_argument("-t", "--target", help="Target IP, range, or hostname")
    parser.add_argument("-s", "--scan", choices=[
        "quick", "comprehensive", "stealth", "udp", "vuln",
        "ping", "aggressive", "service", "os", "script", "custom"
    ], help="Type of scan to perform")
    parser.add_argument("-o", "--options", help="Additional Nmap options (in quotes)")
    parser.add_argument("--script", help="Script to use with script scan")
    parser.add_argument("-f", "--file", help="Output file to save results")
    
    return parser.parse_args()

def run_cli_scan(args):
    """Run a scan based on command line arguments"""
    if not args.target or not args.scan:
        return False
    
    options = []
    if args.options:
        options = args.options.split()
    
    output_file = args.file
    
    scan_functions = {
        "quick": quick_scan,
        "comprehensive": comprehensive_scan,
        "stealth": stealth_scan,
        "udp": udp_scan,
        "vuln": vulnerability_scan,
        "ping": ping_sweep,
        "aggressive": aggressive_scan,
        "service": service_detection,
        "os": os_detection
    }
    
    if args.scan in scan_functions:
        if output_file:
            command = ["nmap"]
            if args.scan == "quick":
                command.extend(["-T4", "-F"])
            elif args.scan == "comprehensive":
                command = ["sudo", "nmap", "-sS", "-sV", "-sC", "-A", "-O"]
            elif args.scan == "stealth":
                command = ["sudo", "nmap", "-sS", "-T2"]
            elif args.scan == "udp":
                command = ["sudo", "nmap", "-sU"]
            elif args.scan == "vuln":
                command.extend(["--script", "vuln"])
            elif args.scan == "ping":
                command.extend(["-sn"])
            elif args.scan == "aggressive":
                command = ["sudo", "nmap", "-A", "-T4"]
            elif args.scan == "service":
                command.extend(["-sV"])
            elif args.scan == "os":
                command = ["sudo", "nmap", "-O"]
            
            command.extend(options)
            command.append(args.target)
            save_results(command, output_file)
        else:
            scan_functions[args.scan](args.target, options)
    elif args.scan == "script":
        if not args.script:
            GlowingGreen.print("[!] Script scan requires --script argument", 1)
            return False
        if output_file:
            command = ["nmap", "--script", args.script]
            command.extend(options)
            command.append(args.target)
            save_results(command, output_file)
        else:
            script_scan(args.target, args.script, options)
    elif args.scan == "custom":
        if not args.options:
            GlowingGreen.print("[!] Custom scan requires --options argument", 1)
            return False
        if output_file:
            command = ["nmap"]
            command.extend(options)
            command.append(args.target)
            save_results(command, output_file)
        else:
            custom_scan(args.target, options)
    
    return True

def main():
    """Main function"""
    # Check if nmap is installed
    if not check_nmap_installed():
        GlowingGreen.print("[!] Nmap is not installed. Please install it before using this tool.", 2)
        sys.exit(1)
    
    # Check for command line arguments
    args = parse_cli_args()
    if args.target and args.scan:
        run_cli_scan(args)
        sys.exit(0)
    
    # Interactive menu
    while True:
        choice = main_menu()
        
        if choice == "12":
            GlowingGreen.print("\nExiting...", 1)
            matrix_effect(1)  # Short matrix effect on exit
            break
        
        # Get target for all scan types
        target = get_target()
        
        # Get additional options
        additional_options = get_additional_options()
        
        # Check if output should be saved
        output_file = save_output_prompt()
        
        # Perform the selected scan
        if choice == "1":  # Quick Scan
            if output_file:
                command = ["nmap", "-T4", "-F", target]
                command.extend(additional_options)
                save_results(command, output_file)
            else:
                quick_scan(target, additional_options)
        
        elif choice == "2":  # Comprehensive Scan
            if output_file:
                command = ["sudo", "nmap", "-sS", "-sV", "-sC", "-A", "-O", target]
                command.extend(additional_options)
                save_results(command, output_file)
            else:
                comprehensive_scan(target, additional_options)
        
        elif choice == "3":  # Stealth Scan
            if output_file:
                command = ["sudo", "nmap", "-sS", "-T2", target]
                command.extend(additional_options)
                save_results(command, output_file)
            else:
                stealth_scan(target, additional_options)
        
        elif choice == "4":  # UDP Scan
            if output_file:
                command = ["sudo", "nmap", "-sU", target]
                command.extend(additional_options)
                save_results(command, output_file)
            else:
                udp_scan(target, additional_options)
        
        elif choice == "5":  # Vulnerability Scan
            if output_file:
                command = ["nmap", "--script", "vuln", target]
                command.extend(additional_options)
                save_results(command, output_file)
            else:
                vulnerability_scan(target, additional_options)
        
        elif choice == "6":  # Ping Sweep
            if output_file:
                command = ["nmap", "-sn", target]
                command.extend(additional_options)
                save_results(command, output_file)
            else:
                ping_sweep(target, additional_options)
        
        elif choice == "7":  # Aggressive Scan
            if output_file:
                command = ["sudo", "nmap", "-A", "-T4", target]
                command.extend(additional_options)
                save_results(command, output_file)
            else:
                aggressive_scan(target, additional_options)
        
        elif choice == "8":  # Service Detection
            if output_file:
                command = ["nmap", "-sV", target]
                command.extend(additional_options)
                save_results(command, output_file)
            else:
                service_detection(target, additional_options)
        
        elif choice == "9":  # OS Detection
            if output_file:
                command = ["sudo", "nmap", "-O", target]
                command.extend(additional_options)
                save_results(command, output_file)
            else:
                os_detection(target, additional_options)
        
        elif choice == "10":  # Script Scan
            script = script_scan_menu()
            if output_file:
                command = ["nmap", "--script", script, target]
                command.extend(additional_options)
                save_results(command, output_file)
            else:
                script_scan(target, script, additional_options)
        
        elif choice == "11":  # Custom Scan
            if not additional_options:
                GlowingGreen.print("[!] You must specify additional options for a custom scan.", 1)
                additional_options = get_additional_options()
            
            if output_file:
                command = ["nmap"]
                command.extend(additional_options)
                command.append(target)
                save_results(command, output_file)
            else:
                custom_scan(target, additional_options)
        
        # Wait for user input before returning to menu
        GlowingGreen.input("\nPress Enter to continue...", 0)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        GlowingGreen.print("\n\n[!] Program interrupted by user. Exiting...", 1)
        sys.exit(0)
