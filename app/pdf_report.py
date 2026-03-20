from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet

def generate_pdf(results, output_path="supplier_report.pdf"):
    doc = SimpleDocTemplate(output_path)
    styles = getSampleStyleSheet()

    elements = []

    # Title
    elements.append(Paragraph("Supplier Risk Report", styles['Title']))

    # Table data
    data = [["Supplier", "Risk Score", "Risk Level", "Flags"]]

    for r in results:
        data.append([
            r["supplier"],
            r["risk_score"],
            r["risk_level"],
            r["flags"]
        ])

    table = Table(data)

    table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.grey),
        ("TEXTCOLOR",(0,0),(-1,0),colors.whitesmoke),
        ("GRID",(0,0),(-1,-1),1,colors.black),
    ]))

    elements.append(table)

    doc.build(elements)

    return output_path
