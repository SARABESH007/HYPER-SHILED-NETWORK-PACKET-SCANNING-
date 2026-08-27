#!/usr/bin/env python3
"""Rebuild XAIFINALREPORTDraftFinal.pdf with Hypervisor Network Security front matter."""
from pathlib import Path
from io import BytesIO
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.lib.utils import ImageReader
from reportlab.platypus import BaseDocTemplate, Frame, PageBreak, PageTemplate, Paragraph, Spacer, Table, TableStyle
from pypdf import PdfReader, PdfWriter

ROOT = Path(__file__).resolve().parent
OUTPUT_DEFAULT = ROOT / "Hypervisor_Network_Security_Revised_Report.pdf"
FRONT = ROOT / "_hypervisor_front_matter.pdf"
HEADER = ROOT / "reference_assets" / "university_header.png"
TITLE = "HYPERVISOR NETWORK SECURITY"
BLUE = colors.HexColor("#1f4e79")

NAMES = [
    ("Jeevan Kumar U", "231621101024"),
    ("Kevin Tony Joseph C", "231621101026"),
    ("Yashwanth Kumar S", "231621101057"),
]


def styles():
    base = getSampleStyleSheet()
    return {
        "title": ParagraphStyle("title", parent=base["Normal"], fontName="Times-Bold", fontSize=14, leading=17, alignment=TA_CENTER),
        "heading": ParagraphStyle("heading", parent=base["Normal"], fontName="Times-Bold", fontSize=12.5, leading=15, alignment=TA_CENTER, spaceAfter=9),
        "center": ParagraphStyle("center", parent=base["Normal"], fontName="Times-Roman", fontSize=11, leading=17, alignment=TA_CENTER, spaceAfter=5),
        "body": ParagraphStyle("body", parent=base["Normal"], fontName="Times-Roman", fontSize=10.5, leading=16.5, alignment=TA_JUSTIFY, spaceAfter=8),
        "body_left": ParagraphStyle("body_left", parent=base["Normal"], fontName="Times-Roman", fontSize=10, leading=14, alignment=TA_LEFT, spaceAfter=4),
        "body_bold": ParagraphStyle("body_bold", parent=base["Normal"], fontName="Times-Bold", fontSize=10, leading=14, alignment=TA_LEFT, spaceAfter=4),
        "th": ParagraphStyle("th", parent=base["Normal"], fontName="Times-Bold", fontSize=9, leading=10, alignment=TA_CENTER, textColor=colors.white),
        "td": ParagraphStyle("td", parent=base["Normal"], fontName="Times-Roman", fontSize=8.7, leading=10.5, alignment=TA_LEFT),
        "tdb": ParagraphStyle("tdb", parent=base["Normal"], fontName="Times-Bold", fontSize=8.7, leading=10.5, alignment=TA_LEFT),
    }


def P(text, style):
    return Paragraph(text, style)


def H(text, st):
    return P(f"<u>{text}</u>", st["heading"])


def academic_page(canvas, doc):
    canvas.saveState()
    w, h = A4
    if doc.page <= 5:
        canvas.setFont("Times-Roman", 8)
        canvas.drawRightString(w - 46, h - 40, "FORM NO.  F/ TL / 024")
        canvas.drawRightString(w - 46, h - 51, "Rev.00  Date 20.03.2020")
    if doc.page in (2, 3):
        canvas.setFont("Times-Bold", 17)
        canvas.setFillColor(colors.HexColor("#c52b35"))
        canvas.drawCentredString(w / 2, h - 74, "Dr. M.G.R.")
        canvas.setFont("Times-Bold", 10.5)
        canvas.setFillColor(BLUE)
        canvas.drawCentredString(w / 2, h - 88, "EDUCATIONAL AND RESEARCH INSTITUTE")
        canvas.setFont("Times-Bold", 8.5)
        canvas.setFillColor(colors.HexColor("#c52b35"))
        canvas.drawCentredString(w / 2, h - 101, "DEEMED TO BE UNIVERSITY")
        canvas.setFont("Times-Roman", 7.5)
        canvas.setFillColor(colors.black)
        canvas.drawCentredString(w / 2, h - 112, "University with Graded Autonomy Status  |  ISO 21001 : 2018 Certified Institution")
    canvas.setFont("Times-Roman", 9)
    canvas.drawCentredString(w / 2, 24, str(doc.page))
    canvas.restoreState()


