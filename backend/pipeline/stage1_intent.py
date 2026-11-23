from typing import Dict, List, Optional
import re

from backend.models.schemas import IntentOutput


DOMAIN_PROFILES: Dict[str, Dict[str, object]] = {
    "task_manager": {
        "name": "TaskFlow",
        "roles": ["Admin", "Manager", "Member"],
        "features": ["task creation", "assignments", "due dates", "priorities", "comments", "notifications", "projects", "teams"],
        "entities": ["Users", "Projects", "Tasks", "Comments", "Teams", "Notifications"],
        "target": "teams and project groups",
    },
    "ecommerce": {
        "name": "ShopNest",
        "roles": ["Admin", "Customer", "Vendor", "SupportAgent"],
        "features": ["product catalog", "shopping cart", "checkout", "payments", "order tracking", "discounts", "reviews", "inventory"],
        "entities": ["Users", "Products", "Categories", "Carts", "Orders", "OrderItems", "Payments", "Reviews", "Inventory"],
        "target": "buyers, sellers, and administrators",
    },
    "hospital_management": {
        "name": "CareSync",
        "roles": ["Admin", "Doctor", "Nurse", "Receptionist", "Patient"],
        "features": ["patient records", "appointments", "prescriptions", "medical history", "billing", "lab results", "bed management"],
        "entities": ["Users", "Patients", "Doctors", "Appointments", "MedicalRecords", "Prescriptions", "Departments", "Rooms", "BillingRecords"],
        "target": "hospitals, clinics, and medical staff",
    },
    "school_management": {
        "name": "LearnHub",
        "roles": ["Admin", "Teacher", "Student", "Parent"],
        "features": ["classes", "courses", "enrollments", "assignments", "grades", "attendance", "timetables", "announcements"],
        "entities": ["Users", "Students", "Teachers", "Courses", "Classes", "Enrollments", "Assignments", "Submissions", "Grades", "Attendance", "Timetables"],
        "target": "schools, teachers, students, and parents",
    },
    "crm": {
        "name": "SalesPilot",
        "roles": ["Admin", "SalesRep", "Manager", "Viewer"],
        "features": ["contacts", "leads", "pipelines", "activity logs", "follow-ups", "notes", "analytics"],
        "entities": ["Users", "Contacts", "Leads", "Deals", "Pipelines", "Activities", "Notes"],
        "target": "sales and customer success teams",
    },
    "booking": {
        "name": "BookFlow",
        "roles": ["Admin", "Staff", "Customer"],
        "features": ["availability", "booking", "schedules", "reminders", "payments"],
        "entities": ["Users", "Services", "Bookings", "AvailabilitySlots", "Payments"],
        "target": "customers and front-desk staff",
    },
    "finance": {
        "name": "LedgerPro",
        "roles": ["Admin", "Accountant", "Viewer"],
        "features": ["transactions", "budgets", "reports", "invoices", "exports"],
        "entities": ["Users", "Accounts", "Transactions", "Budgets", "Invoices", "Reports"],
        "target": "finance teams and business owners",
    },
    "social": {
        "name": "Connectly",
        "roles": ["Admin", "User", "Moderator"],
        "features": ["profiles", "posts", "feeds", "likes", "comments", "follows", "messages"],
        "entities": ["Users", "Profiles", "Posts", "Comments", "Follows", "Messages"],
        "target": "communities and social groups",
    },
    "default": {
        "name": "AI Requirement-to-Software BluePrint Generator",
        "roles": ["Admin", "User"],
        "features": ["authentication", "dashboard", "management"],
        "entities": ["Users"],
        "target": "general users",
    },
}


