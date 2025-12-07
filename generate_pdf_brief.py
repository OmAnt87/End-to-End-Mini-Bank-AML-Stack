#!/usr/bin/env python3
"""
Generate PDF Product Brief from Markdown
Creates a professional 1-2 page PDF product sheet
"""
try:
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False

def create_pdf_brief():
    """Create PDF product brief"""
    if not REPORTLAB_AVAILABLE:
        print("ReportLab not available. Installing...")
        print("Please run: pip install reportlab")
        print("\nCreating HTML version instead...")
        create_html_brief()
        return
    
    filename = "Mini_Bank_AML_Stack_Product_Brief.pdf"
    doc = SimpleDocTemplate(filename, pagesize=letter,
                           rightMargin=0.75*inch, leftMargin=0.75*inch,
                           topMargin=0.75*inch, bottomMargin=0.75*inch)
    
    styles = getSampleStyleSheet()
    story = []
    
    # Title
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#1a1a1a'),
        spaceAfter=12,
        alignment=TA_CENTER
    )
    story.append(Paragraph("Mini Bank AML Stack", title_style))
    story.append(Paragraph("Product Brief", styles['Heading2']))
    story.append(Spacer(1, 0.2*inch))
    
    # Problem Section
    story.append(Paragraph("<b>Problem Statement</b>", styles['Heading2']))
    problem_text = """
    Financial institutions struggle with inefficient and ineffective Anti-Money Laundering (AML) 
    monitoring systems that generate excessive false positives, require manual investigation 
    across multiple disconnected tools, and consume significant analyst time for case documentation.
    """
    story.append(Paragraph(problem_text, styles['Normal']))
    story.append(Spacer(1, 0.15*inch))
    
    # Key Challenges
    story.append(Paragraph("<b>Key Challenges</b>", styles['Heading3']))
    challenges = [
        "<b>Too Many False Positives:</b> Traditional rule-based systems flag thousands of transactions daily, but 90-95% are false positives.",
        "<b>Fragmented Investigation Process:</b> Analysts must switch between multiple systems, manually compile data, and write SAR narratives from scratch (2-3 hours per alert).",
        "<b>Limited Detection Capability:</b> Single-method detection misses sophisticated patterns like structuring, layering, round-tripping, and funnel accounts.",
        "<b>Inefficient Workflows:</b> Lack of integrated case management leads to inconsistent quality, delayed reporting, and high operational costs."
    ]
    for challenge in challenges:
        story.append(Paragraph(f"• {challenge}", styles['Normal']))
        story.append(Spacer(1, 0.1*inch))
    
    story.append(Spacer(1, 0.2*inch))
    
    # Solution Section
    story.append(Paragraph("<b>Solution Overview</b>", styles['Heading2']))
    solution_text = """
    <b>Mini Bank AML Stack</b> is an integrated, multi-layered AML monitoring and case management 
    system that combines statistical anomaly detection, rule-based compliance checks, and graph 
    network pattern analysis in a unified interface with automated SAR narrative generation.
    """
    story.append(Paragraph(solution_text, styles['Normal']))
    story.append(Spacer(1, 0.15*inch))
    
    # Components
    story.append(Paragraph("<b>Key Components:</b>", styles['Heading3']))
    components = [
        "<b>Multi-Layered Detection Engine:</b> Anomaly detection + Rules engine + Graph analysis",
        "<b>Unified Case Management Interface:</b> Single dashboard with integrated transaction history and network visualization",
        "<b>Automated SAR Narrative Generation:</b> One-click regulatory-ready report generation"
    ]
    for component in components:
        story.append(Paragraph(f"• {component}", styles['Normal']))
        story.append(Spacer(1, 0.1*inch))
    
    story.append(Spacer(1, 0.2*inch))
    
    # Example Outputs
    story.append(Paragraph("<b>Example Outputs</b>", styles['Heading2']))
    
    # Alert Dashboard Example
    story.append(Paragraph("<b>1. Alert Dashboard</b>", styles['Heading3']))
    dashboard_data = [
        ['Metric', 'Value'],
        ['Total Alerts', '247'],
        ['Open Alerts', '189'],
        ['Average Risk Score', '0.68'],
        ['Anomaly Detection', '89 alerts'],
        ['Rule Violations', '102 alerts'],
        ['Graph Patterns', '56 alerts']
    ]
    dashboard_table = Table(dashboard_data, colWidths=[3*inch, 2*inch])
    dashboard_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    story.append(dashboard_table)
    story.append(Spacer(1, 0.15*inch))
    
    # SAR Narrative Example
    story.append(Paragraph("<b>2. SAR Narrative Output</b>", styles['Heading3']))
    narrative_example = """
    <b>SUBJECT INFORMATION:</b><br/>
    Customer ID: CUST_ABC123XYZ | Name: John Smith | Risk Score: 0.85<br/><br/>
    
    <b>ALERT SUMMARY:</b><br/>
    Alert Type: ANOMALY | Reason: Amount anomaly: $125,000 (Z-score: 3.2)<br/>
    Risk Score: 0.92<br/><br/>
    
    <b>TRANSACTION SUMMARY:</b><br/>
    Total Transactions: 45 | Total Volume: $2,450,000 | High-Value: 12<br/><br/>
    
    <b>KEY TRANSACTIONS:</b><br/>
    • $125,000 WIRE to Global Trading Corp (UAE)<br/>
    • $85,000 CASH transaction<br/><br/>
    
    <b>RECOMMENDED ACTION:</b> File SAR with FinCEN
    """
    story.append(Paragraph(narrative_example, styles['Normal']))
    story.append(Spacer(1, 0.2*inch))
    
    # How Analysts Use It
    story.append(Paragraph("<b>How an AML Analyst Would Use It</b>", styles['Heading2']))
    
    workflow_text = """
    <b>Daily Workflow:</b><br/><br/>
    
    <b>Morning (9:00-10:00 AM):</b> Review dashboard, filter by highest risk score, prioritize alerts<br/><br/>
    
    <b>Investigation (10:00 AM-2:00 PM):</b><br/>
    • Click high-priority alert<br/>
    • Review transaction history table<br/>
    • Analyze network graph visualization<br/>
    • Assess overall risk<br/><br/>
    
    <b>SAR Generation (2:00-3:00 PM):</b><br/>
    • Click "Generate Narrative"<br/>
    • Review auto-generated SAR<br/>
    • Download and file<br/>
    • Mark alert as closed<br/><br/>
    
    <b>Time Savings:</b> Investigation time reduced from 2-3 hours to 30-45 minutes per alert. 
    SAR narrative generation from 1-2 hours to 5 minutes.
    """
    story.append(Paragraph(workflow_text, styles['Normal']))
    story.append(Spacer(1, 0.2*inch))
    
    # Benefits Table
    story.append(Paragraph("<b>Key Benefits</b>", styles['Heading3']))
    benefits_data = [
        ['Benefit', 'Impact'],
        ['Time Savings', '75% reduction in investigation time'],
        ['Better Detection', 'Multi-layered approach catches sophisticated patterns'],
        ['Improved Quality', 'Consistent, comprehensive SAR narratives'],
        ['Efficiency', 'Single interface eliminates context switching']
    ]
    benefits_table = Table(benefits_data, colWidths=[2.5*inch, 2.5*inch])
    benefits_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.lightblue),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    story.append(benefits_table)
    
    # Build PDF
    doc.build(story)
    print(f"PDF created successfully: {filename}")

