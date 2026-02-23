"""Generate synthetic sample contract .docx files for testing.

Run from the project root:
    python scripts/generate_sample_contracts.py
"""

from pathlib import Path

from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH


SAMPLE_DIR = Path(__file__).resolve().parent.parent / "data" / "sample"


def _add_heading(doc: Document, text: str, level: int = 1) -> None:
    doc.add_heading(text, level=level)


def _add_paragraph(doc: Document, text: str) -> None:
    doc.add_paragraph(text)


def generate_saas_contract() -> None:
    """Generate a synthetic SaaS agreement with clauses that deviate from the SaaS playbook."""
    doc = Document()

    # Title
    title = doc.add_heading("Software-as-a-Service Agreement", level=0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER

    _add_paragraph(
        doc,
        "This Software-as-a-Service Agreement (\"Agreement\") is entered into as of "
        "January 15, 2026 (\"Effective Date\"), by and between Acme Cloud Solutions, Inc., "
        "a Delaware corporation (\"Provider\"), and GlobalTech Industries, Ltd., a corporation "
        "organized under the laws of the United Kingdom (\"Customer\").",
    )

    _add_paragraph(
        doc,
        "WHEREAS, Provider offers a cloud-based cybersecurity monitoring platform "
        "(the \"Service\"); and WHEREAS, Customer desires to subscribe to the Service "
        "subject to the terms and conditions of this Agreement.",
    )

    # 1. Indemnification — deviates: demands uncapped + consequential damages
    _add_heading(doc, "1. Indemnification", level=1)
    _add_paragraph(
        doc,
        "1.1 Provider shall indemnify, defend, and hold harmless Customer and its affiliates, "
        "officers, directors, employees, and agents from and against any and all claims, damages, "
        "losses, liabilities, costs, and expenses (including reasonable attorneys' fees and "
        "consequential damages) arising from or related to: (a) any breach of this Agreement by "
        "Provider; (b) Provider's negligence or willful misconduct; (c) infringement of any "
        "intellectual property rights by the Service; and (d) any failure of the Service to "
        "comply with applicable laws and regulations in any jurisdiction where Customer operates.",
    )
    _add_paragraph(
        doc,
        "1.2 Provider's indemnification obligations under this Section shall be unlimited and "
        "shall not be subject to any cap or limitation of liability provision in this Agreement.",
    )
    _add_paragraph(
        doc,
        "1.3 Customer shall indemnify Provider solely for claims arising from Customer's "
        "willful misuse of the Service in violation of this Agreement.",
    )

    # 2. Limitation of Liability — deviates: wants unlimited for data breach
    _add_heading(doc, "2. Limitation of Liability", level=1)
    _add_paragraph(
        doc,
        "2.1 EXCEPT AS SET FORTH IN SECTION 2.2, NEITHER PARTY'S AGGREGATE LIABILITY UNDER "
        "THIS AGREEMENT SHALL EXCEED THE TOTAL FEES PAID OR PAYABLE BY CUSTOMER IN THE "
        "SIX (6) MONTHS PRECEDING THE CLAIM GIVING RISE TO LIABILITY.",
    )
    _add_paragraph(
        doc,
        "2.2 THE LIMITATION IN SECTION 2.1 SHALL NOT APPLY TO: (a) PROVIDER'S INDEMNIFICATION "
        "OBLIGATIONS; (b) BREACH OF CONFIDENTIALITY OBLIGATIONS; (c) PROVIDER'S LIABILITY FOR "
        "DATA BREACHES, WHICH SHALL BE UNLIMITED; OR (d) WILLFUL MISCONDUCT.",
    )
    _add_paragraph(
        doc,
        "2.3 NEITHER PARTY SHALL BE LIABLE FOR INDIRECT, INCIDENTAL, SPECIAL, OR PUNITIVE "
        "DAMAGES, EXCEPT THAT THIS EXCLUSION SHALL NOT APPLY TO PROVIDER'S LIABILITY FOR "
        "DATA BREACHES OR SECURITY INCIDENTS.",
    )

    # 3. Intellectual Property Ownership — deviates: claims joint ownership of customizations
    _add_heading(doc, "3. Intellectual Property", level=1)
    _add_paragraph(
        doc,
        "3.1 Provider retains all right, title, and interest in and to the core Service "
        "platform and its underlying technology.",
    )
    _add_paragraph(
        doc,
        "3.2 Any customizations, configurations, integrations, or derivative works developed "
        "by Provider for Customer under this Agreement shall be jointly owned by Provider and "
        "Customer. Each party shall have the unrestricted right to use, license, and exploit "
        "such joint works without accounting to the other party.",
    )
    _add_paragraph(
        doc,
        "3.3 Customer retains all right, title, and interest in Customer Data uploaded to or "
        "processed by the Service.",
    )

    # 4. Warranties — deviates: demands uninterrupted service and compliance in all jurisdictions
    _add_heading(doc, "4. Warranties and Representations", level=1)
    _add_paragraph(
        doc,
        "4.1 Provider warrants and represents that: (a) the Service will perform materially "
        "in accordance with the documentation; (b) the Service will be available with an uptime "
        "of no less than 99.99% measured monthly, excluding scheduled maintenance; (c) Provider "
        "has the authority to enter into this Agreement; (d) the Service will comply with all "
        "applicable laws and regulations in every jurisdiction where Customer operates, including "
        "but not limited to GDPR, CCPA, and any sector-specific regulations; and (e) the Service "
        "will be free from material defects and will operate without interruption.",
    )
    _add_paragraph(
        doc,
        "4.2 ALL OTHER WARRANTIES, WHETHER EXPRESS, IMPLIED, STATUTORY OR OTHERWISE, INCLUDING "
        "BUT NOT LIMITED TO WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE, "
        "ARE HEREBY DISCLAIMED BY BOTH PARTIES.",
    )

    # 5. Termination — deviates: immediate termination for convenience with full refund
    _add_heading(doc, "5. Term and Termination", level=1)
    _add_paragraph(
        doc,
        "5.1 This Agreement shall commence on the Effective Date and continue for an initial "
        "term of twelve (12) months (the \"Initial Term\"), unless earlier terminated as set "
        "forth herein.",
    )
    _add_paragraph(
        doc,
        "5.2 Either party may terminate this Agreement for material breach upon fifteen (15) "
        "days' written notice if such breach remains uncured.",
    )
    _add_paragraph(
        doc,
        "5.3 Customer may terminate this Agreement at any time for any reason upon ten (10) "
        "days' written notice to Provider. Upon such termination, Provider shall refund to "
        "Customer all prepaid fees for the remainder of the then-current term on a pro-rata basis.",
    )
    _add_paragraph(
        doc,
        "5.4 Upon termination for any reason, Provider shall make all Customer Data available "
        "for download for a period of ninety (90) days, after which Provider may delete "
        "Customer Data.",
    )

    # 6. Data Protection — deviates: demands 12-hour breach notification + on-site audits
    _add_heading(doc, "6. Data Protection and Security", level=1)
    _add_paragraph(
        doc,
        "6.1 Provider shall process Customer Data only as instructed by Customer and in "
        "accordance with the Data Processing Addendum attached as Exhibit A.",
    )
    _add_paragraph(
        doc,
        "6.2 Provider shall implement and maintain security measures consistent with "
        "ISO 27001 and SOC 2 Type II standards.",
    )
    _add_paragraph(
        doc,
        "6.3 In the event of any actual or suspected security incident or data breach "
        "involving Customer Data, Provider shall notify Customer within twelve (12) hours "
        "of discovery and shall provide Customer with a detailed written report within "
        "forty-eight (48) hours.",
    )
    _add_paragraph(
        doc,
        "6.4 Customer shall have the right to conduct on-site security audits of Provider's "
        "facilities and systems at any time upon five (5) business days' notice, at Customer's "
        "expense. Provider shall provide full cooperation and access during such audits.",
    )

    # 7. Confidentiality — deviates: perpetual obligations
    _add_heading(doc, "7. Confidentiality", level=1)
    _add_paragraph(
        doc,
        "7.1 Each party agrees to protect the other party's Confidential Information using "
        "the same degree of care it uses for its own confidential information, but no less "
        "than reasonable care.",
    )
    _add_paragraph(
        doc,
        "7.2 The obligations of confidentiality under this Section shall survive in perpetuity "
        "and shall not expire upon termination or expiration of this Agreement.",
    )
    _add_paragraph(
        doc,
        "7.3 Confidential Information shall not include information that: (a) is or becomes "
        "publicly available through no fault of the receiving party; (b) was rightfully in the "
        "receiving party's possession prior to disclosure; or (c) is independently developed "
        "by the receiving party without use of the Confidential Information.",
    )

    # 8. Governing Law — deviates: UK governing law
    _add_heading(doc, "8. Governing Law and Dispute Resolution", level=1)
    _add_paragraph(
        doc,
        "8.1 This Agreement shall be governed by and construed in accordance with the laws "
        "of England and Wales, without regard to conflict of laws principles.",
    )
    _add_paragraph(
        doc,
        "8.2 Any dispute arising under or in connection with this Agreement shall be resolved "
        "by binding arbitration administered by the London Court of International Arbitration "
        "(LCIA) in London, England.",
    )

    # 9. Assignment — deviates: unrestricted Customer assignment
    _add_heading(doc, "9. Assignment", level=1)
    _add_paragraph(
        doc,
        "9.1 Customer may freely assign this Agreement or any rights or obligations hereunder "
        "to any third party without Provider's consent.",
    )
    _add_paragraph(
        doc,
        "9.2 Provider may not assign this Agreement without the prior written consent of "
        "Customer, which consent shall not be unreasonably withheld.",
    )

    # 10. Insurance — deviates: demands excessive coverage amounts
    _add_heading(doc, "10. Insurance", level=1)
    _add_paragraph(
        doc,
        "10.1 Provider shall maintain the following insurance coverage throughout the term "
        "of this Agreement and for a period of five (5) years thereafter: "
        "(a) Commercial General Liability insurance of at least $5,000,000 per occurrence; "
        "(b) Professional Liability / Errors & Omissions insurance of at least $10,000,000 "
        "per occurrence; (c) Cyber Liability insurance of at least $25,000,000 per occurrence; "
        "and (d) Workers' Compensation insurance as required by applicable law.",
    )
    _add_paragraph(
        doc,
        "10.2 Provider shall name Customer as additional insured on all insurance policies "
        "referenced in Section 10.1 and shall provide Customer with certificates of insurance "
        "upon request.",
    )

    # General provisions
    _add_heading(doc, "11. General Provisions", level=1)
    _add_paragraph(
        doc,
        "11.1 Entire Agreement. This Agreement constitutes the entire agreement between "
        "the parties with respect to the subject matter hereof.",
    )
    _add_paragraph(
        doc,
        "11.2 Amendments. This Agreement may not be amended except by a written instrument "
        "signed by both parties.",
    )
    _add_paragraph(
        doc,
        "11.3 Notices. All notices under this Agreement shall be in writing and delivered "
        "to the addresses set forth on the signature page.",
    )

    # Signature block
    _add_heading(doc, "IN WITNESS WHEREOF", level=1)
    _add_paragraph(
        doc,
        "The parties have executed this Agreement as of the Effective Date.",
    )
    _add_paragraph(doc, "")
    _add_paragraph(doc, "ACME CLOUD SOLUTIONS, INC.")
    _add_paragraph(doc, "By: _________________________")
    _add_paragraph(doc, "Name: Jane Smith")
    _add_paragraph(doc, "Title: VP of Sales")
    _add_paragraph(doc, "")
    _add_paragraph(doc, "GLOBALTECH INDUSTRIES, LTD.")
    _add_paragraph(doc, "By: _________________________")
    _add_paragraph(doc, "Name: John Williams")
    _add_paragraph(doc, "Title: General Counsel")

    output_path = SAMPLE_DIR / "sample_saas_contract.docx"
    doc.save(str(output_path))
    print(f"Generated: {output_path}")


def generate_vendor_contract() -> None:
    """Generate a synthetic vendor agreement with clauses that deviate from the vendor playbook."""
    doc = Document()

    title = doc.add_heading("Master Services Agreement", level=0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER

    _add_paragraph(
        doc,
        "This Master Services Agreement (\"Agreement\") is entered into as of "
        "February 1, 2026 (\"Effective Date\"), by and between TechServ Solutions, LLC, "
        "a California limited liability company (\"Vendor\"), and Pinnacle Enterprises, Inc., "
        "a Delaware corporation (\"Customer\").",
    )

    _add_paragraph(
        doc,
        "WHEREAS, Vendor provides managed IT infrastructure and consulting services; and "
        "WHEREAS, Customer desires to engage Vendor to provide such services subject to the "
        "terms and conditions of this Agreement.",
    )

    # 1. Indemnification — deviates: no Vendor IP indemnification
    _add_heading(doc, "1. Indemnification", level=1)
    _add_paragraph(
        doc,
        "1.1 Each party shall indemnify, defend, and hold harmless the other party from and "
        "against any third-party claims arising from the indemnifying party's gross negligence "
        "or willful misconduct in connection with this Agreement.",
    )
    _add_paragraph(
        doc,
        "1.2 Customer shall indemnify Vendor for any claims arising from Customer's use of "
        "the deliverables in a manner not contemplated by this Agreement or any applicable SOW.",
    )
    _add_paragraph(
        doc,
        "1.3 Vendor's total indemnification liability shall not exceed the fees paid by "
        "Customer under the applicable SOW giving rise to the claim.",
    )

    # 2. Limitation of Liability — deviates: very low cap, no carve-outs
    _add_heading(doc, "2. Limitation of Liability", level=1)
    _add_paragraph(
        doc,
        "2.1 IN NO EVENT SHALL EITHER PARTY'S AGGREGATE LIABILITY UNDER THIS AGREEMENT EXCEED "
        "THE FEES PAID BY CUSTOMER TO VENDOR IN THE THREE (3) MONTHS PRECEDING THE EVENT "
        "GIVING RISE TO THE CLAIM.",
    )
    _add_paragraph(
        doc,
        "2.2 IN NO EVENT SHALL EITHER PARTY BE LIABLE FOR ANY INDIRECT, INCIDENTAL, SPECIAL, "
        "CONSEQUENTIAL, OR PUNITIVE DAMAGES, REGARDLESS OF THE CAUSE OF ACTION OR THEORY OF "
        "LIABILITY, EVEN IF SUCH PARTY HAS BEEN ADVISED OF THE POSSIBILITY OF SUCH DAMAGES.",
    )
    _add_paragraph(
        doc,
        "2.3 THE LIMITATIONS IN THIS SECTION 2 SHALL APPLY TO ALL CLAIMS UNDER THIS "
        "AGREEMENT WITHOUT EXCEPTION, INCLUDING INDEMNIFICATION OBLIGATIONS, BREACH OF "
        "CONFIDENTIALITY, AND DATA SECURITY INCIDENTS.",
    )

    # 3. IP Ownership — deviates: Vendor retains custom deliverables
    _add_heading(doc, "3. Intellectual Property Rights", level=1)
    _add_paragraph(
        doc,
        "3.1 Vendor retains all right, title, and interest in and to all deliverables, "
        "work product, tools, methodologies, and know-how created or developed by Vendor "
        "in connection with this Agreement, whether or not created specifically for Customer.",
    )
    _add_paragraph(
        doc,
        "3.2 Subject to Customer's payment of all fees, Vendor grants Customer a non-exclusive, "
        "non-transferable, revocable license to use the deliverables solely for Customer's "
        "internal business purposes during the term of this Agreement.",
    )
    _add_paragraph(
        doc,
        "3.3 Upon termination or expiration of this Agreement, Customer's license to the "
        "deliverables shall immediately terminate and Customer shall cease all use thereof.",
    )

    # 4. Warranties — deviates: as-is with no conformance warranty
    _add_heading(doc, "4. Warranties", level=1)
    _add_paragraph(
        doc,
        "4.1 Vendor warrants that it has the authority to enter into this Agreement and that "
        "the services will be performed by qualified personnel.",
    )
    _add_paragraph(
        doc,
        "4.2 EXCEPT AS EXPRESSLY SET FORTH IN SECTION 4.1, ALL SERVICES AND DELIVERABLES "
        "ARE PROVIDED \"AS IS\" WITHOUT WARRANTY OF ANY KIND, WHETHER EXPRESS, IMPLIED, OR "
        "STATUTORY, INCLUDING BUT NOT LIMITED TO WARRANTIES OF MERCHANTABILITY, FITNESS FOR "
        "A PARTICULAR PURPOSE, TITLE, AND NON-INFRINGEMENT.",
    )

    # 5. Termination — deviates: no Customer termination for convenience, high penalties
    _add_heading(doc, "5. Term and Termination", level=1)
    _add_paragraph(
        doc,
        "5.1 This Agreement shall commence on the Effective Date and continue for an initial "
        "term of twenty-four (24) months (the \"Initial Term\").",
    )
    _add_paragraph(
        doc,
        "5.2 Either party may terminate this Agreement for material breach upon sixty (60) "
        "days' written notice if such breach remains uncured.",
    )
    _add_paragraph(
        doc,
        "5.3 In the event Customer terminates this Agreement prior to the expiration of the "
        "Initial Term for any reason other than Vendor's uncured material breach, Customer "
        "shall pay Vendor a termination fee equal to one hundred percent (100%) of the remaining "
        "fees for the balance of the Initial Term.",
    )
    _add_paragraph(
        doc,
        "5.4 Vendor may terminate this Agreement for convenience upon thirty (30) days' "
        "written notice.",
    )

    # 6. Data Protection — deviates: weak notification, no data return, analytics use
    _add_heading(doc, "6. Data Protection", level=1)
    _add_paragraph(
        doc,
        "6.1 Vendor shall implement commercially reasonable security measures to protect "
        "Customer Data in its possession.",
    )
    _add_paragraph(
        doc,
        "6.2 In the event of a security incident involving Customer Data, Vendor shall notify "
        "Customer within thirty (30) business days of discovering such incident.",
    )
    _add_paragraph(
        doc,
        "6.3 Vendor may use aggregated and anonymized Customer Data for benchmarking, "
        "analytics, product improvement, and marketing purposes.",
    )
    _add_paragraph(
        doc,
        "6.4 Upon termination, Vendor shall retain Customer Data for a period of one hundred "
        "eighty (180) days, after which it may be deleted at Vendor's discretion. Customer may "
        "request a copy of its data during such period, subject to Vendor's standard data "
        "export fees.",
    )

    # 7. Confidentiality — deviates: 1-year survival, no need-to-know restriction
    _add_heading(doc, "7. Confidentiality", level=1)
    _add_paragraph(
        doc,
        "7.1 Each party agrees to maintain the confidentiality of the other party's "
        "Confidential Information using commercially reasonable efforts.",
    )
    _add_paragraph(
        doc,
        "7.2 The confidentiality obligations under this Section shall survive for a period "
        "of one (1) year following the termination or expiration of this Agreement.",
    )
    _add_paragraph(
        doc,
        "7.3 Vendor may share Customer's Confidential Information with its affiliates, "
        "subcontractors, and advisors as Vendor deems necessary for the performance of "
        "its obligations under this Agreement.",
    )

    # 8. Governing Law — acceptable (same US jurisdiction)
    _add_heading(doc, "8. Governing Law", level=1)
    _add_paragraph(
        doc,
        "8.1 This Agreement shall be governed by the laws of the State of California "
        "without regard to conflict of laws principles.",
    )
    _add_paragraph(
        doc,
        "8.2 Any dispute arising under this Agreement shall be resolved by binding "
        "arbitration administered by JAMS in San Francisco, California.",
    )

    # 9. Assignment — deviates: unrestricted Vendor assignment
    _add_heading(doc, "9. Assignment", level=1)
    _add_paragraph(
        doc,
        "9.1 Vendor may assign this Agreement or any of its rights or obligations hereunder "
        "to any affiliate or successor entity without Customer's consent.",
    )
    _add_paragraph(
        doc,
        "9.2 Customer may not assign this Agreement without Vendor's prior written consent.",
    )

    # 10. Insurance — deviates: minimal coverage
    _add_heading(doc, "10. Insurance", level=1)
    _add_paragraph(
        doc,
        "10.1 Vendor maintains Commercial General Liability insurance of $500,000 per "
        "occurrence and Professional Liability insurance of $500,000 per occurrence. "
        "Vendor does not currently maintain Cyber Liability insurance.",
    )
    _add_paragraph(
        doc,
        "10.2 Vendor shall provide certificates of insurance upon Customer's written request.",
    )

    # General provisions
    _add_heading(doc, "11. General Provisions", level=1)
    _add_paragraph(
        doc,
        "11.1 Entire Agreement. This Agreement, together with all SOWs, constitutes the "
        "entire agreement between the parties.",
    )
    _add_paragraph(
        doc,
        "11.2 Amendments. No amendment to this Agreement shall be effective unless in "
        "writing and signed by both parties.",
    )
    _add_paragraph(
        doc,
        "11.3 Force Majeure. Neither party shall be liable for any failure or delay in "
        "performance due to causes beyond its reasonable control.",
    )

    # Signature block
    _add_heading(doc, "IN WITNESS WHEREOF", level=1)
    _add_paragraph(
        doc,
        "The parties have executed this Agreement as of the Effective Date.",
    )
    _add_paragraph(doc, "")
    _add_paragraph(doc, "TECHSERV SOLUTIONS, LLC")
    _add_paragraph(doc, "By: _________________________")
    _add_paragraph(doc, "Name: Robert Chen")
    _add_paragraph(doc, "Title: CEO")
    _add_paragraph(doc, "")
    _add_paragraph(doc, "PINNACLE ENTERPRISES, INC.")
    _add_paragraph(doc, "By: _________________________")
    _add_paragraph(doc, "Name: Sarah Martinez")
    _add_paragraph(doc, "Title: VP of Procurement")

    output_path = SAMPLE_DIR / "sample_vendor_contract.docx"
    doc.save(str(output_path))
    print(f"Generated: {output_path}")


if __name__ == "__main__":
    SAMPLE_DIR.mkdir(parents=True, exist_ok=True)
    generate_saas_contract()
    generate_vendor_contract()
    print("Done.")