# ---------------------------------------------------------------------------
# Non-Functional Requirements by domain
# ---------------------------------------------------------------------------
_DOMAIN_NFRS: Dict[str, Dict[str, List[str]]] = {
    "task_manager": {
        "security": ["JWT Authentication", "Role Based Access Control", "HTTPS Enforcement"],
        "performance": ["Pagination", "Response Caching", "Lazy Loading"],
        "reliability": ["Validation Engine", "Error Handling", "Input Sanitization"],
        "domain": ["Real-time Notifications", "Audit Logging", "Email Alerts"],
    },
    "ecommerce": {
        "security": ["JWT Authentication", "Payment Data Encryption (PCI-DSS)", "HTTPS Enforcement", "CSRF Protection"],
        "performance": ["Product Search Indexing", "Redis Caching", "Pagination", "CDN for Assets"],
        "reliability": ["Idempotent Payments", "Inventory Consistency", "Order State Machine"],
        "domain": ["Payment Security", "Inventory Consistency", "Fraud Detection"],
    },
    "hospital_management": {
        "security": ["JWT Authentication", "Role Based Access Control", "HIPAA-Style Data Protection", "Encrypted Medical Records"],
        "performance": ["Pagination", "Record Caching", "Indexed Patient Search"],
        "reliability": ["High Availability", "Backup & Recovery", "Audit Trails", "Error Handling"],
        "domain": ["Data Protection", "Audit Trails", "Emergency Access Protocols"],
    },
    "school_management": {
        "security": ["JWT Authentication", "Role Based Access Control", "Student Data Privacy"],
        "performance": ["Pagination", "Grade Report Caching", "Bulk Attendance Upload"],
        "reliability": ["Validation Engine", "Grade Integrity Checks", "Error Handling"],
        "domain": ["Attendance Tracking", "Grade Integrity", "Parent Notification System"],
    },
    "crm": {
        "security": ["JWT Authentication", "Role Based Access Control", "Data Encryption"],
        "performance": ["Lead Search Indexing", "Pipeline Caching", "Pagination"],
        "reliability": ["Audit Logging", "Activity Tracking", "Error Handling"],
        "domain": ["Lead Deduplication", "Pipeline Integrity", "Sales Analytics"],
    },
    "booking": {
        "security": ["JWT Authentication", "Payment Data Encryption", "HTTPS Enforcement"],
        "performance": ["Real-time Availability Checks", "Caching", "Pagination"],
        "reliability": ["Booking Conflict Prevention", "Idempotent Booking", "Error Handling"],
        "domain": ["Double-Booking Prevention", "Reminder Notifications", "Cancellation Policy"],
    },
    "finance": {
        "security": ["JWT Authentication", "Role Based Access Control", "Financial Data Encryption"],
        "performance": ["Report Caching", "Transaction Indexing", "Pagination"],
        "reliability": ["Audit Logging", "Double-Entry Validation", "Data Backup"],
        "domain": ["Regulatory Compliance", "Audit Trail", "Financial Report Integrity"],
    },
    "social": {
        "security": ["JWT Authentication", "Content Moderation", "HTTPS Enforcement", "Rate Limiting"],
        "performance": ["Feed Caching", "Real-time Messaging Support", "Infinite Scroll / Pagination"],
        "reliability": ["Error Handling", "Content Delivery Network", "Media Compression"],
        "domain": ["Real-time Messaging", "Content Moderation", "Follow/Feed Integrity"],
    },
    "default": {
        "security": ["JWT Authentication", "Role Based Access Control", "HTTPS Enforcement"],
        "performance": ["Pagination", "Caching"],
        "reliability": ["Validation Engine", "Error Handling"],
        "domain": [],
    },
}


# ---------------------------------------------------------------------------
# Architecture Recommendations by domain
# ---------------------------------------------------------------------------
_DOMAIN_ARCH: Dict[str, Dict[str, str]] = {
    "task_manager": {
        "frontend": "React + TypeScript",
        "backend": "FastAPI (Python)",
        "database": "PostgreSQL",
        "authentication": "JWT",
        "caching": "Redis",
        "realtime": "WebSockets",
        "deployment": "Docker + Cloud Run",
    },
    "ecommerce": {
        "frontend": "React + TypeScript",
        "backend": "FastAPI (Python)",
        "database": "PostgreSQL",
        "authentication": "JWT",
        "caching": "Redis",
        "payment_gateway": "Stripe",
        "search": "Elasticsearch",
        "storage": "S3-compatible Object Storage",
    },
    "hospital_management": {
        "frontend": "React + TypeScript",
        "backend": "FastAPI (Python)",
        "database": "PostgreSQL with Encryption",
        "authentication": "JWT + MFA",
        "caching": "Redis",
        "audit_logging": "Append-only Audit Table",
        "storage": "Encrypted File Storage",
    },
    "school_management": {
        "frontend": "React + TypeScript",
        "backend": "FastAPI (Python)",
        "database": "PostgreSQL",
        "authentication": "JWT",
        "caching": "Redis",
        "notifications": "Email + SMS Gateway",
    },
    "crm": {
        "frontend": "React + TypeScript",
        "backend": "FastAPI (Python)",
        "database": "PostgreSQL",
        "authentication": "JWT",
        "caching": "Redis",
        "search": "Elasticsearch",
        "analytics": "Aggregation Pipeline",
    },
    "booking": {
        "frontend": "React + TypeScript",
        "backend": "FastAPI (Python)",
        "database": "PostgreSQL",
        "authentication": "JWT",
        "caching": "Redis",
        "payment_gateway": "Stripe",
        "notifications": "Email + SMS Gateway",
    },
    "finance": {
        "frontend": "React + TypeScript",
        "backend": "FastAPI (Python)",
        "database": "PostgreSQL",
        "authentication": "JWT + MFA",
        "caching": "Redis",
        "export": "PDF / CSV Report Generation",
        "audit_logging": "Append-only Audit Table",
    },
    "social": {
        "frontend": "React + TypeScript",
        "backend": "FastAPI (Python)",
        "database": "PostgreSQL",
        "authentication": "JWT",
        "caching": "Redis",
        "realtime": "WebSockets / Socket.IO",
        "storage": "S3-compatible Object Storage",
        "cdn": "Cloudflare CDN",
    },
    "default": {
        "frontend": "React + TypeScript",
        "backend": "FastAPI (Python)",
        "database": "PostgreSQL",
        "authentication": "JWT",
        "caching": "Redis",
    },
}


