"""Export hasil ke PDF & Excel."""
import io
import datetime
from brand import BRAND


def export_to_excel(project_name, designer, results):
    try:
        import pandas as pd
    except ImportError:
        raise ImportError("pip install pandas openpyxl")

    summary_rows = [{'Item': r.get('title', '-'),
                     'Tipe': r.get('type', '-'),
                     'Status': r.get('status', '-')} for r in results]
    detail_rows = []
    for r in results:
        for k, v in r.get('inputs', {}).items():
            detail_rows.append({'Item': r.get('title', '-'),
                                'Kategori': 'Input',
                                'Parameter': k, 'Nilai': str(v)})
        for k, v in r.get('outputs', {}).items():
            detail_rows.append({'Item': r.get('title', '-'),
                                'Kategori': 'Output',
                                'Parameter': k, 'Nilai': str(v)})

    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
        info = pd.DataFrame([
            {'Field': 'Proyek', 'Value': project_name},
            {'Field': 'Perancang', 'Value': designer},
            {'Field': 'Tanggal', 'Value': datetime.datetime.now().strftime('%Y-%m-%d %H:%M')},
            {'Field': 'Engine', 'Value': f'ZARCHSTRUC v{BRAND.version} · Educational candidate · Engine v2.2 (v2.1 recovery lineage)'},
            {'Field': 'Batas penggunaan', 'Value': 'Cek edukasi terbatas, bukan persetujuan desain konstruksi.'},
        ])
        info.to_excel(writer, sheet_name='Info', index=False)
        pd.DataFrame(summary_rows).to_excel(writer, sheet_name='Summary', index=False)
        if detail_rows:
            pd.DataFrame(detail_rows).to_excel(writer, sheet_name='Detail', index=False)
    buffer.seek(0)
    return buffer.getvalue()


def export_to_pdf(project_name, designer, results):
    try:
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import mm
        from reportlab.platypus import (
            SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak,
        )
    except ImportError:
        raise ImportError("pip install reportlab")

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        leftMargin=20 * mm, rightMargin=20 * mm,
        topMargin=20 * mm, bottomMargin=20 * mm,
    )
    story = []
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle('CustomTitle', parent=styles['Heading1'],
                                 fontSize=20, textColor=colors.HexColor('#1a3a5c'))
    h2 = ParagraphStyle('H2', parent=styles['Heading2'],
                        fontSize=14, textColor=colors.HexColor('#1a3a5c'),
                        spaceAfter=6)

    story.append(Paragraph("<b>ZARCHSTRUC</b> — Laporan Analisa Struktur", title_style))
    story.append(Spacer(1, 6 * mm))

    info_data = [
        ['Proyek', project_name],
        ['Perancang', designer],
        ['Tanggal', datetime.datetime.now().strftime('%d %B %Y %H:%M')],
        ['Engine', f'ZARCHSTRUC v{BRAND.version} · Educational candidate · Engine v2.2 (v2.1 recovery lineage)'],
        ['Referensi modul', 'SNI 1729:2020 (baja) + SNI 2847:2019 (beton)'],
        ['Batas penggunaan', 'Cek edukasi terbatas; bukan persetujuan desain konstruksi.'],
    ]
    info_table = Table(info_data, colWidths=[50 * mm, 120 * mm])
    info_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#e9f2fb')),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cccccc')),
    ]))
    story.append(info_table)
    story.append(Spacer(1, 10 * mm))

    story.append(Paragraph("Ringkasan Hasil", h2))
    summary_data = [['Item', 'Tipe', 'Status']]
    for r in results:
        summary_data.append([r.get('title', '-'),
                             r.get('type', '-').upper(),
                             r.get('status', '-')])
    summary_table = Table(summary_data, colWidths=[90 * mm, 50 * mm, 30 * mm])
    style_list = [
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4a9eff')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cccccc')),
    ]
    for i, r in enumerate(results, 1):
        color = (colors.HexColor('#c8e6c9') if r.get('status') == 'OK'
                 else colors.HexColor('#ffcdd2'))
        style_list.append(('BACKGROUND', (2, i), (2, i), color))
    summary_table.setStyle(TableStyle(style_list))
    story.append(summary_table)
    story.append(PageBreak())

    for r in results:
        story.append(Paragraph(r.get('title', 'Hasil'), h2))
        if r.get('inputs'):
            story.append(Paragraph("<b>Input</b>", styles['Heading3']))
            data = [['Parameter', 'Nilai']]
            for k, v in r['inputs'].items():
                data.append([str(k), str(v)])
            t = Table(data, colWidths=[80 * mm, 90 * mm])
            t.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f0f4f8')),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#dddddd')),
            ]))
            story.append(t)
            story.append(Spacer(1, 4 * mm))
        if r.get('outputs'):
            story.append(Paragraph("<b>Output</b>", styles['Heading3']))
            data = [['Parameter', 'Nilai']]
            for k, v in r['outputs'].items():
                data.append([str(k), str(v)])
            t = Table(data, colWidths=[80 * mm, 90 * mm])
            t.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f0f4f8')),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#dddddd')),
            ]))
            story.append(t)
            story.append(Spacer(1, 4 * mm))
        if r.get('explanation'):
            story.append(Paragraph("<b>Penjelasan</b>", styles['Heading3']))
            story.append(Paragraph(r['explanation'].replace('\n', '<br/>'),
                                   styles['BodyText']))
            story.append(Spacer(1, 6 * mm))
        story.append(PageBreak())

    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()