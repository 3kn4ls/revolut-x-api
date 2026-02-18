#!/usr/bin/env python3
import os
import sys
import base64
import subprocess
import shutil
from pathlib import Path

# ANSI colors for better UX
class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    GREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

def print_header(msg):
    print(f"{Colors.HEADER}{Colors.BOLD}\n=== {msg} ==={Colors.ENDC}")

def print_success(msg):
    print(f"{Colors.GREEN}✔ {msg}{Colors.ENDC}")

def print_info(msg):
    print(f"{Colors.BLUE}ℹ {msg}{Colors.ENDC}")

def print_warning(msg):
    print(f"{Colors.WARNING}⚠ {msg}{Colors.ENDC}")

def print_error(msg):
    print(f"{Colors.FAIL}✖ {msg}{Colors.ENDC}")

def get_input(prompt, default=None):
    if default:
        user_input = input(f"{Colors.BOLD}{prompt} [{default}]: {Colors.ENDC}")
        return user_input.strip() or default
    else:
        while True:
            user_input = input(f"{Colors.BOLD}{prompt}: {Colors.ENDC}")
            if user_input.strip():
                return user_input.strip()

def run_command(command, shell=True, check=True):
    try:
        subprocess.run(command, shell=shell, check=check)
        return True
    except subprocess.CalledProcessError:
        print_error(f"Command failed: {command}")
        return False

def setup_local_env():
    print_header("Setting up Local Development Environment (.env)")
    
    if os.path.exists(".env"):
        overwrite = get_input("A .env file already exists. Overwrite? (y/n)", "n")
        if overwrite.lower() != 'y':
            print_info("Skipping .env generation.")
            return

    api_key = get_input("Enter your Revolut X API Key")
    private_key_path = get_input("Enter path to your private key file", "./private.pem")
    
    if not os.path.exists(private_key_path):
        print_warning(f"Warning: Private key file '{private_key_path}' not found. Make sure to place it there later.")

    env_content = f"""REVOLUT_X_API_KEY={api_key}
REVOLUT_X_PRIVATE_KEY_PATH={private_key_path}
REVOLUT_X_BASE_URL=https://app.revolut.com
LOG_LEVEL=INFO
"""
    
    with open(".env", "w") as f:
        f.write(env_content)
    
    print_success("Generated .env file.")

def setup_k8s():
    print_header("Setting up Kubernetes (k3s) Deployment")
    
    # 1. Credentials
    print_info("We need to generate the k8s Secrets.")
    api_key = get_input("Enter your Revolut X API Key")
    private_key_path = get_input("Enter path to your private key file", "./private.pem")

    if not os.path.exists(private_key_path):
        print_error(f"File '{private_key_path}' does not exist. Cannot generate secrets without the actual file.")
        return

    # Base64 Encode
    api_key_b64 = base64.b64encode(api_key.encode()).decode()
    with open(private_key_path, "rb") as f:
        private_key_b64 = base64.b64encode(f.read()).decode()

    # Write Secret Manifest
    secret_manifest = f"""apiVersion: v1
kind: Secret
metadata:
  name: revolut-x-secrets
  namespace: revolut-x
type: Opaque
data:
  REVOLUT_X_API_KEY: {api_key_b64}
  private.pem: {private_key_b64}
"""
    
    k8s_dir = Path("k8s")
    k8s_dir.mkdir(exist_ok=True)
    secret_path = k8s_dir / "secret.yaml"
    
    with open(secret_path, "w") as f:
        f.write(secret_manifest)
    
    print_success(f"Generated {secret_path} with encoded secrets.")

    # 2. Build Docker Image
    if get_input("Do you want to build the Docker image locally now? (y/n)", "y").lower() == 'y':
        print_info("Building Docker image 'revolut-x-api:latest'...")
        if run_command("docker build -t revolut-x-api:latest ."):
            print_success("Docker image built successfully.")
            
            # Import image into k3s containerd
            if shutil.which("k3s"):
                print_info("Importing image into k3s containerd...")
                
                image_tar = "revolut-x-api.tar"
                try:
                    # Save image to tar
                    run_command(f"docker save -o {image_tar} revolut-x-api:latest", check=True)
                    
                    # Try import
                    import_cmd = ["k3s", "ctr", "images", "import", image_tar]
                    result = subprocess.run(import_cmd, capture_output=True, text=True)
                    
                    if result.returncode == 0:
                        print_success("Image imported into k3s successfully.")
                    else:
                        if "permission denied" in result.stderr:
                            print_warning("Permission denied importing image to k3s. Trying with sudo...")
                            # Try with sudo
                            sudo_cmd = ["sudo", "k3s", "ctr", "images", "import", image_tar]
                            sudo_result = subprocess.run(sudo_cmd, capture_output=True, text=True)
                            
                            if sudo_result.returncode == 0:
                                print_success("Image imported into k3s successfully (via sudo).")
                            else:
                                print_error(f"Failed to import image even with sudo: {sudo_result.stderr.strip()}")
                                print_info(f"Please try running manually: sudo k3s ctr images import {image_tar}")
                        else:
                            print_error(f"Failed to import image into k3s: {result.stderr.strip()}")

                except Exception as e:
                     print_error(f"Error during k3s image import: {e}")
                finally:
                    if os.path.exists(image_tar):
                        os.remove(image_tar)
            else:
                print_warning("k3s command not found. You might need to manually import the image if using a local k3s cluster.")
        else:
            print_error("Docker build failed.")
            return

    # 3. Deploy
    if get_input("Do you want to deploy to the configured k8s cluster now? (kubectl must be configured) (y/n)", "y").lower() == 'y':
        print_info("Applying manifests...")
        
        # Ensure namespace exists
        run_command("kubectl apply -f k8s/namespace.yaml", check=False)
        
        # Apply secrets and config
        run_command(f"kubectl apply -f {secret_path}", check=False)
        run_command("kubectl apply -f k8s/configmap.yaml", check=False)
        
        # Apply app
        run_command("kubectl apply -f k8s/deployment.yaml", check=False)
        run_command("kubectl apply -f k8s/service.yaml", check=False)
        
        print_success("Deployment commands executed.")
        print_info("Check status with: kubectl get pods -n revolut-x")

def main():
    print_header("Revolut X API - Setup Assistant")
    print("1. Setup Local Development (.env)")
    print("2. Setup Kubernetes Deployment (k3s)")
    print("3. Exit")
    
    choice = get_input("Choose an option", "1")
    
    if choice == "1":
        setup_local_env()
    elif choice == "2":
        setup_k8s()
    elif choice == "3":
        sys.exit(0)
    else:
        print_error("Invalid choice.")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nExiting...")
        sys.exit(0)