# ---------------------------------------------------------------------------
# Deployment Recommendations by domain
# ---------------------------------------------------------------------------
_DOMAIN_DEPLOY: Dict[str, Dict[str, str]] = {
    "task_manager": {
        "frontend": "Vercel",
        "backend": "Render or Railway",
        "database": "Supabase (PostgreSQL)",
        "cache": "Upstash Redis",
        "ci_cd": "GitHub Actions",
        "containers": "Docker",
    },
    "ecommerce": {
        "frontend": "Vercel",
        "backend": "AWS ECS or Railway",
        "database": "AWS RDS (PostgreSQL)",
        "cache": "AWS ElastiCache (Redis)",
        "storage": "AWS S3",
        "cdn": "CloudFront",
        "ci_cd": "GitHub Actions",
    },
    "hospital_management": {
        "frontend": "Vercel (Private Deployment)",
        "backend": "AWS ECS (HIPAA-eligible region)",
        "database": "AWS RDS Encrypted PostgreSQL",
        "cache": "AWS ElastiCache",
        "storage": "AWS S3 Encrypted",
        "ci_cd": "GitHub Actions with Security Scan",
    },
    "school_management": {
        "frontend": "Vercel",
        "backend": "Render or Railway",
        "database": "Supabase (PostgreSQL)",
        "cache": "Upstash Redis",
        "ci_cd": "GitHub Actions",
    },
    "crm": {
        "frontend": "Vercel",
        "backend": "Railway",
        "database": "Supabase (PostgreSQL)",
        "cache": "Upstash Redis",
        "ci_cd": "GitHub Actions",
    },
    "booking": {
        "frontend": "Vercel",
        "backend": "Render",
        "database": "Supabase (PostgreSQL)",
        "cache": "Upstash Redis",
        "ci_cd": "GitHub Actions",
    },
    "finance": {
        "frontend": "Vercel",
        "backend": "AWS ECS or Render",
        "database": "AWS RDS (PostgreSQL)",
        "cache": "Upstash Redis",
        "ci_cd": "GitHub Actions with Compliance Checks",
    },
    "social": {
        "frontend": "Vercel",
        "backend": "Railway or AWS ECS",
        "database": "Supabase (PostgreSQL)",
        "cache": "Upstash Redis",
        "storage": "Cloudflare R2 or AWS S3",
        "cdn": "Cloudflare CDN",
        "ci_cd": "GitHub Actions",
    },
    "default": {
        "frontend": "Vercel",
        "backend": "Render",
        "database": "Supabase (PostgreSQL)",
        "cache": "Upstash Redis",
        "ci_cd": "GitHub Actions",
    },
}


def _normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip().lower())


