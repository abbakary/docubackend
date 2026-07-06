from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from app.config import settings
from app.core.security import hash_password
from app.models.ai import AIModel, AISuggestion
from app.models.asset import Asset, Department
from app.models.compliance import ComplianceRule
from app.models.document import Document
from app.models.notification import Notification
from app.models.relationship import AssetRelationship, Dependency
from app.models.task import Task
from app.models.user import User
from app.services.ai_service import generate_suggestions, run_compliance_checks


def seed_database(db: Session) -> None:
    if db.query(User).first():
        return

    # 1. Users
    users = [
        User(email="admin@institution.gov", name="John Administrator", role="admin",
             department="IT Department", hashed_password=hash_password(settings.demo_password)),
        User(email="officer@institution.gov", name="Sarah Intelligence", role="asset_manager",
             department="Asset Management", hashed_password=hash_password(settings.demo_password)),
        User(email="auditor@institution.gov", name="Mike Auditor", role="viewer",
             department="Internal Audit", hashed_password=hash_password(settings.demo_password)),
        User(email="admin@company.com", name="John Administrator", role="admin",
             department="IT Management", hashed_password=hash_password(settings.demo_password)),
        User(email="manager@company.com", name="Sarah Manager", role="asset_manager",
             department="Asset Management", hashed_password=hash_password(settings.demo_password)),
        User(email="operator@company.com", name="Mike Operator", role="operator",
             department="Operations", hashed_password=hash_password(settings.demo_password)),
        User(email="viewer@company.com", name="Emily Viewer", role="viewer",
             department="Finance", hashed_password=hash_password(settings.demo_password)),
    ]
    db.add_all(users)
    db.flush()

    # 2. Departments
    depts = [
        Department(name="IT Department", code="IT", asset_count=18),
        Department(name="Administration", code="ADM", asset_count=10),
        Department(name="Operations", code="OPS", asset_count=14),
        Department(name="Finance", code="FIN", asset_count=2),
    ]
    db.add_all(depts)

    # 3. 42 Diverse Enterprise Assets
    assets_data = [
        # IT Equipment (1-10)
        ("Dell PowerEdge Server A", "SRV-2024-001", "IT Equipment", "IT Department", 15000, -1.2921, 36.8219),
        ("Dell PowerEdge Server B", "SRV-2024-002", "IT Equipment", "IT Department", 15000, -1.2922, 36.8220),
        ("Dell PowerEdge Server C (Backup)", "SRV-2024-003", "IT Equipment", "IT Department", 15000, -1.2923, 36.8221),
        ("Main Oracle Database Server", "DB-2024-001", "IT Equipment", "IT Department", 25000, -1.2920, 36.8218),
        ("Replicated Database Host", "DB-2024-002", "IT Equipment", "IT Department", 25000, -1.2919, 36.8217),
        ("Storage Area Network (SAN) Unit", "SAN-2024-001", "IT Equipment", "IT Department", 45000, -1.2921, 36.8219),
        ("Enterprise NAS Storage", "NAS-2024-001", "IT Equipment", "IT Department", 18000, -1.2924, 36.8222),
        ("Kubernetes Cluster Node 1", "K8S-2024-001", "IT Equipment", "IT Department", 9500, -1.2921, 36.8219),
        ("Kubernetes Cluster Node 2", "K8S-2024-002", "IT Equipment", "IT Department", 9500, -1.2922, 36.8220),
        ("Developer Workstation Pro 1", "DEV-2024-001", "IT Equipment", "IT Department", 3200, -1.2925, 36.8222),

        # Networking (11-20)
        ("Cisco Core Switch 9500", "NET-2024-001", "Networking", "IT Department", 12000, -1.2921, 36.8219),
        ("Cisco Distribution Switch A", "NET-2024-002", "Networking", "IT Department", 8000, -1.2922, 36.8220),
        ("Cisco Distribution Switch B", "NET-2024-003", "Networking", "IT Department", 8000, -1.2923, 36.8221),
        ("Fortinet Enterprise Firewall A", "FW-2024-001", "Networking", "IT Department", 14000, -1.2921, 36.8219),
        ("Fortinet Enterprise Firewall B", "FW-2024-002", "Networking", "IT Department", 14000, -1.2920, 36.8218),
        ("F5 Big-IP Load Balancer", "LB-2024-001", "Networking", "IT Department", 22000, -1.2919, 36.8217),
        ("HP Aruba Wi-Fi Controller", "WIFI-2024-001", "Networking", "IT Department", 6000, -1.2924, 36.8222),
        ("Aruba Access Point GF", "AP-2024-001", "Networking", "IT Department", 450, -1.2925, 36.8223),
        ("Aruba Access Point 1F", "AP-2024-002", "Networking", "IT Department", 450, -1.2926, 36.8224),
        ("Aruba Access Point 2F", "AP-2024-003", "Networking", "IT Department", 450, -1.2927, 36.8225),

        # Power Equipment (21-25)
        ("APC Smart-UPS 10kVA A", "UPS-2024-001", "Power Equipment", "IT Department", 6500, -1.2921, 36.8219),
        ("APC Smart-UPS 10kVA B", "UPS-2024-002", "Power Equipment", "IT Department", 6500, -1.2922, 36.8220),
        ("Caterpillar 500kVA Diesel Generator", "GEN-2024-001", "Power Equipment", "Operations", 45000, -1.2932, 36.8235),
        ("Intelligent PDU Rack A1", "PDU-2024-001", "Power Equipment", "IT Department", 1200, -1.2921, 36.8219),
        ("Intelligent PDU Rack A2", "PDU-2024-002", "Power Equipment", "IT Department", 1200, -1.2922, 36.8220),

        # Security & Facility (26-30)
        ("CCTV NVR Recording Station", "SEC-2024-001", "Security", "Operations", 7500, -1.2920, 36.8218),
        ("Biometric Access Control Hub", "SEC-2024-002", "Security", "Operations", 4200, -1.2918, 36.8216),
        ("Facility FM200 Gas Suppression System", "FAC-2024-001", "Security", "Operations", 19500, -1.2921, 36.8219),
        ("Datacenter HVAC Inverter AC 1", "HVAC-2024-001", "HVAC Equipment", "Operations", 8800, -1.2920, 36.8218),
        ("Datacenter HVAC Inverter AC 2", "HVAC-2024-002", "HVAC Equipment", "Operations", 8800, -1.2922, 36.8220),

        # Vehicles (31-35)
        ("Toyota Land Cruiser Operations", "VEH-2024-001", "Vehicle", "Operations", 85000, -1.2930, 36.8230),
        ("Ford Ranger Support Van", "VEH-2024-002", "Vehicle", "Operations", 42000, -1.2931, 36.8231),
        ("Toyota Hiace Staff Shuttle", "VEH-2024-003", "Vehicle", "Administration", 35000, -1.2925, 36.8222),
        ("Nissan Navara Patrol Vehicle", "VEH-2024-004", "Vehicle", "Operations", 38000, -1.2932, 36.8232),
        ("Mitsubishi Outlander Dispatch", "VEH-2024-005", "Vehicle", "Administration", 29000, -1.2926, 36.8223),

        # Office Equipment & Furniture (36-40)
        ("HP LaserJet Enterprise Flow", "PRT-2024-001", "Office Equipment", "Administration", 3200, -1.2925, 36.8222),
        ("Epson Interactive Projector 4K", "PROJ-2024-001", "Office Equipment", "Administration", 1800, -1.2926, 36.8223),
        ("Boardroom Executive Table", "FUR-2024-001", "Furniture", "Administration", 4500, -1.2925, 36.8222),
        ("Reception Leather Sofa Set", "FUR-2024-002", "Furniture", "Administration", 2800, -1.2924, 36.8221),
        ("Ergonomic Task Chairs (Batch of 20)", "FUR-2024-003", "Furniture", "Administration", 5200, -1.2927, 36.8224),

        # Software License (41-42)
        ("Microsoft Active Directory Domain Controller License", "LIC-2024-001", "Software License", "IT Department", 15000, -1.2921, 36.8219),
        ("VMware vSphere Enterprise Plus Cluster License", "LIC-2024-002", "Software License", "IT Department", 35000, -1.2921, 36.8219),
    ]

    assets = []
    for name, serial, cat, dept, val, lat, lng in assets_data:
        a = Asset(
            name=name, serial_number=serial, category=cat, department=dept,
            status="active", value=val, purchase_date=datetime.utcnow() - timedelta(days=400),
            lat=lat, lng=lng,
        )
        db.add(a)
        assets.append(a)
    db.flush()

    # Find helper variables to map relationships and documents precisely
    asset_by_name = {a.name: a for a in assets}
    admin = users[0]

    # 4. 25 Documents Supporting AI Classifier & Expiry Auditing
    docs_data = [
        # IT Servers warranties and invoices
        ("Dell PowerEdge Server A", "Dell Server Warranty A", "warranty", 365, "active"),
        ("Dell PowerEdge Server A", "Server Purchase Invoice A", "invoice", None, "active"),
        ("Dell PowerEdge Server B", "Dell Server Warranty B", "warranty", 120, "active"),
        ("Dell PowerEdge Server B", "Server Purchase Invoice B", "invoice", None, "active"),
        ("Dell PowerEdge Server C (Backup)", "Server C Backup License", "warranty", -15, "expired"), # EXPIRED
        ("Main Oracle Database Server", "Oracle Enterprise Database Agreement", "warranty", 500, "active"),
        ("Main Oracle Database Server", "Oracle Database Purchase Invoice", "invoice", None, "active"),
        ("Replicated Database Host", "Replicated Database Host Invoice", "invoice", None, "active"),
        ("Storage Area Network (SAN) Unit", "Enterprise SAN Support Contract", "warranty", -45, "expired"), # EXPIRED
        ("Enterprise NAS Storage", "Enterprise NAS Purchase Invoice", "invoice", None, "active"),

        # Networking documentation
        ("Cisco Core Switch 9500", "Cisco SmartNet Warranty", "warranty", 730, "active"),
        ("Cisco Core Switch 9500", "Core Switch Purchase Invoice", "invoice", None, "active"),
        ("Fortinet Enterprise Firewall A", "FortiGate Protection Contract A", "warranty", 90, "active"),
        ("Fortinet Enterprise Firewall B", "FortiGate Protection Contract B", "warranty", -2, "expired"), # EXPIRED

        # Power systems
        ("APC Smart-UPS 10kVA A", "UPS Battery Maintenance Report", "maintenance", 180, "active"),
        ("Caterpillar 500kVA Diesel Generator", "Diesel Generator Maintenance Log", "maintenance", 240, "active"),

        # Vehicles insurance & maintenance
        ("Toyota Land Cruiser Operations", "Land Cruiser Premium Insurance", "insurance", -30, "expired"), # EXPIRED
        ("Toyota Land Cruiser Operations", "Land Cruiser Maintenance Log", "maintenance", 60, "active"),
        ("Ford Ranger Support Van", "Ford Ranger Commercial Insurance", "insurance", 200, "active"),
        ("Toyota Hiace Staff Shuttle", "Hiace Transport Insurance", "insurance", 180, "active"),
        ("Nissan Navara Patrol Vehicle", "Navara Patrol Insurance", "insurance", 15, "active"),
        ("Mitsubishi Outlander Dispatch", "Outlander Fleet Insurance", "insurance", -12, "expired"), # EXPIRED

        # Office and Security
        ("HP LaserJet Enterprise Flow", "HP LaserJet Invoice", "invoice", None, "active"),
        ("Facility FM200 Gas Suppression System", "Gas Suppression Certification", "warranty", 320, "active"),
        ("CCTV NVR Recording Station", "Security System Setup Invoice", "invoice", None, "active"),
    ]

    docs = []
    for asset_name, doc_name, doc_type, offset_days, status in docs_data:
        asset_obj = asset_by_name.get(asset_name)
        if asset_obj:
            expiry = None
            if offset_days is not None:
                expiry = datetime.utcnow() + timedelta(days=offset_days)
            
            d = Document(
                asset_id=asset_obj.id,
                name=doc_name,
                type=doc_type,
                file_path=f"/documents/{doc_type}-{asset_obj.serial_number}.html",
                file_size=18432 + (len(doc_name) * 128),
                mime_type="text/html",
                uploaded_by=admin.id,
                ai_classified=True,
                ai_confidence=95.0 + (len(doc_name) % 5),
                expiry_date=expiry,
                status=status
            )
            db.add(d)
            docs.append(d)
    db.flush()

    # 5. 15 Topological Dependency Linkages (including a circular network loop!)
    dep_relationships = [
        # (Source Asset, Target Asset, Type, Criticality, Description)
        ("Cisco Core Switch 9500", "Dell PowerEdge Server A", "network", "critical", "Core Switch handles host cabinet A network frames"),
        ("Cisco Core Switch 9500", "Dell PowerEdge Server B", "network", "critical", "Core Switch handles host cabinet B network frames"),
        ("Cisco Core Switch 9500", "Main Oracle Database Server", "network", "critical", "Hosts DB connection route through switch port 24"),
        ("Dell PowerEdge Server A", "Main Oracle Database Server", "hard", "critical", "Server A processes transactions directly to the Oracle DB host"),
        ("Dell PowerEdge Server B", "Replicated Database Host", "soft", "high", "Fallback connection if Main Oracle Database is unreachable"),
        ("APC Smart-UPS 10kVA A", "Cisco Core Switch 9500", "power", "critical", "UPS provides emergency battery backup to switch rack A"),
        ("APC Smart-UPS 10kVA B", "Cisco Core Switch 9500", "power", "critical", "Secondary redundant power line into core switch"),
        ("Caterpillar 500kVA Diesel Generator", "APC Smart-UPS 10kVA A", "power", "high", "Automatic diesel backup supports UPS A in extended blackouts"),
        ("Fortinet Enterprise Firewall A", "Cisco Core Switch 9500", "network", "critical", "Firewall maps verified WAN tunnels to switch core"),
        ("F5 Big-IP Load Balancer", "Fortinet Enterprise Firewall A", "network", "critical", "Load balancer forwards inbound web traffic through Firewall A"),
        ("Facility FM200 Gas Suppression System", "Dell PowerEdge Server A", "hard", "high", "Fire suppression safety system protects Datacenter Rack A"),
        ("Datacenter HVAC Inverter AC 1", "Dell PowerEdge Server A", "hard", "high", "Cooling module keeps system A running inside thermal bounds"),
        ("VMware vSphere Enterprise Plus Cluster License", "Dell PowerEdge Server A", "hard", "critical", "Hypervisor layers require valid license validation keys"),
        
        # Circular Loop creation (creating A -> B -> A to test DFS cycles)
        ("Cisco Distribution Switch A", "Cisco Distribution Switch B", "network", "critical", "Distribution trunk A links to distribution Switch B"),
        ("Cisco Distribution Switch B", "Cisco Distribution Switch A", "network", "critical", "Distribution trunk B loops back to Switch A directly"),
    ]

    for src_name, tgt_name, dep_type, criticality, desc in dep_relationships:
        src_asset = asset_by_name.get(src_name)
        tgt_asset = asset_by_name.get(tgt_name)
        if src_asset and tgt_asset:
            db.add(AssetRelationship(
                parent_asset_id=src_asset.id, child_asset_id=tgt_asset.id,
                parent_asset_name=src_asset.name, child_asset_name=tgt_asset.name,
                relationship_type="dependency", confidence=94, created_by=admin.id, ai_suggested=True,
            ))
            db.add(Dependency(
                source_asset_id=src_asset.id, target_asset_id=tgt_asset.id,
                source_asset_name=src_asset.name, target_asset_name=tgt_asset.name,
                dependency_type=dep_type, criticality=criticality,
                description=desc,
            ))

    # 6. Compliance Audits and Rules
    db.add_all([
        ComplianceRule(
            name="IT Equipment Documentation",
            description="All core IT Servers must possess valid Warranty agreements and Purchase Invoice records.",
            required_documents="warranty,invoice",
            asset_categories="IT Equipment",
            severity="high",
        ),
        ComplianceRule(
            name="Networking Security Rule",
            description="Core networking items require valid active warrant contracts to assure vendor support during emergency outages.",
            required_documents="warranty",
            asset_categories="Networking",
            severity="critical",
        ),
        ComplianceRule(
            name="Emergency Power Maintenance",
            description="Power supplies (UPS and generator units) require up-to-date physical maintenance records.",
            required_documents="maintenance",
            asset_categories="Power Equipment",
            severity="critical",
        ),
        ComplianceRule(
            name="Vehicle Road Safety Compliance",
            description="All fleet vehicles must hold valid commercial insurance certifications.",
            required_documents="insurance",
            asset_categories="Vehicle",
            severity="critical",
        ),
    ])

    # 7. AI Models Setup
    db.add_all([
        AIModel(name="Document Classifier", type="classification", status="active", accuracy=97.8, version="2.5.0",
                training_data_count=2845, description="Deep Learning OCR + semantic classification for uploaded asset sheets"),
        AIModel(name="Relationship Detector", type="relationship", status="active", accuracy=94.2, version="1.8.0",
                training_data_count=1920, description="Infers topological dependencies by reviewing network activity metadata"),
        AIModel(name="Compliance Analyzer", type="anomaly", status="active", accuracy=96.5, version="1.6.0",
                training_data_count=1240, description="Audits active asset inventories against compliance constraints"),
    ])

    # 8. Tasks assign
    db.add(Task(
        title="Resolve Seeding Compliance Alerts", description="Renew expired vehicle fleet insurances and server warranties flagged by the AI Compliance Analyzer",
        status="in_progress", priority="high", assignee_id=users[1].id, assignee_name=users[1].name,
        due_date=datetime.utcnow() + timedelta(days=5), progress=20, category="Compliance Auditing",
    ))

    # 9. Initial Notification
    db.add(Notification(
        user_id=admin.id, type="ai_suggestion", title="New AI Compliance Warnings",
        message="AI compliance scanning has flagged expired warranties and vehicle insurances in your registry.", priority="high",
        link="/compliance", is_read=False,
    ))

    db.commit()
    run_compliance_checks(db)
    generate_suggestions(db)
