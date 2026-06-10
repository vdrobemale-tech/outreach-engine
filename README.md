# Cold Outreach Automation Engine

Automated B2B cold outreach pipeline. Give it one domain, it finds lookalike companies, tracks down decision makers, verifies their emails, and sends personalized outreach — fully automated.

    python main.py --domain stripe.com

---

## Pipeline

    [1/4] Ocean.io        →  Find lookalike companies
    [2/4] Prospeo         →  Find CEOs, CTOs, Founders, VPs
    [3/4] EasyReach       →  Resolve & verify work emails
    [4/4] Brevo           →  Send personalized outreach emails

---

## Setup

### 1. Clone and install

    git clone <repo>
    cd outreach-engine
    python -m venv venv

    # Windows:
    venv\Scripts\activate
    # Mac/Linux:
    source venv/bin/activate

    pip install -r requirements.txt

### 2. Configure environment

    cp .env.template .env

Edit .env and fill in all API keys.

Required keys:

Variable            | Purpose
--------------------|------------------------------------------
OCEAN_API_KEY       | Ocean.io — lookalike company search
PROSPEO_API_KEY     | Prospeo — decision maker search
EASYREACH_API_KEY   | EasyReach — email verification
BREVO_API_KEY       | Brevo — email sending
SENDER_NAME         | Your name in outreach emails
SENDER_EMAIL        | Your verified sender address in Brevo

### 3. Customize email template

Edit prompts/email_prompt.txt. Supported placeholders:

Placeholder       | Value
------------------|-------------------------------
{first_name}      | Contact's first name
{company_name}    | Target company name
{sender_name}     | Your name from .env

---

## Usage

    # Full pipeline
    python main.py --domain stripe.com

    # Dry run — skip email sending
    python main.py --domain stripe.com --skip-send

    # Skip API key validation
    python main.py --domain stripe.com --no-validate

---

## Output Files

File                          | Contents
------------------------------|--------------------------------
output/companies.json         | Lookalike companies found
output/contacts.json          | Decision makers found
output/verified_emails.json   | Contacts with verified emails
output/sent_emails.json       | Email send results
logs/app.log                  | Full debug log

---

## Sample Output

    ============================================================
      Cold Outreach Engine — Seed domain: stripe.com
    ============================================================

    [1/4] Finding lookalike companies for: stripe.com
    Found 20 companies → saved to output/companies.json

    [2/4] Finding decision makers for 20 companies...
    Found 80 contacts → saved to output/contacts.json

    [3/4] Resolving verified emails for 80 contacts...
    Verified 60 emails → saved to output/verified_emails.json

    [4/4] Sending outreach to 60 verified contacts...
    Sent 60/60 emails → saved to output/sent_emails.json

    ============================================================
      Pipeline completed successfully in 142.3s
    ============================================================

---

## Run Tests

    pytest tests/ -v

---

## Project Structure

    outreach-engine/
    ├── main.py
    ├── .env.template
    ├── requirements.txt
    ├── README.md
    ├── config/
    │   ├── settings.py
    │   └── constants.py
    ├── services/
    │   ├── ocean_service.py
    │   ├── prospeo_service.py
    │   ├── easyreach_service.py
    │   └── brevo_service.py
    ├── pipeline/
    │   ├── stage1_find_companies.py
    │   ├── stage2_find_contacts.py
    │   ├── stage3_verify_emails.py
    │   └── stage4_send_emails.py
    ├── models/
    │   ├── company.py
    │   ├── contact.py
    │   └── outreach.py
    ├── utils/
    │   ├── logger.py
    │   ├── file_handler.py
    │   ├── validators.py
    │   └── helpers.py
    ├── prompts/
    │   └── email_prompt.txt
    ├── output/
    │   ├── companies.json
    │   ├── contacts.json
    │   ├── verified_emails.json
    │   └── sent_emails.json
    └── logs/
        └── app.log

---

## Error Handling

- Invalid domains caught before pipeline starts
- API failures per company/contact are logged and skipped — pipeline continues
- Rate limits trigger automatic exponential backoff up to 3 retries
- Missing emails → contact skipped in Stage 4
- Email send failures → marked as failed in sent_emails.json

---

## API Docs

Service    | Docs
-----------|----------------------------------
Ocean.io   | https://ocean.io/api
Prospeo    | https://prospeo.io/api
EasyReach  | https://easyreach.io
Brevo      | https://developers.brevo.com
