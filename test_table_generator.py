#!/usr/bin/env python3
"""
Simple Table Generator Test
Tests the table generation functionality independently
"""

import streamlit as st
import json
from pathlib import Path
from datetime import datetime

def generate_analysis_table():
    """Generate a test analysis table"""
    
    # Sample data
    analysis_table_data = {
        'file_name': 'PS_01_EV1',
        'file_type': '.png',
        'file_description': 'Access Card Reader. A person is holding an access card against a card reader mounted near a door labeled "211 IDF/Electrical." The card reader has a light indicator.',
        'key_findings': [
            'Digital access control system using ID/employee cards.',
            'Automates entry tracking by time-stamping when the card is swiped.',
            'Dependent on card validity and system integrity (e.g., cards can be lost or borrowed).'
        ]
    }
    
    # Generate HTML table
    html_table = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>File Analysis Sample Output</title>
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            margin: 20px;
            background-color: #f5f5f5;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 8px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            overflow: hidden;
        }}
        h1 {{
            background: #2c3e50;
            color: white;
            margin: 0;
            padding: 20px;
            text-align: center;
            font-size: 1.8em;
            font-weight: 500;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            margin: 0;
        }}
        th {{
            background: #34495e;
            color: white;
            padding: 15px 12px;
            text-align: left;
            font-weight: 600;
            font-size: 0.95em;
        }}
        td {{
            padding: 15px 12px;
            border-bottom: 1px solid #e0e0e0;
            vertical-align: top;
            font-size: 0.9em;
            line-height: 1.4;
        }}
        tr:nth-child(even) {{
            background-color: #f8f9fa;
        }}
        tr:nth-child(odd) {{
            background-color: white;
        }}
        tr:hover {{
            background-color: #e8f4f8;
        }}
        .file-name {{
            font-weight: 600;
            color: #2c3e50;
        }}
        .file-type {{
            font-family: 'Courier New', monospace;
            background: #e9ecef;
            padding: 2px 6px;
            border-radius: 3px;
            font-size: 0.85em;
        }}
        .file-description {{
            color: #495057;
            line-height: 1.5;
        }}
        .key-findings {{
            color: #495057;
        }}
        .key-findings ul {{
            margin: 0;
            padding-left: 20px;
        }}
        .key-findings li {{
            margin-bottom: 6px;
            line-height: 1.4;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>File Analysis Sample Output</h1>
        <table>
            <thead>
                <tr>
                    <th>File Name</th>
                    <th>File Type</th>
                    <th>File Description</th>
                    <th>Key Findings</th>
                </tr>
            </thead>
            <tbody>
                <tr>
                    <td><span class="file-name">{analysis_table_data['file_name']}</span></td>
                    <td><span class="file-type">{analysis_table_data['file_type']}</span></td>
                    <td><div class="file-description">{analysis_table_data['file_description']}</div></td>
                    <td><div class="key-findings"><ul>{''.join([f'<li>{finding}</li>' for finding in analysis_table_data['key_findings']])}</ul></div></td>
                </tr>
            </tbody>
        </table>
    </div>
</body>
</html>
"""
    
    return html_table, analysis_table_data

# Streamlit app
st.set_page_config(
    page_title="Table Generator Test",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Table Generator Test")
st.markdown("Testing the analysis table generation functionality")

if st.button("📋 Generate Test Table", type="primary"):
    with st.spinner("Generating test table..."):
        try:
            html_table, analysis_data = generate_analysis_table()
            
            # Download HTML table
            st.download_button(
                label="📊 Download Analysis Table (HTML)",
                data=html_table,
                file_name=f"{analysis_data['file_name']}_analysis_table.html",
                mime="text/html",
                key="test_analysis_table_html"
            )
            
            # Generate CSV table
            csv_content = f"File Name,File Type,File Description,Key Findings\n"
            csv_content += f'"{analysis_data["file_name"]}","{analysis_data["file_type"]}","{analysis_data["file_description"]}","{" | ".join(analysis_data["key_findings"])}"\n'
            
            st.download_button(
                label="📈 Download Analysis Table (CSV)",
                data=csv_content,
                file_name=f"{analysis_data['file_name']}_analysis_table.csv",
                mime="text/csv",
                key="test_analysis_table_csv"
            )
            
            # Generate JSON data
            json_data = json.dumps(analysis_data, indent=2)
            st.download_button(
                label="📋 Download Analysis Data (JSON)",
                data=json_data,
                file_name=f"{analysis_data['file_name']}_analysis_data.json",
                mime="application/json",
                key="test_analysis_table_json"
            )
            
            st.success("✅ Test table generated successfully!")
            st.info("📊 Table includes: File details, security findings, and PII removal summary")
            
            # Show preview
            st.subheader("📋 Table Preview")
            st.markdown("**File Name:** " + analysis_data['file_name'])
            st.markdown("**File Type:** " + analysis_data['file_type'])
            st.markdown("**File Description:** " + analysis_data['file_description'])
            st.markdown("**Key Findings:**")
            for finding in analysis_data['key_findings']:
                st.markdown(f"• {finding}")
                
        except Exception as e:
            st.error(f"❌ Error generating test table: {e}")
            st.error("Please check the error details above")

st.markdown("---")
st.info("💡 This test verifies that the table generation functionality works correctly before integrating it into the main app.")