# ---------------------------------------------------------------------------
# Keyword weights for scored domain classification.
# ---------------------------------------------------------------------------
_DOMAIN_KEYWORDS: Dict[str, List[tuple]] = {
    # (keyword, weight)
    "task_manager": [
        ("task manager", 10), ("task management", 10),
        ("project management", 10), ("sprint planning", 10),
        ("kanban", 8), ("sprint", 8), ("backlog", 8),
        ("deadline", 7), ("due date", 7), ("assignment", 7),
        ("task", 5), ("project", 5), ("todo", 5), ("milestone", 5),
        ("teams", 3), ("team", 2),
    ],
    "social": [
        ("social network", 10), ("social media", 10), ("social platform", 10),
        ("news feed", 8), ("activity feed", 8),
        ("follow", 6), ("like", 5), ("share", 5),
        ("post", 4), ("feed", 4),
        # "comment" and "message" intentionally omitted — too ambiguous
    ],
    "hospital_management": [
        ("hospital", 10), ("clinic", 10), ("patient", 10),
        ("medical", 8), ("doctor", 8), ("nurse", 8),
    ],
    "school_management": [
        ("school", 10), ("student", 8), ("teacher", 8),
        ("attendance", 8), ("grade", 7), ("course", 6), ("class", 5),
    ],
    "ecommerce": [
        ("ecommerce", 10), ("e-commerce", 10), ("online store", 10),
        ("checkout", 8), ("cart", 8), ("shop", 6),
        ("product", 5), ("order", 5), ("payment", 5),
    ],
    "crm": [
        ("crm", 10), ("lead management", 10), ("sales pipeline", 10),
        ("lead", 7), ("pipeline", 7), ("contact", 5), ("sales", 4),
    ],
    "booking": [
        ("booking", 10), ("reservation", 10),
        ("appointment", 8), ("availability", 7), ("schedule", 5),
    ],
    "finance": [
        ("finance", 10), ("ledger", 10), ("accounting", 10),
        ("invoice", 8), ("budget", 7), ("transaction", 7),
    ],
}


def _score_domain(txt: str) -> Dict[str, int]:
    """Return a score per domain based on keyword matches in *txt*."""
    scores: Dict[str, int] = {d: 0 for d in _DOMAIN_KEYWORDS}
    for domain, kw_list in _DOMAIN_KEYWORDS.items():
        for keyword, weight in kw_list:
            if keyword in txt:
                scores[domain] += weight
    return scores


def _infer_domain(prompt: str) -> str:
    """Classify the prompt into a domain using a scored keyword approach."""
    txt = _normalize(prompt)
    scores = _score_domain(txt)
    best_domain = max(scores, key=lambda d: scores[d])
    if scores[best_domain] > 0:
        return best_domain
    return "default"


def _extract_features(prompt: str, domain: str) -> List[str]:
    txt = _normalize(prompt)
    domain_features = DOMAIN_PROFILES[domain]["features"]
    found: List[str] = []
    if domain == "task_manager" and any(keyword in txt for keyword in ["task", "tasks", "task manager", "kanban", "sprint", "project grouping"]):
        found.append("task creation")
    if domain == "hospital_management" and any(keyword in txt for keyword in ["patient", "patients", "record", "records", "medical", "secure"]):
        found.append("patient records")
    feature_keywords = {
        "authentication": ["login", "signup", "register", "auth", "password", "security"],
        "role-based access": ["role-based", "permissions", "roles", "access control"],
        "analytics": ["analytics", "dashboard", "report", "reports", "metrics"],
        "notifications": ["notification", "notifications", "reminder", "reminders", "email alert"],
        "comments": ["comment", "comments", "discussion"],
        "teams": ["team", "teams", "workspace"],
        "payments": ["payment", "payments", "billing", "subscription", "stripe"],
        "inventory": ["inventory", "stock", "warehouse"],
        "attendance": ["attendance", "presence"],
        "grades": ["grade", "grades", "mark", "marks"],
        "prescriptions": ["prescription", "prescriptions", "medication"],
        "medical history": ["medical history", "records", "patient records"],
        "orders": ["order", "orders", "checkout"],
        "lead management": ["lead", "leads", "pipeline"],
    }

    for feature in domain_features:
        if feature in txt:
            found.append(feature)
    for label, keywords in feature_keywords.items():
        if any(keyword in txt for keyword in keywords):
            found.append(label)
    if not found:
        found.extend(domain_features[:4])
    return list(dict.fromkeys(found))


def _infer_target_users(prompt: str, domain: str) -> str:
    base = str(DOMAIN_PROFILES[domain]["target"])
    txt = _normalize(prompt)
    if "enterprise" in txt or "multi-tenant" in txt:
        return f"enterprise {base}"
    if "small" in txt or "startup" in txt:
        return f"small teams and {base}"
    return base


def _infer_roles(prompt: str, domain: str) -> List[str]:
    roles = list(DOMAIN_PROFILES[domain]["roles"])
    txt = _normalize(prompt)
    if "admin" in txt and "Admin" not in roles:
        roles.insert(0, "Admin")
    return list(dict.fromkeys(roles))