def make_table(rows, widths, st, header=True):
    rendered = []
    for i, row in enumerate(rows):
        rendered.append([P(str(cell), st["th"] if header and i == 0 else st["tdb"] if (len(row) and i > 0 and row[0].startswith("Chapter")) else st["td"]) for cell in row])
    t = Table(rendered, colWidths=widths, hAlign="LEFT", repeatRows=1 if header else 0)
    cmd = [("VALIGN", (0, 0), (-1, -1), "TOP"), ("GRID", (0, 0), (-1, -1), 0.25, colors.white), ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4), ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]
    if header:
        cmd += [("BACKGROUND", (0, 0), (-1, 0), BLUE), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white)]
        for i in range(1, len(rows)):
            if i % 2 == 0:
                cmd.append(("BACKGROUND", (0, i), (-1, i), colors.HexColor("#f8fafc")))
    t.setStyle(TableStyle(cmd))
    return t


def toc_rows():
    return [
        ("Name", "Title", "Page No"),
        ("", "Abstract", "i"), ("", "List Of Abbreviations", "ii"), ("", "List Of Tables", "iii"), ("", "List Of Figures", "iv"),
        ("Chapter 1", "Introduction", "1"), ("1.1", "Hypervisor Network Security", "1"), ("1.2", "Hypervisor-Level Threat Model", "2"), ("1.3", "Why Guest-Only Monitoring Falls Short", "3"), ("1.4", "Project Objectives", "4"), ("1.5", "Scope Of The Project", "5"),
        ("Chapter 2", "Literature Survey", "6"), ("2.1", "Hypervisor Security And Virtualization Threats", "6"), ("2.2", "eBPF And XDP Packet Observability", "7"), ("2.3", "Virtual Machine Escape And Side-Channel Attacks", "8"), ("2.4", "Research Gap Addressed By This Project", "9"),
        ("Chapter 3", "Requirements And Specifications", "10"), ("3.1", "Introduction", "10"), ("3.2", "Functional Requirements", "10"), ("3.2.1", "Kernel-Level Packet Capture", "10"), ("3.2.2", "Flow And Tenant Aggregation", "11"), ("3.2.3", "Anomaly Scoring", "11"), ("3.2.4", "Threat Classification", "11"), ("3.2.5", "Threshold-Based Alerting", "12"), ("3.2.6", "Automatic Response And Blocking", "12"), ("3.3", "Non-Functional Requirements", "13"), ("3.4", "User Requirements", "14"), ("3.5", "System Requirements", "15"),
        ("Chapter 4", "System Design", "16"), ("4.1", "Design Overview", "16"), ("4.2", "Design Advantages", "17"), ("4.3", "System Architecture", "18"), ("4.4", "Interaction Overview Diagram", "20"), ("4.5", "Tenant Isolation And Data Flow", "21"), ("4.6", "Threat Detection Workflow", "22"),
        ("Chapter 5", "Source Code Overview", "24"), ("5.1", "Application Shell And State Model", "24"), ("5.2", "Traffic And Packet Modules", "25"), ("5.3", "Threat Intelligence Module", "26"), ("5.4", "Topology And Analytics Modules", "27"),
        ("Chapter 6", "Implementation", "29"), ("6.1", "Implementation Overview", "29"), ("6.2", "Tools And Technologies Used", "30"), ("6.3", "Source Code Structure", "31"), ("6.4", "Workflow Of The Program", "33"),
        ("", "6.5 Sample Output", "35"), ("", "6.6 Dependencies And Installation", "36"), ("", "6.7 Error Handling", "37"), ("", "6.8 Security Considerations", "38"), ("", "6.9 Limitations", "39"), ("", "6.10 Working Principle", "40"), ("", "6.11 Method To Detect", "42"),
        ("Chapter 7", "Results And Performance", "43"), ("7.1", "Results", "43"), ("7.2", "Performance Analysis", "44"), ("7.3", "Conclusion", "45"), ("", "References", "46"),
    ]


