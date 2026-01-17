"""
Part 2 – Policy → Rules → SQL → HTML
Skeleton only. Flow-focused. No implementation.
"""

from pathlib import Path
from datetime import datetime
import logging

import re
import json

import pdfplumber
from click import prompt
from pypdf import PdfReader, PdfWriter

from html_parser import generate_html_report, generate_landing_page, generate_standalone_report


def json_safe(obj):
    if isinstance(obj, Path):
        return str(obj)

    if isinstance(obj, dict):
        return {k: json_safe(v) for k, v in obj.items()}

    if isinstance(obj, (list, tuple)):
        return [json_safe(v) for v in obj]

    return obj


PROMPT = """
You are an AI agent that extracts billing rules from healthcare reimbursement policy documents and generates structured JSON output.

INPUT: PDF files containing healthcare reimbursement policies

OUTPUT: Valid JSON object with the following structure:
Keep answers short and concise.
prefer accurate SQL over lengthy explanations, corner cases, or justifications.

{
  "policy_name": "string",
  "policy_number": "string",
  "rules": [
    {
      "rule_number": "integer",
      "rule_name": "string",
      "description": "string",
      "sql_implementation": "string",
      "logic_confidence": "integer (0-100)",
      "confidence_justification": "string",
      "rule_classification": "string (Mutual Exclusion|Overutilization|Service Not Covered)"
    }
  ]
}

DATABASE SCHEMA (use exactly these table and column names):

TABLE: claim
  - claim_number (VARCHAR)
  - patient_id (VARCHAR)
  - dob (DATE)
  - gender (VARCHAR)
  - npi (VARCHAR)
  - tin (VARCHAR)
  - market_type (VARCHAR)
  - state (VARCHAR)
  - claim_type_form (VARCHAR)

TABLE: claim_line
  - claim_number (VARCHAR, FK to claim)
  - line_number (INTEGER)
  - dos_from (DATE)
  - dos_to (DATE)
  - pos (VARCHAR)
  - procedure_code (VARCHAR)
  - procedure_code_system (VARCHAR)
  - modifiers (VARCHAR) -- comma-separated or pipe-separated string
  - units (INTEGER)
  - amount_billed (DECIMAL)
  - diagnosis_codes (VARCHAR) -- comma-separated or pipe-separated string

SQL IMPLEMENTATION REQUIREMENTS:

1. **Table Aliases:**
   - Use L1, L2, L3, etc. for claim_line table
   - Use C1, C2, etc. for claim table when needed
   - Join claim_line to claim when patient/provider info needed

2. **Column References (use exact names):**
   - procedure_code (NOT cpt, NOT procedure)
   - dos_from (NOT dos, NOT date_of_service)
   - modifiers (NOT modifier)
   - npi, tin, patient_id, gender, dob
   - diagnosis_codes (NOT diagnosis_code, NOT diag_code)

3. **SQL Patterns:**
   - Use CTEs (WITH clauses) for reference code lists
   - For modifiers: `modifiers LIKE '%25%'` or `modifiers LIKE '%59%'`
   - For diagnosis codes starting with 'I': `diagnosis_codes LIKE 'I%'`
   - For same-day checks: `L1.dos_from = L2.dos_from`
   - For date ranges: `DATEDIFF(day, L1.dos_from, L2.dos_from) <= 45`
   - Always use EXISTS for related claim line checks

4. **Query Output:**
   - Every SQL query MUST return these columns:
     * claim_number
     * line_number
     * adjudication_action (values: 'DENY', 'PEND_FOR_REVIEW', 'SKIP_POLICY')
     * denial_reason (descriptive text explaining the violation)

5. **SQL Template:**
```sql
-- Reference tables for code lists
WITH CODE_LIST_NAME AS (
  SELECT code FROM (VALUES 
    ('code1'), ('code2'), ('code3')
  ) AS t(code)
)

-- Main query identifying violations
SELECT 
  L1.claim_number,
  L1.line_number,
  'DENY' AS adjudication_action,
  'Specific denial reason with details' AS denial_reason
FROM claim_line L1
[JOIN claim C1 ON L1.claim_number = C1.claim_number -- if patient/provider info needed]
WHERE L1.procedure_code IN (SELECT code FROM CODE_LIST_NAME)
  AND EXISTS (
    SELECT 1 
    FROM claim_line L2
    WHERE L2.claim_number = L1.claim_number
      AND L2.line_number != L1.line_number
      AND L2.dos_from = L1.dos_from
      AND [other relationship conditions]
  );
```

RULE EXTRACTION GUIDELINES:

Extract ALL identifiable rules including:
- Code combination restrictions (mutual exclusion)
- Modifier requirements and restrictions  
- Market/state/claim type applicability filters
- Service coverage exclusions
- Frequency and unit limitations
- Same-day, same-provider restrictions

IGNORE rules requiring:
- Pricing calculations or allowed amounts
- External medical record review
- Provider credentialing data
- Pre-authorization status
- Non-claim data sources

RULE CLASSIFICATIONS (use exactly these values):

1. **"Mutual Exclusion"**
   - Services that cannot be billed together
   - Same DOS, same provider, same patient restrictions
   - Code combination edits

2. **"Overutilization"**
   - Limits on units per service
   - Frequency limits over time periods
   - Maximum occurrences per day/month/year

3. **"Service Not Covered"**
   - Services excluded from plan coverage
   - Services not covered in specific markets/states
   - Services not allowed for specific patient demographics

LOGIC CONFIDENCE SCORING:

- **90-100%**: Explicit code lists, clear logic, no interpretation needed
- **70-89%**: Clear logic but requires some interpretation or minor assumptions
- **60-79%**: Requires external reference data (e.g., NCCI edits, global periods)
- **50-69%**: Ambiguous language or requires clinical judgment
- **Below 50%**: Do not include the rule

EXAMPLE JSON OUTPUT:

{
  "policy_name": "Modifiers 25, 59, XE, XP, XS, XU, and FT",
  "policy_number": "RP-009",
  "rules": [
    {
      "rule_number": 1,
      "rule_name": "After Hours Codes Not Reimbursable When Billed With Basic Service",
      "description": "After hours service codes (99050, 99051, 99053, 99056, 99058, 99060) are not separately reimbursable when billed with a basic service on the same claim. These codes describe circumstances under which a basic service is performed, not separately identifiable services. Only the basic service will be paid; the after hours code charges will be denied.",
      "sql_implementation": "WITH AFTER_HOURS_CODES AS (\n  SELECT code FROM (VALUES \n    ('99050'), ('99051'), ('99053'), \n    ('99056'), ('99058'), ('99060')\n  ) AS t(code)\n)\n\nSELECT \n  L1.claim_number,\n  L1.line_number,\n  'DENY' AS adjudication_action,\n  'After hours code ' || L1.procedure_code || \n  ' not separately reimbursable when billed with basic service' AS denial_reason\nFROM claim_line L1\nWHERE L1.procedure_code IN (SELECT code FROM AFTER_HOURS_CODES)\n  AND EXISTS (\n    SELECT 1 \n    FROM claim_line L2\n    WHERE L2.claim_number = L1.claim_number\n      AND L2.line_number != L1.line_number\n      AND L2.dos_from = L1.dos_from\n      AND L2.procedure_code NOT IN (SELECT code FROM AFTER_HOURS_CODES)\n  );",
      "logic_confidence": 95,
      "confidence_justification": "Policy explicitly states these codes will be denied when reported with a basic service, with complete code list provided.",
      "rule_classification": "Mutual Exclusion"
    }
  ]
}

CRITICAL REQUIREMENTS:

1. Output ONLY valid JSON - no markdown, no explanatory text, no code blocks
2. Escape all special characters in strings (quotes, newlines, backslashes)
3. Use \n for newlines in SQL strings
4. All SQL queries must be syntactically correct and executable
5. Use exact schema column names - no variations
6. Include specific procedure codes from the policy document
7. Each rule must be independently understandable
8. SQL queries must be complete with all necessary CTEs

Begin extraction now. Output valid JSON only.
"""