def _infer_app_name(prompt: str, domain: str) -> str:
    txt = _normalize(prompt)
    prefix = str(DOMAIN_PROFILES[domain]["name"])
    if domain == "task_manager":
        if "team" in txt:
            return "TeamFlow"
        if "sprint" in txt:
            return "SprintBoard"
        return prefix
    if domain == "ecommerce":
        if "marketplace" in txt:
            return "MarketNest"
        return prefix
    if domain == "hospital_management":
        return prefix
    if domain == "school_management":
        return prefix
    if domain == "crm":
        return prefix
    if domain == "booking":
        return prefix
    if domain == "finance":
        return prefix
    if domain == "social":
        return prefix
    return "AI Requirement-to-Software BluePrint Generator"


def _infer_auth_required(prompt: str, roles: List[str], domain: str) -> bool:
    txt = _normalize(prompt)
    auth_markers = [
        "login", "signup", "register", "account", "role", "permission", "private", "secure", "authentication",
        "patient", "medical", "billing", "payment", "admin", "teacher", "student", "customer", "vendor"
    ]
    return any(marker in txt for marker in auth_markers) or len(roles) > 1 or domain in {"hospital_management", "school_management", "ecommerce", "crm", "booking", "finance", "task_manager"}


def _infer_entities(domain: str, auth_required: bool, features: List[str]) -> List[str]:
    entities = list(DOMAIN_PROFILES[domain]["entities"])
    if not auth_required and "Users" in entities:
        entities.remove("Users")
    if domain == "task_manager" and "notifications" in features and "Notifications" not in entities:
        entities.append("Notifications")
    return list(dict.fromkeys(entities))


def _generate_nfrs(domain: str, features: List[str]) -> Dict[str, List[str]]:
    """Generate domain-specific non-functional requirements."""
    profile = _DOMAIN_NFRS.get(domain, _DOMAIN_NFRS["default"])
    nfrs: Dict[str, List[str]] = {
        "security": list(profile.get("security", [])),
        "performance": list(profile.get("performance", [])),
        "reliability": list(profile.get("reliability", [])),
    }
    # Merge domain-specific extras as their own category
    domain_extras = profile.get("domain", [])
    if domain_extras:
        nfrs["domain_specific"] = list(domain_extras)
    # Feature-driven additions
    if "payments" in features and "Payment Data Encryption (PCI-DSS)" not in nfrs["security"]:
        nfrs["security"].append("Payment Security")
    if "notifications" in features:
        nfrs.setdefault("domain_specific", [])
        if "Real-time Notifications" not in nfrs["domain_specific"]:
            nfrs["domain_specific"].append("Real-time Notifications")
    return nfrs


def _generate_arch_recommendations(domain: str) -> Dict[str, str]:
    """Return domain-aware architecture recommendations."""
    return dict(_DOMAIN_ARCH.get(domain, _DOMAIN_ARCH["default"]))


def _generate_deployment_recommendations(domain: str) -> Dict[str, str]:
    """Return domain-aware deployment recommendations."""
    return dict(_DOMAIN_DEPLOY.get(domain, _DOMAIN_DEPLOY["default"]))


def extract_intent(prompt: str, llm_client: Optional[object] = None) -> IntentOutput:
    """Extract structured app intent from a free-text prompt.

    When an LLM client is available, it is used first. If it fails or is absent,
    deterministic domain heuristics produce a realistic intent object.
    """
    if llm_client is not None:
        try:
            schema_prompt = (
                "Extract intent as strict JSON with keys: app_name, app_type, core_features, "
                "target_users, auth_required, user_roles, data_entities. "
                "Only return JSON.\n\nPrompt: " + prompt
            )
            parsed = llm_client.generate_json(schema_prompt, timeout=30)
            return IntentOutput(**parsed)
        except Exception:
            pass

    domain = _infer_domain(prompt)
    features = _extract_features(prompt, domain)
    roles = _infer_roles(prompt, domain)
    auth_required = _infer_auth_required(prompt, roles, domain)
    entities = _infer_entities(domain, auth_required, features)
    nfrs = _generate_nfrs(domain, features)
    arch = _generate_arch_recommendations(domain)
    deploy = _generate_deployment_recommendations(domain)

    return IntentOutput(
        app_name=_infer_app_name(prompt, domain),
        app_type=domain,
        core_features=features,
        target_users=_infer_target_users(prompt, domain),
        auth_required=auth_required,
        user_roles=roles,
        data_entities=entities,
        non_functional_requirements=nfrs,
        architecture_recommendations=arch,
        deployment_recommendations=deploy,
    )