def abbreviations():
    return [
        ("S.No", "Abbreviation", "Full Form"), ("1", "ARP", "Address Resolution Protocol"), ("2", "eBPF", "Extended Berkeley Packet Filter"), ("3", "XDP", "eXpress Data Path"), ("4", "VM", "Virtual Machine"), ("5", "VMM", "Virtual Machine Monitor"), ("6", "LAN", "Local Area Network"), ("7", "MITM", "Man-in-the-Middle"), ("8", "DoS", "Denial of Service"), ("9", "DDoS", "Distributed Denial of Service"), ("10", "ML", "Machine Learning"), ("11", "AI", "Artificial Intelligence"), ("12", "IDS", "Intrusion Detection System"), ("13", "IPS", "Intrusion Prevention System"), ("14", "SIEM", "Security Information and Event Management"), ("15", "CVE", "Common Vulnerabilities and Exposures"), ("16", "CVSS", "Common Vulnerability Scoring System"), ("17", "IOC", "Indicator of Compromise"), ("18", "TCP", "Transmission Control Protocol"), ("19", "UDP", "User Datagram Protocol"), ("20", "HTTP", "Hyper Text Transfer Protocol"), ("21", "HTTPS", "Hypertext Transfer Protocol Secure"), ("22", "TLS", "Transport Layer Security"), ("23", "DNS", "Domain Name System"), ("24", "SSH", "Secure Shell"), ("25", "ICMP", "Internet Control Message Protocol"), ("26", "MAC", "Media Access Control"), ("27", "IP", "Internet Protocol"), ("28", "PCAP", "Packet Capture"), ("29", "CLI", "Command-Line Interface"), ("30", "GUI", "Graphical User Interface"), ("31", "OS", "Operating System"), ("32", "CPU", "Central Processing Unit"), ("33", "RAM", "Random Access Memory"), ("34", "API", "Application Programming Interface"), ("35", "HTML", "HyperText Markup Language"), ("36", "CSS", "Cascading Style Sheets"), ("37", "JS", "JavaScript"), ("38", "JSON", "JavaScript Object Notation"), ("39", "CSV", "Comma-Separated Values"), ("40", "VPN", "Virtual Private Network"),
    ]


