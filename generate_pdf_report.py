"""
PDF Report Generator for Business Age Detection Results

Creates a professional, well-designed PDF report from the leads CSV.

Requirements:
    pip install reportlab

Usage:
    python generate_pdf_report.py leads.csv -o report.pdf
"""

import csv
import argparse
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.platypus import Image as RLImage
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT


class PDFReportGenerator:
    """Generate professional PDF reports from leads CSV."""
    
    def __init__(self, csv_file, output_pdf):
        """
        Initialize PDF generator.
        
        Args:
            csv_file: Input CSV file with leads
            output_pdf: Output PDF filename
        """
        self.csv_file = csv_file
        self.output_pdf = output_pdf
        self.leads = []
        self.summary_stats = {}
    
    def load_data(self):
        """Load data from CSV file."""
        print(f"Loading data from {self.csv_file}...")
        
        with open(self.csv_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            self.leads = list(reader)
        
        print(f"✅ Loaded {len(self.leads)} leads")
        
        # Calculate summary statistics
        self._calculate_stats()
    
    def _calculate_stats(self):
        """Calculate summary statistics."""
        if not self.leads:
            return
        
        # Count by priority
        priority_counts = {'PRIORITY_HIGH': 0, 'PRIORITY_MEDIUM': 0, 'PRIORITY_LOW': 0}
        confidence_counts = {'HIGH': 0, 'MEDIUM': 0, 'LOW': 0, 'NONE': 0}
        
        total_score = 0
        score_count = 0
        
        for lead in self.leads:
            # Priority
            priority = lead.get('priorityFlag', '')
            if priority in priority_counts:
                priority_counts[priority] += 1
            
            # Confidence
            confidence = lead.get('confidenceLevel', '')
            if confidence in confidence_counts:
                confidence_counts[confidence] += 1
            
            # Score
            try:
                score = float(lead.get('newnessScore', -1))
                if score >= 0:
                    total_score += score
                    score_count += 1
            except:
                pass
        
        self.summary_stats = {
            'total': len(self.leads),
            'priority': priority_counts,
            'confidence': confidence_counts,
            'avg_score': total_score / score_count if score_count > 0 else 0
        }
    
    def generate_pdf(self):
        """Generate the PDF report."""
        print(f"\nGenerating PDF report...")
        
        # Create PDF document
        doc = SimpleDocTemplate(
            self.output_pdf,
            pagesize=letter,
            rightMargin=0.5*inch,
            leftMargin=0.5*inch,
            topMargin=0.75*inch,
            bottomMargin=0.75*inch
        )
        
        # Container for PDF elements
        elements = []
        
        # Styles
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1a1a1a'),
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        )
        
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#2c3e50'),
            spaceAfter=12,
            spaceBefore=12,
            fontName='Helvetica-Bold'
        )
        
        # Title
        title = Paragraph("Business Age Detection Report", title_style)
        elements.append(title)
        
        # Date
        date_text = f"Generated: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}"
        date_para = Paragraph(date_text, styles['Normal'])
        elements.append(date_para)
        elements.append(Spacer(1, 0.3*inch))
        
        # Summary Section
        elements.append(Paragraph("Executive Summary", heading_style))
        elements.append(self._create_summary_table())
        elements.append(Spacer(1, 0.3*inch))
        
        # Priority Distribution
        elements.append(Paragraph("Priority Distribution", heading_style))
        elements.append(self._create_priority_table())
        elements.append(Spacer(1, 0.3*inch))
        
        # Top Leads Section
        elements.append(Paragraph("🔥 Top Priority Leads (Score > 80)", heading_style))
        top_leads = [l for l in self.leads if self._get_score(l) > 80]
        if top_leads:
            elements.append(self._create_leads_table(top_leads[:10]))
        else:
            elements.append(Paragraph("No leads with score > 80 found.", styles['Normal']))
        
        elements.append(PageBreak())
        
        # All Leads Section
        elements.append(Paragraph("Complete Lead List", heading_style))
        elements.append(Paragraph(
            f"Showing all {len(self.leads)} leads sorted by newness score",
            styles['Normal']
        ))
        elements.append(Spacer(1, 0.2*inch))
        
        # Split leads into pages (10 per page)
        page_size = 10
        for i in range(0, len(self.leads), page_size):
            page_leads = self.leads[i:i+page_size]
            elements.append(self._create_leads_table(page_leads))
            
            if i + page_size < len(self.leads):
                elements.append(PageBreak())
        
        # Build PDF
        doc.build(elements)
        print(f"✅ PDF report generated: {self.output_pdf}")
    
    def _create_summary_table(self):
        """Create summary statistics table."""
        data = [
            ['Metric', 'Value'],
            ['Total Leads', str(self.summary_stats['total'])],
            ['Average Newness Score', f"{self.summary_stats['avg_score']:.1f}"],
            ['HIGH Priority Leads', str(self.summary_stats['priority']['PRIORITY_HIGH'])],
            ['HIGH Confidence Leads', str(self.summary_stats['confidence']['HIGH'])],
        ]
        
        table = Table(data, colWidths=[3*inch, 2*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#ecf0f1')),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#bdc3c7')),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 10),
            ('PADDING', (0, 0), (-1, -1), 8),
        ]))
        
        return table
    
    def _create_priority_table(self):
        """Create priority distribution table."""
        data = [
            ['Priority Level', 'Count', 'Percentage'],
            [
                '🔥 HIGH',
                str(self.summary_stats['priority']['PRIORITY_HIGH']),
                f"{self.summary_stats['priority']['PRIORITY_HIGH'] / self.summary_stats['total'] * 100:.1f}%"
            ],
            [
                '✅ MEDIUM',
                str(self.summary_stats['priority']['PRIORITY_MEDIUM']),
                f"{self.summary_stats['priority']['PRIORITY_MEDIUM'] / self.summary_stats['total'] * 100:.1f}%"
            ],
            [
                '⚠️ LOW',
                str(self.summary_stats['priority']['PRIORITY_LOW']),
                f"{self.summary_stats['priority']['PRIORITY_LOW'] / self.summary_stats['total'] * 100:.1f}%"
            ],
        ]
        
        table = Table(data, colWidths=[2*inch, 1.5*inch, 1.5*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2ecc71')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#ecf0f1')),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#bdc3c7')),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 10),
            ('PADDING', (0, 0), (-1, -1), 8),
        ]))
        
        return table
    
    def _create_leads_table(self, leads):
        """Create table of leads."""
        # Header
        data = [['#', 'Business Name', 'Score', 'Priority', 'Confidence', 'Phone']]
        
        # Rows
        for idx, lead in enumerate(leads, 1):
            score = self._get_score(lead)
            score_text = f"{score:.0f}" if score >= 0 else "N/A"
            
            # Truncate long names
            name = lead.get('name', 'Unknown')
            if len(name) > 40:
                name = name[:37] + "..."
            
            # Get priority emoji
            priority = lead.get('priorityFlag', '')
            if priority == 'PRIORITY_HIGH':
                priority_display = '🔥 HIGH'
            elif priority == 'PRIORITY_MEDIUM':
                priority_display = '✅ MED'
            else:
                priority_display = '⚠️ LOW'
            
            # Get confidence
            confidence = lead.get('confidenceLevel', 'NONE')
            
            # Get phone
            phone = lead.get('phone', 'N/A')
            if len(phone) > 15:
                phone = phone[:12] + "..."
            
            data.append([
                str(idx),
                name,
                score_text,
                priority_display,
                confidence,
                phone
            ])
        
        # Create table
        table = Table(data, colWidths=[0.4*inch, 2.5*inch, 0.6*inch, 0.8*inch, 0.8*inch, 1.2*inch])
        
        # Style
        style = TableStyle([
            # Header
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#34495e')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
            
            # Body
            ('BACKGROUND', (0, 1), (-1, -1), colors.white),
            ('TEXTCOLOR', (0, 1), (-1, -1), colors.black),
            ('ALIGN', (0, 1), (0, -1), 'CENTER'),  # Index column
            ('ALIGN', (2, 1), (2, -1), 'CENTER'),  # Score column
            ('ALIGN', (3, 1), (3, -1), 'CENTER'),  # Priority column
            ('ALIGN', (4, 1), (4, -1), 'CENTER'),  # Confidence column
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#bdc3c7')),
            ('PADDING', (0, 0), (-1, -1), 6),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ])
        
        # Alternate row colors
        for i in range(1, len(data)):
            if i % 2 == 0:
                style.add('BACKGROUND', (0, i), (-1, i), colors.HexColor('#f8f9fa'))
        
        # Highlight high priority rows
        for i, lead in enumerate(leads, 1):
            if lead.get('priorityFlag') == 'PRIORITY_HIGH':
                style.add('BACKGROUND', (0, i), (-1, i), colors.HexColor('#fff3cd'))
        
        table.setStyle(style)
        return table
    
    def _get_score(self, lead):
        """Get newness score from lead."""
        try:
            return float(lead.get('newnessScore', -1))
        except:
            return -1


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Generate PDF report from leads CSV',
        epilog='Example: python generate_pdf_report.py leads.csv -o report.pdf'
    )
    
    parser.add_argument(
        'csv_file',
        help='Input CSV file with leads'
    )
    
    parser.add_argument(
        '-o', '--output',
        default='leads_report.pdf',
        help='Output PDF filename (default: leads_report.pdf)'
    )
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("PDF REPORT GENERATOR")
    print("=" * 60)
    print(f"\nInput: {args.csv_file}")
    print(f"Output: {args.output}")
    
    try:
        # Create generator
        generator = PDFReportGenerator(args.csv_file, args.output)
        
        # Load data
        generator.load_data()
        
        # Generate PDF
        generator.generate_pdf()
        
        print(f"\n{'='*60}")
        print("SUCCESS!")
        print(f"{'='*60}")
        print(f"✅ PDF report created: {args.output}")
        print(f"✅ Total leads: {generator.summary_stats['total']}")
        print(f"✅ HIGH priority: {generator.summary_stats['priority']['PRIORITY_HIGH']}")
        print(f"✅ Average score: {generator.summary_stats['avg_score']:.1f}")
        print(f"{'='*60}\n")
        
    except FileNotFoundError:
        print(f"\n❌ Error: File not found - {args.csv_file}")
        print("Make sure the CSV file exists and the path is correct.")
        return 1
    
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\nMake sure reportlab is installed:")
        print("  pip install reportlab")
        return 1


if __name__ == '__main__':
    main()
