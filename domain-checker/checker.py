import requests
import json
import argparse
import sys
from colorama import init, Fore, Style

# Initialize colorama for colored output
init(autoreset=True)

def check_domain(domain, proxy):
    """
    Checks if a domain is accessible through a given proxy.
    """
    url = f"http://{domain}" if not domain.startswith("http") else domain
    proxies = {
        "http": proxy,
        "https": proxy,
    }
    try:
        # Use a short timeout to avoid hanging
        response = requests.get(url, proxies=proxies, timeout=10, allow_redirects=True)
        if response.status_code < 400:
            return True, response.status_code
        else:
            return False, response.status_code
    except requests.exceptions.RequestException as e:
        return False, str(e)

def main():
    parser = argparse.ArgumentParser(description="Check domain availability from different countries via proxies.")
    parser.add_argument("domain", help="The domain to check (e.g., google.com)")
    parser.add_argument("--proxies", default="proxies.json", help="Path to proxies JSON file")
    
    args = parser.parse_args()
    domain = args.domain
    proxies_file = args.proxies

    try:
        with open(proxies_file, 'r') as f:
            region_proxies = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError) as e:
        print(f"{Fore.RED}Error loading proxies file: {e}")
        sys.exit(1)

    print(f"\n{Style.BRIGHT}Checking availability for: {Fore.CYAN}{domain}\n")
    print(f"{'Region':<15} | {'Status':<10} | {'Details'}")
    print("-" * 40)

    for region, proxies in region_proxies.items():
        region_accessible = False
        last_error = "No proxies available"
        
        for proxy in proxies:
            success, detail = check_domain(domain, proxy)
            if success:
                region_accessible = True
                last_detail = f"OK (Code: {detail})"
                break
            else:
                last_error = detail
        
        if region_accessible:
            print(f"{region:<15} | {Fore.GREEN}{'Online':<10} | {last_detail}")
        else:
            print(f"{region:<15} | {Fore.RED}{'Offline':<10} | {last_error}")

    print("\n")

if __name__ == "__main__":
    main()
