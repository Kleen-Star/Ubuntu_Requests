import requests
import os
import hashlib
from urllib.parse import urlparse

def hash_content(content):
    """Generate SHA256 hash for file content."""
    return hashlib.sha256(content).hexdigest()

def main():
    print("Welcome to the Ubuntu Image Fetcher")
    print("A tool for mindfully collecting images from the web\n")
    
    # Get multiple URLs from user
    urls = input("Please enter image URLs (separated by spaces or commas): ")
    urls = [u.strip() for u in urls.replace(",", " ").split() if u.strip()]
    
    # Create directory if it doesn't exist
    os.makedirs("Fetched_Images", exist_ok=True)

    # Track hashes of downloaded images to prevent duplicates
    seen_hashes = set()
    
    for url in urls:
        try:
            print(f"\nFetching: {url}")
            
            # HEAD request first to inspect headers
            head = requests.head(url, allow_redirects=True, timeout=5)
            head.raise_for_status()
            
            content_type = head.headers.get("Content-Type", "")
            if not content_type.startswith("image/"):
                print(f"Skipped (not an image): {content_type}")
                continue
            
            content_length = head.headers.get("Content-Length")
            if content_length and int(content_length) > 10 * 1024 * 1024:  # 10 MB safeguard
                print(f"Skipped (file too large: {content_length} bytes)")
                continue
            
            # GET request to fetch actual image
            response = requests.get(url, timeout=15)
            response.raise_for_status()
            
            # Compute hash to check duplicates
            file_hash = hash_content(response.content)
            if file_hash in seen_hashes:
                print("Duplicate detected. Skipping.")
                continue
            seen_hashes.add(file_hash)
            
            # Extract filename or assign default
            parsed_url = urlparse(url)
            filename = os.path.basename(parsed_url.path)
            if not filename:
                filename = "downloaded_image.jpg"
            
            filepath = os.path.join("Fetched_Images", filename)
            
            # Ensure unique filename if file already exists
            base, ext = os.path.splitext(filepath)
            counter = 1
            while os.path.exists(filepath):
                filepath = f"{base}_{counter}{ext or '.jpg'}"
                counter += 1
            
            # Save the image
            with open(filepath, 'wb') as f:
                f.write(response.content)
            
            print(f"✓ Successfully fetched: {os.path.basename(filepath)}")
            print(f"✓ Image saved to {filepath}")
            print("✓ Connection strengthened. Community enriched.")
        
        except requests.exceptions.RequestException as e:
            print(f"Connection error: {e}")
        except Exception as e:
            print(f"An error occurred: {e}")

if __name__ == "__main__":
    main()