def front_story():
    st = styles(); s = []
    # 1 cover
    s += [Spacer(1, .15 * inch), P(TITLE, st["title"]), Spacer(1, .55 * inch), P("MINI PROJECT REPORT", st["title"]), Spacer(1, .20 * inch), P("<i>submitted in partial fulfilment of the requirements<br/>for the award of the degree in</i>", st["center"]), Spacer(1, .2 * inch), P("<b>BACHELOR OF TECHNOLOGY</b><br/>In<br/><b>CYBER FORENSIC AND INFORMATION SECURITY</b>", st["center"]), Spacer(1, .35 * inch), P("<i>By</i>", st["center"]), Spacer(1, .2 * inch), P("<b>Jeevan Kumar U&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;(231621101024)</b><br/><b>Kevin Tony Joseph C&nbsp;&nbsp;&nbsp;&nbsp;(231621101026)</b><br/><b>Yashwanth Kumar S&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;(231621101057)</b>", st["center"]), Spacer(1, .55 * inch), P("<font color='#c52b35' size='21'><b>Dr. M.G.R.</b></font><br/><font color='#244c91' size='12'><b>EDUCATIONAL AND RESEARCH INSTITUTE</b></font><br/><font color='#c52b35' size='10'><b>DEEMED TO BE UNIVERSITY</b></font><br/><font size='8'>University with Graded Autonomy Status<br/>(An ISO 21001 : 2018 Certified Institution)<br/>Periyar E.V.R. High Road, Maduravoyal, Chennai-95. Tamilnadu, India.</font>", st["center"]), Spacer(1, .08 * inch), P("<b>DEPARTMENT OF CYBER SECURITY</b>", st["center"]), Spacer(1, .08 * inch), P("SEPTEMBER 2026", st["center"]), PageBreak()]
    # 2 certificate
    s += [Spacer(1, 1.12 * inch), P("<b>DEPARTMENT OF CYBER SECURITY</b>", st["center"]), H("BONAFIDE CERTIFICATE", st), P(f'This is to certify that this Mini Project Report titled <b>"{TITLE}"</b> is the bonafide work of Mr. <b>Jeevan Kumar U (231621101024)</b>, Mr. <b>Kevin Tony Joseph C (231621101026)</b>, and Mr. <b>Yashwanth Kumar S (231621101057)</b> who carried out the project under the supervision of <b>Dr. S. Mohandoss</b> during the academic year 2026.', st["body"]), Spacer(1, .35 * inch), Table([[P("<b>Project Coordinator</b><br/><br/>Dr. S. Mohandoss<br/>Professor - Additional Head of Department<br/>Dept. of Cyber Security<br/>Dr.M.G.R. Educational and Research Institute<br/>Deemed to be University", st["body"]), P("<b>Head of Department</b><br/><br/>Dr. P. Dinesh Kumar<br/>Head of Department of Cyber Security<br/>Dept. of Cyber Security<br/>Dr.M.G.R. Educational and Research Institute<br/>Deemed to be University", st["body"])]], colWidths=[3.55 * inch, 3.55 * inch], style=TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0)])), Spacer(1, .28 * inch), P("<b>Submitted for Viva Voce Examination held on</b> __________________", st["body"]), Spacer(1, .28 * inch), Table([[P("<b>Internal Examiner</b><br/><br/>(Name in Capital letters<br/>with Signature)", st["body"]), P("<b>External Examiner</b><br/><br/>(Name in Capital letters<br/>with Signature)", st["body"])]], colWidths=[3.55 * inch, 3.55 * inch], style=TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0)])), PageBreak()]
    # 3 declaration
    s += [Spacer(1, 1.12 * inch), H("DECLARATION", st), P(f'I, <b>Jeevan Kumar U (231621101024)</b>, <b>Kevin Tony Joseph C (231621101026)</b>, and <b>Yashwanth Kumar S (231621101057)</b>, hereby declare that the Project Report entitled <b>"{TITLE}"</b> is our original work carried out under the guidance of <b>Dr. S. Mohandoss</b> and submitted in partial fulfilment of the requirements for the award of the degree of <b>Bachelor of Technology in Cyber Forensics and Information Security</b>.', st["body"]), P('We further declare that this report has not previously formed the basis for the award of any degree, diploma, fellowship, or other similar title in any university or institution of higher learning.', st["body"]), Spacer(1, .55 * inch), Table([[P("<b>DATE:</b> ____________<br/><br/><b>PLACE:</b> Chennai", st["body"]), P("<b>SIGNATURE OF THE CANDIDATES</b><br/><br/>1.<br/><br/>2.<br/><br/>3.", st["body"])]], colWidths=[3.55 * inch, 3.55 * inch], style=TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0)])), PageBreak()]
    # 4 constraints
    s += [Spacer(1, .2 * inch), H("MAJOR DESIGN CONSTRAINTS AND DESIGN STANDARDS", st), make_table([("Field", "Details"), ("Student Group", "Jeevan Kumar U (231621101024)   Kevin Tony Joseph C (231621101026)   Yashwanth Kumar S (231621101057)"), ("Project Title", TITLE), ("Program Concentration Area", "Cybersecurity / Hypervisor Network Security / Virtualization Threat Detection"), ("Constraint Examples", "Kernel-level observability; low-overhead packet capture; tenant isolation; attack-simulation safety; interpretation of anomaly scores."), ("Economic", "Yes"), ("Environmental", "NA"), ("Sustainability", "Yes"), ("Implementable", "Yes"), ("Ethical", "Yes"), ("Health and Safety", "NA"), ("Social", "Yes"), ("Political", "NA"), ("Other", "NA"), ("Standards", "ISO/IEC 27001; ISO/IEC 25010; NIST SP 800-125; least-privilege and secure-monitoring principles"), ("Prerequisite Courses", "Computer Networks; Operating Systems; Cyber Forensics and Information Security fundamentals")], [1.7 * inch, 5.4 * inch], st), PageBreak()]
    # 5 acknowledgement
    s += [Spacer(1, .22 * inch), H("ACKNOWLEDGEMENT", st)]
    ack = ["We would like to thank our beloved Founder Chancellor Thiru. Dr. A.C. Shanmugam, B.A., B.L., President Er. A.C.S. Arunkumar, B.Tech., and Secretary Thiru A. Ravikumar for the encouragement and support extended to us during the tenure of this project and throughout our academic journey at this esteemed University.", "We express our heartfelt thanks to our Vice Chancellor Dr. S. Geethalakshmi and our Dean CSE, Prof. Dr. S. Geetha, for their guidance and for providing the academic and technological resources required for this Mini Project.", "Our sincere gratitude goes out to Dr. P. Dinesh Kumar, Head of the Department of Cyber Security, for his direction and encouragement from the beginning to the completion of our project.", "We place on record our special thanks to Dr. R. Thilagaraj, President of the Asian Criminological Society and Director of the Centre of Excellence in Digital Forensics, and Dr. S. Latha, Assistant Professor, Department of Criminology, University of Madras, for their expert suggestions.", "Finally, we express our deepest thanks to our Project Guide Dr. S. Mohandoss for his continuous guidance, technical feedback, and encouragement, and to all teaching and non-teaching staff, parents, and peers for their support."]
    s += [P(x, st["body"]) for x in ack] + [PageBreak()]
    # 6 abstract
    s += [Spacer(1, .25 * inch), H("ABSTRACT", st), P(f'<b>{TITLE}</b> is a hypervisor-level network security monitor designed to observe and analyze traffic across virtual machines without requiring software agents inside guest operating systems. The system combines real-time packet capture, flow reconstruction, tenant-aware visibility, anomaly scoring, threat classification, and automated response controls in a unified analyst dashboard.', st["body"]), P('The monitoring workflow collects network-flow characteristics such as source and destination virtual machines, protocol, port, packet volume, byte volume, retransmissions, latency, and CPU-related behavior. An Isolation Forest model identifies deviations from normal traffic, while attack simulation and alerting components support validation against VM escape, side-channel, cross-tenant breach, traffic flood, port-scan, ARP-spoof, SQL-injection, and denial-of-service scenarios.', st["body"]), P('The implementation is delivered as a browser-based single-page application with dashboard, traffic, packet-capture, threats, topology, analytics, AI-chat, and settings views. The design emphasizes zero-agent monitoring, tenant-isolation enforcement, explainable alert context, exportable session data, and a reference-style academic presentation of the system architecture and results.', st["body"]), PageBreak()]
    # 7-11 contents in five pages
    rows = toc_rows()
    chunks = [rows[0:12], rows[12:24], rows[24:36], rows[36:48], rows[48:]]
    for i, chunk in enumerate(chunks):
        s += [Spacer(1, .18 * inch)]
        if i == 0: s.append(P("TABLE OF CONTENT", st["heading"]))
        s += [make_table(chunk, [1.05 * inch, 4.55 * inch, .75 * inch], st), PageBreak()]
    # 12-13 abbreviations
    ab = abbreviations(); s += [Spacer(1, .18 * inch), P("LIST OF ABBREVIATIONS", st["heading"]), make_table(ab[:23], [.65 * inch, 1.25 * inch, 4.45 * inch], st), PageBreak()]
    s += [Spacer(1, .18 * inch), make_table([ab[0]] + ab[23:], [.65 * inch, 1.25 * inch, 4.45 * inch], st), PageBreak()]
    # 14 lists
    tables = [("Table No", "Title", "Page No"), ("1", "Tools And Technologies Used", "30"), ("2", "Hypervisor Flow Features And Detection Signals", "31"), ("3", "Threat Severity And Response Policy", "32"), ("4", "Session Analytics Summary", "34"), ("5", "Attack Simulation Evaluation", "43")]
    figs = [("Figure No", "Title", "Page No"), ("1", "Flow Chart Of Hypervisor Network Security Architecture", "18"), ("2", "Network Topology During Normal Operation", "20"), ("3", "Network Topology During Attack Detection", "21"), ("4", "Dashboard Interface — Real-Time Monitoring", "24"), ("5", "Packet Capture Inspector With Timing Waterfall", "25"), ("6", "Threat Intelligence Center With Attack Mapping", "26"), ("7", "Tenant Isolation And Kill-Chain Visualization", "27"), ("8", "AI Chat Interface With Security Context", "28")]
    s += [Spacer(1, .18 * inch), P("LIST OF TABLES", st["heading"]), make_table(tables, [.8 * inch, 4.55 * inch, .8 * inch], st), Spacer(1, .3 * inch), P("LIST OF FIGURES", st["heading"]), make_table(figs, [.8 * inch, 4.55 * inch, .8 * inch], st), PageBreak()]
    # 15 chapter 1 opening
    s += [Spacer(1, .22 * inch), P("CHAPTER 1", st["heading"]), P("INTRODUCTION", st["heading"]), P("<b>1.1 HYPERVISOR NETWORK SECURITY</b>", st["body_left"]), P('Virtualized infrastructure consolidates multiple workloads on a common host and hypervisor layer. While this model improves utilization and operational flexibility, it also creates a high-value observation point: traffic moving between virtual machines can expose lateral movement, cross-tenant access, service abuse, and attempts to bypass guest-level controls. <b>HYPERVISOR NETWORK SECURITY</b> addresses this problem by monitoring the traffic path outside guest operating systems.', st["body"]), P('The project uses a zero-agent design. Instead of installing collectors in every VM, the monitor observes flows at the hypervisor boundary, associates them with virtual machines and tenants, and presents the resulting evidence through a live dashboard. This gives security analysts a shared view of packet behavior, anomaly scores, threat alerts, topology, and response status.', st["body"]), P("<b>1.2 HYPERVISOR-LEVEL THREAT MODEL</b>", st["body_left"]), P('The threat model covers VM escape attempts, side-channel indicators, cross-tenant communication, port scans, ARP spoofing, traffic floods, and suspicious application flows. Detection is supported by protocol-aware features, behavioral baselines, attack simulation, and alert context rather than by a single binary decision.', st["body"])]
    return s