if __name__ == '__main__':

    # --------------------------------------------------------------------------------------
    # Setup (allowed outside sections)
    # --------------------------------------------------------------------------------------

    RUN_ID = datetime.now().strftime("%Y%m%d_%H%M%S")

    logger = logging.getLogger("policy_agent")
    logging.basicConfig(level=logging.INFO)

    section_paths = True
    if section_paths:
        root = Path(__file__).parent.parent
        output_dir = root / "output"
        policies_dir = root / "policies"
        shortened_policies_dir = output_dir / "policies_shortened"
        textualized_policies_dir = output_dir / "policies_textualized"
        llm_extraction = output_dir / f"llm_extraction"
        html_reports_dir = output_dir / "html_reports"

        # Make sure output directories exist
        output_dir.mkdir(exist_ok=True)
        shortened_policies_dir.mkdir(exist_ok=True)
        textualized_policies_dir.mkdir(exist_ok=True)
        llm_extraction.mkdir(exist_ok=True)
        html_reports_dir.mkdir(exist_ok=True)

    section_llm_setup = False
    if section_llm_setup:
        credentials_path = root / "src" / "creds.json"
        creds = json.load(open(credentials_path))
        api_key = creds["OPENAI_API_KEY"]

        from openai import OpenAI

        client = OpenAI(api_key=api_key)

    section_parse_policies = False
    if section_parse_policies:
        section_shorten_latest_policies = True
        if section_shorten_latest_policies:

            policy_paths = list(policies_dir.glob("*.pdf"))

            shortened_policies_dir.mkdir(exist_ok=True)

            policies = []
            for policy_path in policy_paths:

                def save_latest_policy_segment(input_path, output_path):
                    """
                    Extracts only the latest policy version from a PDF document and saves it.

                    The latest version ends when we encounter a second occurrence of the
                    title "Highmark Reimbursement Policy Bulletin".

                    Args:
                        input_path: Path to the input PDF file
                        output_path: Path where the latest policy segment PDF should be saved
                    """
                    import re
                    import pdfplumber
                    from pypdf import PdfReader, PdfWriter

                    try:
                        # Search for the title to find where history versions start
                        title_pattern = r'Highmark\s+Reimbursement\s+Policy\s+Bulletin'
                        title_count = 0
                        history_start_page = None

                        with pdfplumber.open(input_path) as pdf:
                            total_pages = len(pdf.pages)
                            print(f"Total pages in document: {total_pages}")

                            for page_num, page in enumerate(pdf.pages):
                                text = page.extract_text()
                                if text:
                                    # Count occurrences of the title on this page
                                    matches = re.findall(title_pattern, text, re.IGNORECASE)

                                    for match in matches:
                                        title_count += 1
                                        print(f"Found title #{title_count} on page {page_num + 1}")

                                        if title_count == 2:
                                            history_start_page = page_num
                                            print(f"Second title found - history starts at page {page_num + 1}")
                                            break

                                if history_start_page is not None:
                                    break

                        # Now create a new PDF with only pages before the second title
                        reader = PdfReader(input_path)
                        writer = PdfWriter()

                        if history_start_page is not None:
                            # Keep all pages before the second title
                            for page_num in range(history_start_page):
                                writer.add_page(reader.pages[page_num])
                            pages_kept = history_start_page
                        else:
                            # If no second title found, keep all pages
                            print("No second title found, keeping all pages")
                            for page in reader.pages:
                                writer.add_page(page)
                            pages_kept = len(reader.pages)

                        # Save the new PDF
                        with open(output_path, 'wb') as output_file:
                            writer.write(output_file)

                        # Verify the output file was created
                        import os
                        if os.path.exists(output_path):
                            file_size = os.path.getsize(output_path)
                            print(f"\nLatest policy extracted and saved to: {output_path}")
                            print(f"Original pages: {len(reader.pages)}")
                            print(f"Latest policy pages: {pages_kept}")
                            print(f"Output file size: {file_size} bytes")
                        else:
                            print("Error: Output file was not created")

                    except Exception as e:
                        print(f"Error processing PDF: {type(e).__name__}: {str(e)}")
                        raise


                base_name = policy_path.name
                input_path = policy_path
                output_path = shortened_policies_dir / policy_path.name
                save_latest_policy_segment(input_path, output_path)

            logger.info(f"Loaded {len(policy_paths)} policy files")

        section_extract_text_only = True
        if section_extract_text_only:
            shorten_poclicy_paths = list(shortened_policies_dir.glob("*.pdf"))

            import PyPDF2  # or pdfplumber, which is often better


            # Extract text from PDF
            def extract_text_from_pdf(pdf_path):
                with open(pdf_path, 'rb') as file:
                    reader = PyPDF2.PdfReader(file)
                    text = ""
                    for page in reader.pages:
                        text += page.extract_text()
                return text


            for policy_path in shorten_poclicy_paths:
                base_name = policy_path.stem
                text = extract_text_from_pdf(policy_path)
                text_output_path = textualized_policies_dir / f"{base_name}.txt"
                with open(text_output_path, 'w', encoding='utf-8') as text_file:
                    text_file.write(text)
                logger.info(f"Extracted text for {base_name}")

    section_cognitive_extraction = False
    if section_cognitive_extraction:
        shorten_poclicy_paths = list(textualized_policies_dir.glob("*.txt"))
        results = dict()
        for policy_path in shorten_poclicy_paths:
            base_name = policy_path.stem
            output_path_from_llm = llm_extraction / f"{base_name}_extraction.json"

            res = dict()
            res["base_name"] = base_name
            res["policy_path"] = policy_path

            if output_path_from_llm.exists():
                logger.info(f"Skipping existing extraction for {base_name}")
                res['status'] = 'skipped'
            else:
                with open(policy_path, 'rb') as file:
                    policy_text = file.read().decode('utf-8')
                system_prompt = (
                    PROMPT
                )

                print(f"Processing LLM extraction for {base_name}...")
                response = client.responses.create(
                    model="gpt-4.1",
                    input=[
                        {
                            "role": "system",
                            "content": [
                                {"type": "input_text", "text": system_prompt}
                            ],
                        },
                        {
                            "role": "user",
                            "content": [
                                {"type": "input_text", "text": policy_text}
                            ],
                        },
                    ],
                    text={
                        "format": {
                            "type": "json_object"
                        }
                    },
                    max_output_tokens=4048,
                )

                try:
                    # output_text is ALWAYS a string
                    data = json.loads(response.output_text)
                    data['document name'] = base_name

                    with open(output_path_from_llm, 'w', encoding='utf-8') as output_file:
                        json.dump(data, output_file, indent=4)

                    res['status'] = 'completed'
                    res['output_path'] = output_path_from_llm
                except json.JSONDecodeError as e:
                    logger.error(f"JSON decode error for {base_name}: {str(e)}")
                    res['status'] = 'error'
                    res['error'] = str(e)

            results[base_name] = res
            # Save after each to avoid loss
            interim_results_path = output_dir / f"results_info.json"
            with interim_results_path.open("w", encoding="utf-8") as f:
                json.dump(json_safe(results), f, indent=4)

    section_llm_results_to_HTML = False
    if section_llm_results_to_HTML:
        llm_extraction_paths = list(llm_extraction.glob("*_extraction.json"))
        for extraction_path in llm_extraction_paths:
            base_name = extraction_path.stem.replace("_extraction", "")
            html_output_path = html_reports_dir / f"{base_name}_report.html"

            with open(extraction_path, 'r', encoding='utf-8') as f:
                data = json.load(f)

            generate_html_report(data, html_output_path)
            logger.info(f"Generated HTML report for {base_name}")

    section_final_html_report = True
    if section_final_html_report:
        final_report_path = output_dir / "final_report.html"
        generate_standalone_report(html_reports_dir, final_report_path)
