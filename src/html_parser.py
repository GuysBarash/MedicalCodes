import json
from pathlib import Path
from html import escape
from typing import List, Dict


def generate_html_report(data: dict, output_path: Path) -> None:
    """
    Generate an HTML report from extracted policy data.

    Args:
        data: Dictionary containing policy information and rules
        output_path: Path where the HTML file should be written
    """

    # Extract basic information
    policy_name = escape(data.get("policy_name", "Unknown Policy"))
    policy_number = escape(data.get("policy_number", "N/A"))
    document_name = escape(data.get("document name", "N/A"))
    rules = data.get("rules", [])

    # Classification color mapping
    classification_colors = {
        "Mutual Exclusion": "#3b82f6",
        "Overutilization": "#f59e0b",
        "Service Not Covered": "#ef4444"
    }

    # Build HTML content
    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{policy_name} - Report</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}

        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
            color: #e2e8f0;
            padding: 20px;
            min-height: 100vh;
        }}

        .container {{
            max-width: 1400px;
            margin: 0 auto;
        }}

        .header {{
            background: linear-gradient(135deg, #1e3a8a 0%, #3b82f6 100%);
            border-radius: 12px;
            padding: 30px;
            margin-bottom: 30px;
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3);
        }}

        .header h1 {{
            font-size: 2.5em;
            margin-bottom: 15px;
            color: #fff;
            text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.3);
        }}

        .header-info {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-top: 20px;
        }}

        .info-card {{
            background: rgba(255, 255, 255, 0.1);
            border-radius: 8px;
            padding: 15px;
            backdrop-filter: blur(10px);
        }}

        .info-label {{
            font-size: 0.85em;
            color: #cbd5e1;
            text-transform: uppercase;
            letter-spacing: 1px;
            margin-bottom: 5px;
        }}

        .info-value {{
            font-size: 1.2em;
            color: #fff;
            font-weight: 600;
        }}

        .rules-container {{
            background: rgba(30, 41, 59, 0.6);
            border-radius: 12px;
            padding: 25px;
            backdrop-filter: blur(10px);
        }}

        .rules-header {{
            font-size: 1.8em;
            margin-bottom: 20px;
            color: #60a5fa;
            border-bottom: 2px solid #3b82f6;
            padding-bottom: 10px;
        }}

        .rule {{
            background: rgba(51, 65, 85, 0.8);
            border-radius: 8px;
            margin-bottom: 15px;
            overflow: hidden;
            border: 1px solid rgba(59, 130, 246, 0.3);
            transition: all 0.3s ease;
        }}

        .rule:hover {{
            border-color: #3b82f6;
            box-shadow: 0 5px 15px rgba(59, 130, 246, 0.2);
        }}

        .rule-header {{
            padding: 20px;
            cursor: pointer;
            display: flex;
            justify-content: space-between;
            align-items: center;
            user-select: none;
            transition: background 0.3s ease;
        }}

        .rule-header:hover {{
            background: rgba(71, 85, 105, 0.5);
        }}

        .rule-title {{
            display: flex;
            align-items: center;
            gap: 15px;
            flex: 1;
        }}

        .rule-number {{
            background: #3b82f6;
            color: #fff;
            width: 35px;
            height: 35px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: bold;
            flex-shrink: 0;
        }}

        .rule-name {{
            font-size: 1.2em;
            font-weight: 600;
            color: #e2e8f0;
        }}

        .rule-badges {{
            display: flex;
            gap: 10px;
            align-items: center;
        }}

        .classification-badge {{
            padding: 6px 12px;
            border-radius: 20px;
            font-size: 0.85em;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }}

        .confidence-badge {{
            background: rgba(34, 197, 94, 0.2);
            border: 1px solid #22c55e;
            color: #86efac;
            padding: 6px 12px;
            border-radius: 20px;
            font-size: 0.85em;
            font-weight: 600;
        }}

        .toggle-icon {{
            font-size: 1.5em;
            color: #60a5fa;
            transition: transform 0.3s ease;
        }}

        .toggle-icon.expanded {{
            transform: rotate(180deg);
        }}

        .rule-content {{
            max-height: 0;
            overflow: hidden;
            transition: max-height 0.4s ease;
        }}

        .rule-content.expanded {{
            max-height: 3000px;
        }}

        .rule-body {{
            padding: 25px;
            border-top: 1px solid rgba(59, 130, 246, 0.2);
        }}

        .section {{
            margin-bottom: 25px;
        }}

        .section-title {{
            font-size: 1em;
            color: #60a5fa;
            text-transform: uppercase;
            letter-spacing: 1px;
            margin-bottom: 10px;
            font-weight: 600;
        }}

        .section-content {{
            background: rgba(15, 23, 42, 0.6);
            padding: 15px;
            border-radius: 6px;
            line-height: 1.6;
            color: #cbd5e1;
        }}

        .sql-code {{
            background: #0f172a;
            border: 1px solid #334155;
            border-radius: 6px;
            padding: 15px;
            overflow-x: auto;
            font-family: 'Courier New', monospace;
            font-size: 0.9em;
            line-height: 1.5;
            color: #e2e8f0;
        }}

        .sql-code pre {{
            margin: 0;
            white-space: pre-wrap;
            word-wrap: break-word;
        }}

        .justification {{
            font-style: italic;
            color: #94a3b8;
        }}

        .stats-bar {{
            display: flex;
            gap: 10px;
            margin-bottom: 20px;
            flex-wrap: wrap;
        }}

        .stat-item {{
            background: rgba(59, 130, 246, 0.2);
            border: 1px solid #3b82f6;
            padding: 10px 20px;
            border-radius: 8px;
            flex: 1;
            min-width: 150px;
        }}

        .stat-label {{
            font-size: 0.85em;
            color: #cbd5e1;
        }}

        .stat-value {{
            font-size: 1.5em;
            font-weight: bold;
            color: #60a5fa;
            margin-top: 5px;
        }}

        @media (max-width: 768px) {{
            .header h1 {{
                font-size: 1.8em;
            }}

            .header-info {{
                grid-template-columns: 1fr;
            }}

            .rule-title {{
                flex-direction: column;
                align-items: flex-start;
            }}

            .rule-badges {{
                margin-top: 10px;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>{policy_name}</h1>
            <div class="header-info">
                <div class="info-card">
                    <div class="info-label">Policy Number</div>
                    <div class="info-value">{policy_number}</div>
                </div>
                <div class="info-card">
                    <div class="info-label">Document Name</div>
                    <div class="info-value">{document_name}</div>
                </div>
                <div class="info-card">
                    <div class="info-label">Total Rules</div>
                    <div class="info-value">{len(rules)}</div>
                </div>
                <div class="info-card">
                    <div class="info-label">Avg Confidence</div>
                    <div class="info-value">{sum(r.get('logic_confidence', 0) for r in rules) / len(rules) if rules else 0:.1f}%</div>
                </div>
            </div>
        </div>

        <div class="rules-container">
            <h2 class="rules-header">Policy Rules ({len(rules)})</h2>

            <div class="stats-bar">
"""

    # Calculate statistics
    classification_counts = {}
    for rule in rules:
        classification = rule.get("rule_classification", "Unknown")
        classification_counts[classification] = classification_counts.get(classification, 0) + 1

    for classification, count in classification_counts.items():
        color = classification_colors.get(classification, "#64748b")
        html_content += f"""
                <div class="stat-item">
                    <div class="stat-label">{escape(classification)}</div>
                    <div class="stat-value">{count}</div>
                </div>
"""

    html_content += """
            </div>
"""

    # Generate rules
    for rule in rules:
        rule_number = rule.get("rule_number", "?")
        rule_name = escape(rule.get("rule_name", "Unnamed Rule"))
        description = escape(rule.get("description", "No description available"))
        sql_implementation = rule.get("sql_implementation", "-- No SQL implementation provided")
        # Replace escaped newlines with actual newlines for proper formatting
        sql_implementation = sql_implementation.replace('\\n', '\n')

        logic_confidence = rule.get("logic_confidence", 0)
        confidence_justification = escape(rule.get("confidence_justification", "No justification provided"))
        classification = rule.get("rule_classification", "Unknown")

        classification_color = classification_colors.get(classification, "#64748b")

        html_content += f"""
            <div class="rule">
                <div class="rule-header" onclick="toggleRule(this)">
                    <div class="rule-title">
                        <div class="rule-number">{rule_number}</div>
                        <div class="rule-name">{rule_name}</div>
                    </div>
                    <div class="rule-badges">
                        <span class="classification-badge" style="background: {classification_color}; color: #fff;">
                            {escape(classification)}
                        </span>
                        <span class="confidence-badge">{logic_confidence}%</span>
                        <span class="toggle-icon">▼</span>
                    </div>
                </div>
                <div class="rule-content">
                    <div class="rule-body">
                        <div class="section">
                            <div class="section-title">Description</div>
                            <div class="section-content">{description}</div>
                        </div>

                        <div class="section">
                            <div class="section-title">SQL Implementation</div>
                            <div class="sql-code">
                                <pre>{escape(sql_implementation)}</pre>
                            </div>
                        </div>

                        <div class="section">
                            <div class="section-title">Logic Confidence: {logic_confidence}%</div>
                            <div class="section-content justification">{confidence_justification}</div>
                        </div>
                    </div>
                </div>
            </div>
"""

    html_content += """
        </div>
    </div>

    <script>
        function toggleRule(header) {
            const content = header.nextElementSibling;
            const icon = header.querySelector('.toggle-icon');

            content.classList.toggle('expanded');
            icon.classList.toggle('expanded');
        }
    </script>
</body>
</html>
"""

    # Write to file
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html_content)

    print(f"HTML report generated: {output_path}")


def generate_landing_page(html_reports_dir: Path, output_path: Path) -> None:
    """
    Generate a landing page HTML file that lists and links to all policy reports.

    Args:
        html_reports_dir: Directory containing individual policy HTML reports
        output_path: Path where the landing page HTML should be written
    """

    # Collect all HTML reports
    html_reports = list(html_reports_dir.glob("*_report.html"))

    # Extract policy information from each report's corresponding JSON
    # (assuming JSON files exist in a sibling directory)
    policies = []

    for html_path in sorted(html_reports):
        # Try to find corresponding JSON file to get metadata
        base_name = html_path.stem.replace("_report", "")

        # Try to load from extraction JSON if available
        json_path = html_reports_dir.parent / "llm_extraction" / f"{base_name}_extraction.json"

        policy_info = {
            "base_name": base_name,
            "html_file": html_path.name,
            "policy_name": base_name.upper().replace("_", " "),
            "policy_number": base_name.upper(),
            "rule_count": 0,
            "avg_confidence": 0
        }

        if json_path.exists():
            try:
                with open(json_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    policy_info["policy_name"] = data.get("policy_name", policy_info["policy_name"])
                    policy_info["policy_number"] = data.get("policy_number", policy_info["policy_number"])
                    rules = data.get("rules", [])
                    policy_info["rule_count"] = len(rules)
                    if rules:
                        policy_info["avg_confidence"] = sum(r.get("logic_confidence", 0) for r in rules) / len(rules)
            except Exception as e:
                print(f"Warning: Could not load JSON for {base_name}: {e}")

        policies.append(policy_info)

    # Calculate overall statistics
    total_policies = len(policies)
    total_rules = sum(p["rule_count"] for p in policies)
    overall_avg_confidence = sum(p["avg_confidence"] for p in policies) / total_policies if total_policies > 0 else 0

    # Generate HTML
    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Healthcare Policy Reports - Index</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}

        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
            color: #e2e8f0;
            padding: 20px;
            min-height: 100vh;
        }}

        .container {{
            max-width: 1400px;
            margin: 0 auto;
        }}

        .header {{
            background: linear-gradient(135deg, #1e3a8a 0%, #3b82f6 100%);
            border-radius: 12px;
            padding: 40px;
            margin-bottom: 30px;
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3);
            text-align: center;
        }}

        .header h1 {{
            font-size: 3em;
            margin-bottom: 10px;
            color: #fff;
            text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.3);
        }}

        .header .subtitle {{
            font-size: 1.2em;
            color: #cbd5e1;
            margin-bottom: 30px;
        }}

        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-top: 30px;
        }}

        .stat-card {{
            background: rgba(255, 255, 255, 0.1);
            border-radius: 8px;
            padding: 20px;
            backdrop-filter: blur(10px);
            text-align: center;
        }}

        .stat-value {{
            font-size: 2.5em;
            font-weight: bold;
            color: #60a5fa;
            margin-bottom: 5px;
        }}

        .stat-label {{
            font-size: 0.9em;
            color: #cbd5e1;
            text-transform: uppercase;
            letter-spacing: 1px;
        }}

        .search-container {{
            margin-bottom: 30px;
            background: rgba(30, 41, 59, 0.6);
            padding: 20px;
            border-radius: 12px;
            backdrop-filter: blur(10px);
        }}

        .search-box {{
            width: 100%;
            padding: 15px 20px;
            font-size: 1.1em;
            border: 2px solid #3b82f6;
            border-radius: 8px;
            background: rgba(15, 23, 42, 0.8);
            color: #e2e8f0;
            outline: none;
            transition: all 0.3s ease;
        }}

        .search-box:focus {{
            border-color: #60a5fa;
            box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.2);
        }}

        .search-box::placeholder {{
            color: #64748b;
        }}

        .policies-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
            gap: 20px;
        }}

        .policy-card {{
            background: rgba(51, 65, 85, 0.8);
            border-radius: 12px;
            padding: 25px;
            border: 2px solid rgba(59, 130, 246, 0.3);
            transition: all 0.3s ease;
            cursor: pointer;
            text-decoration: none;
            color: inherit;
            display: block;
        }}

        .policy-card:hover {{
            border-color: #3b82f6;
            box-shadow: 0 8px 25px rgba(59, 130, 246, 0.3);
            transform: translateY(-5px);
            background: rgba(59, 65, 95, 0.9);
        }}

        .policy-number {{
            display: inline-block;
            background: #3b82f6;
            color: #fff;
            padding: 6px 12px;
            border-radius: 6px;
            font-size: 0.85em;
            font-weight: bold;
            margin-bottom: 15px;
        }}

        .policy-name {{
            font-size: 1.3em;
            font-weight: 600;
            color: #e2e8f0;
            margin-bottom: 15px;
            line-height: 1.4;
        }}

        .policy-stats {{
            display: flex;
            gap: 20px;
            margin-top: 15px;
            padding-top: 15px;
            border-top: 1px solid rgba(59, 130, 246, 0.2);
        }}

        .policy-stat {{
            flex: 1;
        }}

        .policy-stat-value {{
            font-size: 1.5em;
            font-weight: bold;
            color: #60a5fa;
        }}

        .policy-stat-label {{
            font-size: 0.8em;
            color: #94a3b8;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }}

        .no-results {{
            text-align: center;
            padding: 60px 20px;
            color: #94a3b8;
            font-size: 1.2em;
        }}

        .footer {{
            text-align: center;
            margin-top: 50px;
            padding: 20px;
            color: #64748b;
            font-size: 0.9em;
        }}

        @media (max-width: 768px) {{
            .header h1 {{
                font-size: 2em;
            }}

            .policies-grid {{
                grid-template-columns: 1fr;
            }}

            .stats-grid {{
                grid-template-columns: 1fr;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>Healthcare Reimbursement Policies</h1>
            <p class="subtitle">Comprehensive Policy Rules & SQL Implementation</p>

            <div class="stats-grid">
                <div class="stat-card">
                    <div class="stat-value">{total_policies}</div>
                    <div class="stat-label">Total Policies</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value">{total_rules}</div>
                    <div class="stat-label">Total Rules</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value">{overall_avg_confidence:.1f}%</div>
                    <div class="stat-label">Avg Confidence</div>
                </div>
            </div>
        </div>

        <div class="search-container">
            <input 
                type="text" 
                class="search-box" 
                id="searchBox" 
                placeholder="Search policies by name or number..."
                onkeyup="filterPolicies()"
            >
        </div>

        <div class="policies-grid" id="policiesGrid">
"""

    # Add policy cards
    for policy in policies:
        policy_name_escaped = escape(policy["policy_name"])
        policy_number_escaped = escape(policy["policy_number"])
        html_file_escaped = escape(policy["html_file"])

        html_content += f"""
            <a href="{html_file_escaped}" class="policy-card" data-policy-name="{policy_name_escaped.lower()}" data-policy-number="{policy_number_escaped.lower()}">
                <div class="policy-number">{policy_number_escaped}</div>
                <div class="policy-name">{policy_name_escaped}</div>
                <div class="policy-stats">
                    <div class="policy-stat">
                        <div class="policy-stat-value">{policy["rule_count"]}</div>
                        <div class="policy-stat-label">Rules</div>
                    </div>
                    <div class="policy-stat">
                        <div class="policy-stat-value">{policy["avg_confidence"]:.0f}%</div>
                        <div class="policy-stat-label">Confidence</div>
                    </div>
                </div>
            </a>
"""

    html_content += """
        </div>

        <div class="no-results" id="noResults" style="display: none;">
            No policies found matching your search.
        </div>

        <div class="footer">
            Generated from healthcare policy documents | All rules include SQL implementation
        </div>
    </div>

    <script>
        function filterPolicies() {
            const searchTerm = document.getElementById('searchBox').value.toLowerCase();
            const cards = document.querySelectorAll('.policy-card');
            const grid = document.getElementById('policiesGrid');
            const noResults = document.getElementById('noResults');
            let visibleCount = 0;

            cards.forEach(card => {
                const policyName = card.getAttribute('data-policy-name');
                const policyNumber = card.getAttribute('data-policy-number');

                if (policyName.includes(searchTerm) || policyNumber.includes(searchTerm)) {
                    card.style.display = 'block';
                    visibleCount++;
                } else {
                    card.style.display = 'none';
                }
            });

            if (visibleCount === 0) {
                grid.style.display = 'none';
                noResults.style.display = 'block';
            } else {
                grid.style.display = 'grid';
                noResults.style.display = 'none';
            }
        }
    </script>
</body>
</html>
"""

    # Write to file
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html_content)

    print(f"Landing page generated: {output_path}")
    print(f"Total policies indexed: {total_policies}")


def generate_standalone_report(html_reports_dir: Path, output_path: Path) -> None:
    """
    Generate a self-contained HTML file with all policy reports embedded.
    The output is a single file that can be shared and viewed anywhere.

    Args:
        html_reports_dir: Directory containing individual policy HTML reports
        output_path: Path where the standalone HTML should be written
    """

    # Collect all JSON extraction files for metadata
    extraction_dir = html_reports_dir.parent / "llm_extraction"
    extraction_files = list(extraction_dir.glob("*_extraction.json"))

    # Load all policy data
    policies = []
    for json_path in sorted(extraction_files):
        try:
            with open(json_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                base_name = json_path.stem.replace("_extraction", "")

                policy_info = {
                    "base_name": base_name,
                    "policy_name": data.get("policy_name", "Unknown Policy"),
                    "policy_number": data.get("policy_number", "N/A"),
                    "document_name": data.get("document name", "N/A"),
                    "rules": data.get("rules", []),
                    "rule_count": len(data.get("rules", [])),
                    "avg_confidence": sum(r.get("logic_confidence", 0) for r in data.get("rules", [])) / len(
                        data.get("rules", [])) if data.get("rules") else 0
                }
                policies.append(policy_info)
        except Exception as e:
            print(f"Warning: Could not load {json_path}: {e}")

    # Calculate overall statistics
    total_policies = len(policies)
    total_rules = sum(p["rule_count"] for p in policies)
    overall_avg_confidence = sum(p["avg_confidence"] for p in policies) / total_policies if total_policies > 0 else 0

    # Classification color mapping
    classification_colors = {
        "Mutual Exclusion": "#3b82f6",
        "Overutilization": "#f59e0b",
        "Service Not Covered": "#ef4444"
    }

    # Generate HTML
    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Healthcare Policy Reports - Complete Index</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}

        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
            color: #e2e8f0;
            padding: 20px;
            min-height: 100vh;
        }}

        .container {{
            max-width: 1400px;
            margin: 0 auto;
        }}

        /* Navigation */
        .nav {{
            background: rgba(30, 41, 59, 0.6);
            border-radius: 12px;
            padding: 20px;
            margin-bottom: 20px;
            backdrop-filter: blur(10px);
            position: sticky;
            top: 20px;
            z-index: 100;
            box-shadow: 0 5px 20px rgba(0, 0, 0, 0.3);
        }}

        .nav-buttons {{
            display: flex;
            gap: 10px;
            flex-wrap: wrap;
        }}

        .nav-button {{
            background: rgba(59, 130, 246, 0.3);
            border: 2px solid #3b82f6;
            color: #e2e8f0;
            padding: 10px 20px;
            border-radius: 8px;
            cursor: pointer;
            transition: all 0.3s ease;
            font-size: 1em;
            font-weight: 600;
        }}

        .nav-button:hover {{
            background: #3b82f6;
            color: #fff;
            transform: translateY(-2px);
        }}

        .nav-button.active {{
            background: #3b82f6;
            color: #fff;
        }}

        /* Header */
        .header {{
            background: linear-gradient(135deg, #1e3a8a 0%, #3b82f6 100%);
            border-radius: 12px;
            padding: 40px;
            margin-bottom: 30px;
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3);
            text-align: center;
        }}

        .header h1 {{
            font-size: 3em;
            margin-bottom: 10px;
            color: #fff;
            text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.3);
        }}

        .header .subtitle {{
            font-size: 1.2em;
            color: #cbd5e1;
            margin-bottom: 30px;
        }}

        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-top: 30px;
        }}

        .stat-card {{
            background: rgba(255, 255, 255, 0.1);
            border-radius: 8px;
            padding: 20px;
            backdrop-filter: blur(10px);
            text-align: center;
        }}

        .stat-value {{
            font-size: 2.5em;
            font-weight: bold;
            color: #60a5fa;
            margin-bottom: 5px;
        }}

        .stat-label {{
            font-size: 0.9em;
            color: #cbd5e1;
            text-transform: uppercase;
            letter-spacing: 1px;
        }}

        /* Search */
        .search-container {{
            margin-bottom: 30px;
            background: rgba(30, 41, 59, 0.6);
            padding: 20px;
            border-radius: 12px;
            backdrop-filter: blur(10px);
        }}

        .search-box {{
            width: 100%;
            padding: 15px 20px;
            font-size: 1.1em;
            border: 2px solid #3b82f6;
            border-radius: 8px;
            background: rgba(15, 23, 42, 0.8);
            color: #e2e8f0;
            outline: none;
            transition: all 0.3s ease;
        }}

        .search-box:focus {{
            border-color: #60a5fa;
            box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.2);
        }}

        .search-box::placeholder {{
            color: #64748b;
        }}

        /* Policy Cards Grid */
        .policies-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
            gap: 20px;
        }}

        .policy-card {{
            background: rgba(51, 65, 85, 0.8);
            border-radius: 12px;
            padding: 25px;
            border: 2px solid rgba(59, 130, 246, 0.3);
            transition: all 0.3s ease;
            cursor: pointer;
        }}

        .policy-card:hover {{
            border-color: #3b82f6;
            box-shadow: 0 8px 25px rgba(59, 130, 246, 0.3);
            transform: translateY(-5px);
            background: rgba(59, 65, 95, 0.9);
        }}

        .policy-number {{
            display: inline-block;
            background: #3b82f6;
            color: #fff;
            padding: 6px 12px;
            border-radius: 6px;
            font-size: 0.85em;
            font-weight: bold;
            margin-bottom: 15px;
        }}

        .policy-name {{
            font-size: 1.3em;
            font-weight: 600;
            color: #e2e8f0;
            margin-bottom: 15px;
            line-height: 1.4;
        }}

        .policy-stats {{
            display: flex;
            gap: 20px;
            margin-top: 15px;
            padding-top: 15px;
            border-top: 1px solid rgba(59, 130, 246, 0.2);
        }}

        .policy-stat {{
            flex: 1;
        }}

        .policy-stat-value {{
            font-size: 1.5em;
            font-weight: bold;
            color: #60a5fa;
        }}

        .policy-stat-label {{
            font-size: 0.8em;
            color: #94a3b8;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }}

        /* Individual Policy View */
        .policy-detail {{
            display: none;
        }}

        .policy-detail.active {{
            display: block;
        }}

        .policy-detail-header {{
            background: linear-gradient(135deg, #1e3a8a 0%, #3b82f6 100%);
            border-radius: 12px;
            padding: 30px;
            margin-bottom: 30px;
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3);
        }}

        .policy-detail-header h1 {{
            font-size: 2.5em;
            margin-bottom: 15px;
            color: #fff;
            text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.3);
        }}

        .header-info {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-top: 20px;
        }}

        .info-card {{
            background: rgba(255, 255, 255, 0.1);
            border-radius: 8px;
            padding: 15px;
            backdrop-filter: blur(10px);
        }}

        .info-label {{
            font-size: 0.85em;
            color: #cbd5e1;
            text-transform: uppercase;
            letter-spacing: 1px;
            margin-bottom: 5px;
        }}

        .info-value {{
            font-size: 1.2em;
            color: #fff;
            font-weight: 600;
        }}

        /* Rules */
        .rules-container {{
            background: rgba(30, 41, 59, 0.6);
            border-radius: 12px;
            padding: 25px;
            backdrop-filter: blur(10px);
        }}

        .rules-header {{
            font-size: 1.8em;
            margin-bottom: 20px;
            color: #60a5fa;
            border-bottom: 2px solid #3b82f6;
            padding-bottom: 10px;
        }}

        .rule {{
            background: rgba(51, 65, 85, 0.8);
            border-radius: 8px;
            margin-bottom: 15px;
            overflow: hidden;
            border: 1px solid rgba(59, 130, 246, 0.3);
            transition: all 0.3s ease;
        }}

        .rule:hover {{
            border-color: #3b82f6;
            box-shadow: 0 5px 15px rgba(59, 130, 246, 0.2);
        }}

        .rule-header {{
            padding: 20px;
            cursor: pointer;
            display: flex;
            justify-content: space-between;
            align-items: center;
            user-select: none;
            transition: background 0.3s ease;
        }}

        .rule-header:hover {{
            background: rgba(71, 85, 105, 0.5);
        }}

        .rule-title {{
            display: flex;
            align-items: center;
            gap: 15px;
            flex: 1;
        }}

        .rule-number {{
            background: #3b82f6;
            color: #fff;
            width: 35px;
            height: 35px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: bold;
            flex-shrink: 0;
        }}

        .rule-name {{
            font-size: 1.2em;
            font-weight: 600;
            color: #e2e8f0;
        }}

        .rule-badges {{
            display: flex;
            gap: 10px;
            align-items: center;
        }}

        .classification-badge {{
            padding: 6px 12px;
            border-radius: 20px;
            font-size: 0.85em;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }}

        .confidence-badge {{
            background: rgba(34, 197, 94, 0.2);
            border: 1px solid #22c55e;
            color: #86efac;
            padding: 6px 12px;
            border-radius: 20px;
            font-size: 0.85em;
            font-weight: 600;
        }}

        .toggle-icon {{
            font-size: 1.5em;
            color: #60a5fa;
            transition: transform 0.3s ease;
        }}

        .toggle-icon.expanded {{
            transform: rotate(180deg);
        }}

        .rule-content {{
            max-height: 0;
            overflow: hidden;
            transition: max-height 0.4s ease;
        }}

        .rule-content.expanded {{
            max-height: 3000px;
        }}

        .rule-body {{
            padding: 25px;
            border-top: 1px solid rgba(59, 130, 246, 0.2);
        }}

        .section {{
            margin-bottom: 25px;
        }}

        .section-title {{
            font-size: 1em;
            color: #60a5fa;
            text-transform: uppercase;
            letter-spacing: 1px;
            margin-bottom: 10px;
            font-weight: 600;
        }}

        .section-content {{
            background: rgba(15, 23, 42, 0.6);
            padding: 15px;
            border-radius: 6px;
            line-height: 1.6;
            color: #cbd5e1;
        }}

        .sql-code {{
            background: #0f172a;
            border: 1px solid #334155;
            border-radius: 6px;
            padding: 15px;
            overflow-x: auto;
            font-family: 'Courier New', monospace;
            font-size: 0.9em;
            line-height: 1.5;
            color: #e2e8f0;
        }}

        .sql-code pre {{
            margin: 0;
            white-space: pre-wrap;
            word-wrap: break-word;
        }}

        .justification {{
            font-style: italic;
            color: #94a3b8;
        }}

        .stats-bar {{
            display: flex;
            gap: 10px;
            margin-bottom: 20px;
            flex-wrap: wrap;
        }}

        .stat-item {{
            background: rgba(59, 130, 246, 0.2);
            border: 1px solid #3b82f6;
            padding: 10px 20px;
            border-radius: 8px;
            flex: 1;
            min-width: 150px;
        }}

        .no-results {{
            text-align: center;
            padding: 60px 20px;
            color: #94a3b8;
            font-size: 1.2em;
        }}

        .view {{
            display: none;
        }}

        .view.active {{
            display: block;
        }}

        .footer {{
            text-align: center;
            margin-top: 50px;
            padding: 20px;
            color: #64748b;
            font-size: 0.9em;
        }}

        @media print {{
            body {{
                background: white;
                color: black;
            }}

            .nav {{
                display: none;
            }}

            .search-container {{
                display: none;
            }}

            .rule-content {{
                max-height: none !important;
            }}
        }}

        @media (max-width: 768px) {{
            .header h1 {{
                font-size: 2em;
            }}

            .policies-grid {{
                grid-template-columns: 1fr;
            }}

            .stats-grid {{
                grid-template-columns: 1fr;
            }}

            .rule-title {{
                flex-direction: column;
                align-items: flex-start;
            }}

            .rule-badges {{
                margin-top: 10px;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="nav">
            <div class="nav-buttons">
                <button class="nav-button active" onclick="showIndex()">📋 All Policies</button>
                <button class="nav-button" onclick="window.print()">🖨️ Print Report</button>
            </div>
        </div>

        <!-- Index View -->
        <div id="indexView" class="view active">
            <div class="header">
                <h1>Healthcare Reimbursement Policies</h1>
                <p class="subtitle">Comprehensive Policy Rules & SQL Implementation</p>

                <div class="stats-grid">
                    <div class="stat-card">
                        <div class="stat-value">{total_policies}</div>
                        <div class="stat-label">Total Policies</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-value">{total_rules}</div>
                        <div class="stat-label">Total Rules</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-value">{overall_avg_confidence:.1f}%</div>
                        <div class="stat-label">Avg Confidence</div>
                    </div>
                </div>
            </div>

            <div class="search-container">
                <input 
                    type="text" 
                    class="search-box" 
                    id="searchBox" 
                    placeholder="Search policies by name or number..."
                    onkeyup="filterPolicies()"
                >
            </div>

            <div class="policies-grid" id="policiesGrid">
"""

    # Add policy cards
    for idx, policy in enumerate(policies):
        policy_name_escaped = escape(policy["policy_name"])
        policy_number_escaped = escape(policy["policy_number"])

        html_content += f"""
                <div class="policy-card" onclick="showPolicy({idx})" data-policy-name="{policy_name_escaped.lower()}" data-policy-number="{policy_number_escaped.lower()}">
                    <div class="policy-number">{policy_number_escaped}</div>
                    <div class="policy-name">{policy_name_escaped}</div>
                    <div class="policy-stats">
                        <div class="policy-stat">
                            <div class="policy-stat-value">{policy["rule_count"]}</div>
                            <div class="policy-stat-label">Rules</div>
                        </div>
                        <div class="policy-stat">
                            <div class="policy-stat-value">{policy["avg_confidence"]:.0f}%</div>
                            <div class="policy-stat-label">Confidence</div>
                        </div>
                    </div>
                </div>
"""

    html_content += """
            </div>

            <div class="no-results" id="noResults" style="display: none;">
                No policies found matching your search.
            </div>
        </div>

        <!-- Individual Policy Views -->
"""

    # Add individual policy details
    for idx, policy in enumerate(policies):
        policy_name = escape(policy["policy_name"])
        policy_number = escape(policy["policy_number"])
        document_name = escape(policy["document_name"])
        rules = policy["rules"]

        # Calculate classification statistics for this policy
        classification_counts = {}
        for rule in rules:
            classification = rule.get("rule_classification", "Unknown")
            classification_counts[classification] = classification_counts.get(classification, 0) + 1

        html_content += f"""
        <div id="policy{idx}" class="view policy-detail">
            <div class="policy-detail-header">
                <h1>{policy_name}</h1>
                <div class="header-info">
                    <div class="info-card">
                        <div class="info-label">Policy Number</div>
                        <div class="info-value">{policy_number}</div>
                    </div>
                    <div class="info-card">
                        <div class="info-label">Document Name</div>
                        <div class="info-value">{document_name}</div>
                    </div>
                    <div class="info-card">
                        <div class="info-label">Total Rules</div>
                        <div class="info-value">{len(rules)}</div>
                    </div>
                    <div class="info-card">
                        <div class="info-label">Avg Confidence</div>
                        <div class="info-value">{policy["avg_confidence"]:.1f}%</div>
                    </div>
                </div>
            </div>

            <div class="rules-container">
                <h2 class="rules-header">Policy Rules ({len(rules)})</h2>

                <div class="stats-bar">
"""

        for classification, count in classification_counts.items():
            color = classification_colors.get(classification, "#64748b")
            html_content += f"""
                    <div class="stat-item">
                        <div class="stat-label">{escape(classification)}</div>
                        <div class="stat-value">{count}</div>
                    </div>
"""

        html_content += """
                </div>
"""

        # Add rules for this policy
        for rule in rules:
            rule_number = rule.get("rule_number", "?")
            rule_name = escape(rule.get("rule_name", "Unnamed Rule"))
            description = escape(rule.get("description", "No description available"))
            sql_implementation = rule.get("sql_implementation", "-- No SQL implementation provided")
            sql_implementation = sql_implementation.replace('\\n', '\n')
            logic_confidence = rule.get("logic_confidence", 0)
            confidence_justification = escape(rule.get("confidence_justification", "No justification provided"))
            classification = rule.get("rule_classification", "Unknown")

            classification_color = classification_colors.get(classification, "#64748b")

            html_content += f"""
                <div class="rule">
                    <div class="rule-header" onclick="toggleRule(this)">
                        <div class="rule-title">
                            <div class="rule-number">{rule_number}</div>
                            <div class="rule-name">{rule_name}</div>
                        </div>
                        <div class="rule-badges">
                            <span class="classification-badge" style="background: {classification_color}; color: #fff;">
                                {escape(classification)}
                            </span>
                            <span class="confidence-badge">{logic_confidence}%</span>
                            <span class="toggle-icon">▼</span>
                        </div>
                    </div>
                    <div class="rule-content">
                        <div class="rule-body">
                            <div class="section">
                                <div class="section-title">Description</div>
                                <div class="section-content">{description}</div>
                            </div>

                            <div class="section">
                                <div class="section-title">SQL Implementation</div>
                                <div class="sql-code">
                                    <pre>{escape(sql_implementation)}</pre>
                                </div>
                            </div>

                            <div class="section">
                                <div class="section-title">Logic Confidence: {logic_confidence}%</div>
                                <div class="section-content justification">{confidence_justification}</div>
                            </div>
                        </div>
                    </div>
                </div>
"""

        html_content += """
            </div>
        </div>
"""

    html_content += """
        <div class="footer">
            Generated from healthcare policy documents | All rules include SQL implementation
        </div>
    </div>

    <script>
        function showIndex() {
            // Hide all views
            document.querySelectorAll('.view').forEach(view => {
                view.classList.remove('active');
            });

            // Show index
            document.getElementById('indexView').classList.add('active');

            // Update nav
            document.querySelectorAll('.nav-button').forEach(btn => {
                btn.classList.remove('active');
            });
            document.querySelector('.nav-button').classList.add('active');

            // Scroll to top
            window.scrollTo(0, 0);
        }

        function showPolicy(index) {
            // Hide all views
            document.querySelectorAll('.view').forEach(view => {
                view.classList.remove('active');
            });

            // Show selected policy
            document.getElementById('policy' + index).classList.add('active');

            // Update nav - remove active from all
            document.querySelectorAll('.nav-button').forEach(btn => {
                btn.classList.remove('active');
            });

            // Scroll to top
            window.scrollTo(0, 0);
        }

        function toggleRule(header) {
            const content = header.nextElementSibling;
            const icon = header.querySelector('.toggle-icon');

            content.classList.toggle('expanded');
            icon.classList.toggle('expanded');
        }

        function filterPolicies() {
            const searchTerm = document.getElementById('searchBox').value.toLowerCase();
            const cards = document.querySelectorAll('.policy-card');
            const grid = document.getElementById('policiesGrid');
            const noResults = document.getElementById('noResults');
            let visibleCount = 0;

            cards.forEach(card => {
                const policyName = card.getAttribute('data-policy-name');
                const policyNumber = card.getAttribute('data-policy-number');

                if (policyName.includes(searchTerm) || policyNumber.includes(searchTerm)) {
                    card.style.display = 'block';
                    visibleCount++;
                } else {
                    card.style.display = 'none';
                }
            });

            if (visibleCount === 0) {
                grid.style.display = 'none';
                noResults.style.display = 'block';
            } else {
                grid.style.display = 'grid';
                noResults.style.display = 'none';
            }
        }
    </script>
</body>
</html>
"""

    # Write to file
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html_content)

    print(f"Standalone report generated: {output_path}")
    print(f"Total policies embedded: {total_policies}")
    print(f"Total rules included: {total_rules}")
    print(f"File size: {output_path.stat().st_size / 1024:.1f} KB")

# Example usage:
if __name__ == "__main__":
    # Example with one of your JSON files
    extraction_path = Path("mrp-001_extraction.json")
    base_name = extraction_path.stem.replace("_extraction", "")
    html_output_path = Path(f"{base_name}_report.html")

    with open(extraction_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    generate_html_report(data, html_output_path)