def build_front():
    frame = Frame(48, 48, A4[0] - 96, A4[1] - 96, id="normal", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    doc = BaseDocTemplate(str(FRONT), pagesize=A4, leftMargin=48, rightMargin=48, topMargin=48, bottomMargin=48, title=TITLE, author="Dr. M.G.R. Educational and Research Institute")
    doc.addPageTemplates([PageTemplate(id="academic", frames=[frame], onPage=academic_page)])
    doc.build(front_story())


def merge(original_path: Path, output_path: Path):
    original = PdfReader(str(original_path)); front = PdfReader(str(FRONT)); writer = PdfWriter()
    for page in front.pages:
        writer.add_page(page)
    for number, page in enumerate(original.pages[15:], start=16):
        if number in {23, 28, 48}:
            packet = BytesIO()
            overlay = canvas.Canvas(packet, pagesize=A4)
            overlay.setFillColor(colors.white)
            overlay.rect(96, 653, 260, 25, stroke=0, fill=1)
            overlay.setFillColor(colors.black)
            overlay.setFont("Times-Roman", 10.8)
            overlay.drawString(105, 661, TITLE)
            overlay.save()
            packet.seek(0)
            page.merge_page(PdfReader(packet).pages[0])
        writer.add_page(page)
    writer.add_metadata({"/Title": TITLE, "/Author": "Dr. M.G.R. Educational and Research Institute", "/Subject": "Hypervisor network security academic report"})
    with output_path.open("wb") as f:
        writer.write(f)
    print(f"Generated {output_path} with {len(writer.pages)} pages")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_pdf", type=Path, help="Original report PDF to update")
    parser.add_argument("output_pdf", type=Path, nargs="?", default=OUTPUT_DEFAULT, help="Revised report PDF output path")
    args = parser.parse_args()
    if not args.input_pdf.exists():
        raise SystemExit(f"Missing target report: {args.input_pdf}")
    build_front(); merge(args.input_pdf, args.output_pdf)
