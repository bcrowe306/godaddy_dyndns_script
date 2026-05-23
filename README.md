# GoDaddy Dynamic DNS Update Script

This script updates a GoDaddy DNS A record to your current public IP address.

It is useful for home internet or other dynamic IP connections where your public IP changes and you want a domain or subdomain to keep pointing to the right address.

## What this script does

1. Reads configuration from environment variables (or a .env file).
2. Gets your current public IPv4 address from api.ipify.org.
3. Sends an update request to the GoDaddy API for one A record.

Note: The current implementation always sends an update request when run. It does not compare against the current DNS value first.

## Requirements

- Python 3.9+
- A GoDaddy account with API key and secret
- A domain managed in GoDaddy DNS

## Project files

- main.py: Script entry point
- requirements.txt: Python dependencies

## Setup

1. Clone or download this repository.
2. Create and activate a virtual environment (recommended).
3. Install dependencies.
4. Add environment variables.

### 1) Create and activate virtual environment (recommended)

macOS/Linux:

	python3 -m venv .venv
	source .venv/bin/activate

Windows (PowerShell):

	py -m venv .venv
	.venv\Scripts\Activate.ps1

### 2) Install dependencies

	pip install -r requirements.txt

### 3) Configure environment variables

Create a file named .env in the project root:

	API_KEY=your_godaddy_api_key
	API_SECRET=your_godaddy_api_secret
	DOMAIN=example.com
	RECORD_NAME=@

Environment variable details:

- API_KEY: GoDaddy API key
- API_SECRET: GoDaddy API secret
- DOMAIN: Your root domain (example.com)
- RECORD_NAME: Record to update
  - Use @ for root/apex record (example.com)
  - Use www (or another label) for subdomain (www.example.com)

## How to run

From the project folder:

	python3 main.py

Expected console output includes:

- The current public IP
- The record being updated
- Success or API error details

## Running with cron (automatic updates)

Use cron to run the script on a schedule, for example every 10 minutes.

### 1) Find absolute paths

From your project directory, get absolute paths for Python and the script:

	which python3
	pwd

If using a virtual environment, use the venv Python path, for example:

	/Users/yourname/path/to/project/.venv/bin/python

### 2) Edit crontab

	crontab -e

### 3) Add a cron entry

Example (every 10 minutes):

	*/10 * * * * cd /Users/yourname/path/to/godaddy_dyndns_script && /Users/yourname/path/to/godaddy_dyndns_script/.venv/bin/python main.py >> /Users/yourname/path/to/godaddy_dyndns_script/dyndns.log 2>&1

Alternative using system Python:

	*/10 * * * * cd /Users/yourname/path/to/godaddy_dyndns_script && /usr/bin/python3 main.py >> /Users/yourname/path/to/godaddy_dyndns_script/dyndns.log 2>&1

### 4) Verify cron is installed

List cron jobs:

	crontab -l

Watch log output:

	tail -f /Users/yourname/path/to/godaddy_dyndns_script/dyndns.log

## Cron and .env notes

Cron runs with a minimal environment. This script loads .env from the working directory, so using:

	cd /absolute/path/to/project && python main.py

is important to ensure .env is found.

If you prefer not to use .env, you can define variables directly in the cron line:

	*/10 * * * * API_KEY=... API_SECRET=... DOMAIN=example.com RECORD_NAME=@ /usr/bin/python3 /Users/yourname/path/to/godaddy_dyndns_script/main.py >> /Users/yourname/path/to/godaddy_dyndns_script/dyndns.log 2>&1

## Troubleshooting

- 401 Unauthorized:
  - Check API_KEY and API_SECRET.
  - Confirm your GoDaddy API key has proper access.
- Domain/record update errors:
  - Verify DOMAIN and RECORD_NAME values.
  - Ensure the domain is managed in your GoDaddy account.
- Works manually but not in cron:
  - Use absolute paths in cron.
  - Ensure the cron command starts in the project directory or explicitly sets all env vars.

## Security notes

- Do not commit .env to source control.
- Keep API credentials private.
- Rotate API credentials if they are exposed.