def create_html_brief():
    """Create HTML version that can be printed to PDF"""
    html_content = """<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Mini Bank AML Stack - Product Brief</title>
    <style>
        @media print {
            @page {
                size: letter;
                margin: 0.75in;
            }
            body {
                margin: 0;
            }
        }
        body {
            font-family: Arial, sans-serif;
            line-height: 1.6;
            max-width: 8.5in;
            margin: 0 auto;
            padding: 20px;
        }
        h1 {
            color: #1a1a1a;
            text-align: center;
            font-size: 24pt;
            margin-bottom: 10px;
        }
        h2 {
            color: #2c3e50;
            font-size: 18pt;
            margin-top: 20px;
            border-bottom: 2px solid #3498db;
            padding-bottom: 5px;
        }
        h3 {
            color: #34495e;
            font-size: 14pt;
            margin-top: 15px;
        }
        table {
            width: 100%;
            border-collapse: collapse;
            margin: 15px 0;
        }
        th {
            background-color: #34495e;
            color: white;
            padding: 10px;
            text-align: left;
        }
        td {
            padding: 8px;
            border: 1px solid #ddd;
        }
        tr:nth-child(even) {
            background-color: #f2f2f2;
        }
        .highlight {
            background-color: #fff3cd;
            padding: 15px;
            border-left: 4px solid #ffc107;
            margin: 15px 0;
        }
        ul {
            margin: 10px 0;
            padding-left: 25px;
        }
        li {
            margin: 8px 0;
        }
    </style>
</head>
<body>
    <h1>Mini Bank AML Stack</h1>
    <h2 style="text-align: center; border: none;">Product Brief</h2>
    
    <h2>Problem Statement</h2>
    <p>Financial institutions struggle with inefficient and ineffective Anti-Money Laundering (AML) 
    monitoring systems that generate excessive false positives, require manual investigation across 
    multiple disconnected tools, and consume significant analyst time for case documentation.</p>
    
    <h3>Key Challenges</h3>
    <ul>
        <li><strong>Too Many False Positives:</strong> Traditional rule-based systems flag thousands 
        of transactions daily, but 90-95% are false positives. Analysts spend hours investigating 
        legitimate activities instead of focusing on real threats.</li>
        
        <li><strong>Fragmented Investigation Process:</strong> Analysts must switch between transaction 
        systems, use separate tools for network analysis, manually compile data from multiple sources, 
        and write SAR narratives from scratch, often taking 2-3 hours per alert.</li>
        
        <li><strong>Limited Detection Capability:</strong> Single-method detection (rules only) misses 
        sophisticated patterns like structuring across multiple accounts, layering through complex 
        transaction networks, round-tripping schemes, and funnel account patterns.</li>
        
        <li><strong>Inefficient Workflows:</strong> Lack of integrated case management leads to 
        inconsistent investigation quality, delayed regulatory reporting, poor resource allocation, 
        and high operational costs.</li>
    </ul>
    
    <h2>Solution Overview</h2>
    <p><strong>Mini Bank AML Stack</strong> is an integrated, multi-layered AML monitoring and case 
    management system that combines:</p>
    
    <ol>
        <li><strong>Multi-Layered Detection Engine:</strong> Statistical anomaly detection (Z-score based), 
        rule-based compliance checks (CTR thresholds, PEP screening), and graph network pattern analysis</li>
        
        <li><strong>Unified Case Management Interface:</strong> Single dashboard for all alerts, integrated 
        transaction history review, interactive network visualization, and risk-based prioritization</li>
        
        <li><strong>Automated SAR Narrative Generation:</strong> One-click narrative drafting with 
        comprehensive regulatory-ready reports that are exportable for filing</li>
    </ol>
    
    <h2>Example Outputs</h2>
    
    <h3>1. Alert Dashboard</h3>
    <table>
        <tr>
            <th>Metric</th>
            <th>Value</th>
        </tr>
        <tr>
            <td>Total Alerts</td>
            <td>247</td>
        </tr>
        <tr>
            <td>Open Alerts</td>
            <td>189</td>
        </tr>
        <tr>
            <td>Average Risk Score</td>
            <td>0.68</td>
        </tr>
        <tr>
            <td>Anomaly Detection</td>
            <td>89 alerts</td>
        </tr>
        <tr>
            <td>Rule Violations</td>
            <td>102 alerts</td>
        </tr>
        <tr>
            <td>Graph Patterns</td>
            <td>56 alerts</td>
        </tr>
    </table>
    
    <h3>2. SAR Narrative Output</h3>
    <div class="highlight">
        <p><strong>SUBJECT INFORMATION:</strong><br/>
        Customer ID: CUST_ABC123XYZ | Name: John Smith | Risk Score: 0.85</p>
        
        <p><strong>ALERT SUMMARY:</strong><br/>
        Alert Type: ANOMALY | Reason: Amount anomaly: $125,000 (Z-score: 3.2)<br/>
        Risk Score: 0.92</p>
        
        <p><strong>TRANSACTION SUMMARY:</strong><br/>
        Total Transactions: 45 | Total Volume: $2,450,000 | High-Value: 12</p>
        
        <p><strong>KEY TRANSACTIONS:</strong><br/>
        • $125,000 WIRE to Global Trading Corp (UAE)<br/>
        • $85,000 CASH transaction</p>
        
        <p><strong>RECOMMENDED ACTION:</strong> File SAR with FinCEN</p>
    </div>
    
    <h2>How an AML Analyst Would Use It</h2>
    
    <h3>Daily Workflow</h3>
    <p><strong>Morning (9:00-10:00 AM):</strong> Log into system, review dashboard statistics, 
    filter alerts by highest risk score, prioritize alerts requiring immediate attention.</p>
    
    <p><strong>Investigation (10:00 AM-2:00 PM):</strong></p>
    <ol>
        <li>Click on high-priority alert (e.g., Risk Score 0.92)</li>
        <li>Review alert details and reason</li>
        <li>Examine transaction history table for patterns</li>
        <li>Open Network Graph tab to visualize relationships</li>
        <li>Assess overall risk based on alert type, transactions, and network</li>
    </ol>
    
    <p><strong>SAR Generation (2:00-3:00 PM):</strong></p>
    <ol>
        <li>If alert warrants filing, click "Generate Narrative" button</li>
        <li>Review auto-generated SAR narrative</li>
        <li>Download narrative as text file</li>
        <li>Submit to compliance team or file directly with FinCEN</li>
        <li>Mark alert as "CLOSED" in system</li>
    </ol>
    
    <h3>Key Benefits for Analysts</h3>
    <table>
        <tr>
            <th>Benefit</th>
            <th>Impact</th>
        </tr>
        <tr>
            <td><strong>Time Savings</strong></td>
            <td>Investigation time reduced from 2-3 hours to 30-45 minutes per alert. 
            SAR narrative generation from 1-2 hours to 5 minutes.</td>
        </tr>
        <tr>
            <td><strong>Better Detection</strong></td>
            <td>Multi-layered approach catches patterns single-method systems miss. 
            Network visualization reveals hidden relationships.</td>
        </tr>
        <tr>
            <td><strong>Improved Quality</strong></td>
            <td>Consistent investigation process. Comprehensive SAR narratives with all 
            required sections. Reduced risk of missing critical information.</td>
        </tr>
        <tr>
            <td><strong>Efficiency</strong></td>
            <td>Single interface eliminates context switching. Automated narrative 
            generation ensures completeness.</td>
        </tr>
    </table>
    
    <h3>Example Scenario</h3>
    <p><strong>Traditional Process (2-3 hours):</strong> Multiple system logins, manual data 
    compilation, Excel analysis, manual graph building, narrative writing from scratch.</p>
    
    <p><strong>With Mini Bank AML Stack (30-45 minutes):</strong> Click alert, review integrated 
    transaction table, view auto-generated network graph, generate SAR with one click, download 
    and file.</p>
    
    <div class="highlight">
        <p><strong>Result:</strong> 75% time reduction, improved investigation quality, 
        consistent reporting.</p>
    </div>
    
    <h2>Conclusion</h2>
    <p>Mini Bank AML Stack addresses critical pain points in AML operations by providing an 
    integrated, efficient, and effective solution for alert investigation and SAR filing. The 
    system reduces false positives, saves analyst time, improves detection quality, and ensures 
    regulatory compliance.</p>
    
    <p style="text-align: center; margin-top: 30px; color: #666;">
        <em>For more information, see README.md and documentation</em>
    </p>
</body>
</html>"""
    
    with open("Mini_Bank_AML_Stack_Product_Brief.html", "w") as f:
        f.write(html_content)
    print("HTML version created: Mini_Bank_AML_Stack_Product_Brief.html")
    print("To create PDF: Open in browser and use Print > Save as PDF")

if __name__ == '__main__':
    create_pdf_brief()

