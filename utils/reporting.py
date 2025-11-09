import pandas as pd
import os

try:
    from reportlab.lib.pagesizes import letter
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib import colors
except ImportError:
    print("ReportLab not available. PDF reporting will be disabled.")


def generate_esg_report(df, company, year, framework):
    """Generate ESG report in PDF format"""

    try:
        # Filter data for the specific company and year
        company_data = df[(df['company_name'] == company) & (df['year'] == year)]

        if company_data.empty:
            raise Exception(f"No data found for {company} in {year}")

        # Create reports directory if it doesn't exist
        os.makedirs('reports', exist_ok=True)
        filename = f"reports/ESG_Report_{company}_{year}_{framework.replace(' ', '_')}.pdf"

        # Create PDF document
        doc = SimpleDocTemplate(filename, pagesize=letter)
        styles = getSampleStyleSheet()
        story = []

        # Title
        title = Paragraph(f"ESG Report - {company} ({year})", styles['Title'])
        story.append(title)
        story.append(Spacer(1, 12))

        # Framework info
        framework_info = Paragraph(f"Reporting Framework: {framework}", styles['Normal'])
        story.append(framework_info)
        story.append(Spacer(1, 12))

        # Key metrics table
        metrics_data = [
            ['Metric', 'Value'],
            ['ESG Score', f"{company_data['esg_score'].mean():.1f}"],
            ['Scope 1 Emissions (tCO2e)', f"{company_data['scope1_emissions_tco2e'].mean():.0f}"],
            ['Renewable Energy %', f"{company_data['renewable_energy_share_pct'].mean() * 100:.1f}%"],
            ['Female Representation', f"{company_data['female_pct'].mean() * 100:.1f}%"],
            ['Board Gender Diversity', f"{company_data['board_gender_diversity_pct'].mean() * 100:.1f}%"]
        ]

        metrics_table = Table(metrics_data)
        metrics_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 14),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))

        story.append(metrics_table)
        story.append(Spacer(1, 12))

        # Build PDF
        doc.build(story)
        return filename

    except Exception as e:
        raise Exception(f"Error generating ESG report: {str(e)}")