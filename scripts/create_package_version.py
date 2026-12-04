#!/usr/bin/env python3
import subprocess
import json
import time
import sys
import argparse

def start_package_creation(package, dev_hub, version_name, version_number):
    command = [
        "sf", "package", "version", "create",
        "-c", "-x",
        "-f", "config/project-scratch-def.json",
        "-p", package,
        "-v", dev_hub,
        "-a", version_name,
        "-n", version_number,
        "--json"
    ]
    
    print(f"Starting package creation for {package}...")
    try:
        result = subprocess.run(command, capture_output=True, text=True)
        response = json.loads(result.stdout)
        
        if response.get("status") == 0:
            result_data = response.get("result", {})
            request_id = result_data.get("Id")
            if request_id:
                print(f"✅ Package creation request submitted successfully. Request ID: {request_id}")
                return request_id
            else:
                print("⚠️ Successfully submitted, but no Request ID was found in the response.")
                sys.exit(1)
        else:
            print("❌ Package version creation request failed!")
            print(f"Error: {response.get('message', 'Unknown error')}")
            sys.exit(1)
            
    except json.JSONDecodeError:
        print("\n⚠️ Failed to parse JSON output from Salesforce CLI.")
        print(f"Raw Output: {result.stdout}")
        print(f"Error Output: {result.stderr}")
        sys.exit(1)
    except Exception as e:
        print(f"\n⚠️ An unexpected error occurred: {e}")
        sys.exit(1)

def monitor_package_creation(request_id, dev_hub, wait_minutes):
    command = [
        "sf", "package", "version", "create", "report",
        "-i", request_id,
        "-v", dev_hub,
        "--json"
    ]

    print(f"Monitoring package creation for request: {request_id}")
    
    max_time = 120 * 60  # 2 hours in seconds
    start_time = time.time()
    
    while True:
        elapsed_time = time.time() - start_time
        if elapsed_time > max_time:
            print("\n❌ Timeout: Package version creation exceeded the 2-hour threshold.")
            sys.exit(1)
            
        try:
            # Run the Salesforce CLI command
            result = subprocess.run(command, capture_output=True, text=True)
            
            # Parse JSON output
            response = json.loads(result.stdout)
            
            # sf command results usually return a list under the "result" key for this command
            result_data = response.get("result", [])
            if isinstance(result_data, list) and len(result_data) > 0:
                status_info = result_data[0]
            else:
                status_info = result_data
                
            status = status_info.get("Status", "Unknown")
            
            if status == "Success":
                print("\n✅ Package version creation successful!")
                print(f"Subscriber Package Version Id: {status_info.get('SubscriberPackageVersionId')}")
                break
            elif status == "Error":
                print("\n❌ Package version creation failed!")
                print(f"Error Details: {status_info.get('Error', 'No error details provided')}")
                break
            else:
                print(f"⏳ Current status: {status}. Waiting {wait_minutes} minute(s) before next check...")
                time.sleep(wait_minutes * 60)
                
        except json.JSONDecodeError:
            print("\n⚠️ Failed to parse JSON output from Salesforce CLI.")
            print(f"Raw Output: {result.stdout}")
            print(f"Error Output: {result.stderr}")
            sys.exit(1)
        except Exception as e:
            print(f"\n⚠️ An unexpected error occurred: {e}")
            sys.exit(1)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Create and monitor a Salesforce package version.")
    parser.add_argument("-p", "--package", required=True, help="Package ID or Alias (e.g., 0HoWs000000JOGLKA4 or 'Layout Validation Quality Gate')")
    parser.add_argument("-v", "--dev-hub", required=True, help="Dev Hub Alias (e.g., s23g3)")
    parser.add_argument("-a", "--version-name", required=True, help="Package version name")
    parser.add_argument("-n", "--version-number", required=True, help="Package version number (e.g., 0.1.0.0)")
    parser.add_argument("-w", "--wait", type=int, default=1, help="Wait time in minutes between status checks")
    
    args = parser.parse_args()
    
    request_id = start_package_creation(args.package, args.dev_hub, args.version_name, args.version_number)
    monitor_package_creation(request_id, args.dev_hub, args.wait)