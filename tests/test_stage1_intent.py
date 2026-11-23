import pytest

from backend.pipeline.stage1_intent import extract_intent


@pytest.mark.parametrize(
    "prompt, expected_name, expected_entities, expected_roles, expected_feature",
    [
        (
            "Build a team task manager with roles, kanban board, due dates, notifications, and project grouping.",
            "TeamFlow",
            ["Users", "Projects", "Tasks", "Comments", "Teams"],
            ["Admin", "Manager", "Member"],
            "task creation",
        ),
        (
            "Create an online store for handmade goods with product listings, cart, checkout, and Stripe payments.",
            "ShopNest",
            ["Users", "Products", "Categories", "Carts", "Orders"],
            ["Admin", "Customer", "Vendor"],
            "payments",
        ),
        (
            "Design a hospital management system with patients, appointments, secure records, doctors, and role-based access.",
            "CareSync",
            ["Users", "Patients", "Doctors", "Appointments", "MedicalRecords"],
            ["Admin", "Doctor", "Nurse"],
            "patient records",
        ),
        (
            "Build a school management system with students, teachers, courses, attendance, grades, and role-based access.",
            "LearnHub",
            ["Users", "Students", "Teachers", "Courses", "Classes"],
            ["Admin", "Teacher", "Student"],
            "attendance",
        ),
    ],
)
def test_intent_extraction_realistic(prompt, expected_name, expected_entities, expected_roles, expected_feature):
    intent = extract_intent(prompt)
    assert intent.app_name == expected_name
    assert intent.app_type != "other"
    assert expected_feature in intent.core_features
    assert intent.auth_required is True
    assert all(role in intent.user_roles for role in expected_roles)
    assert all(entity in intent.data_entities for entity in expected_entities)


def test_intent_missing_fields_empty_string():
    intent = extract_intent("")
    assert intent.app_name != "DemoApp"
    assert isinstance(intent.data_entities, list)
    assert len(intent.user_roles) >= 1


def test_intent_invalid_input_none():
    with pytest.raises(Exception):
        extract_intent(None)


def test_intent_edge_case_long_prompt():
    long_prompt = "task " * 500
    intent = extract_intent(long_prompt)
    assert intent.app_type == "task_manager"
    assert "task creation" in intent.core_features


# ---------------------------------------------------------------------------
# Task 4 & 5 — task_manager classification tests (preserved from original)
# ---------------------------------------------------------------------------

def test_task_manager_bug_report_prompt():
    """Exact prompt from the bug report must produce task_manager, not social."""
    prompt = (
        "Build a task management app for teams with roles, projects, "
        "tasks, comments, deadlines, and notifications."
    )
    intent = extract_intent(prompt)
    assert intent.app_type == "task_manager", (
        f"Expected 'task_manager' but got '{intent.app_type}'. "
        "'comments' in the prompt must not trigger the social blueprint."
    )
    assert intent.app_name == "TeamFlow"
    expected_entities = {"Users", "Projects", "Tasks", "Comments", "Notifications"}
    assert expected_entities.issubset(
        set(intent.data_entities)
    ), f"Missing entities. Got: {intent.data_entities}"


@pytest.mark.parametrize("keyword", ["task", "project", "deadline", "sprint", "assignment"])
def test_task_manager_exact_keyword_classification(keyword):
    """Each priority keyword alone must be sufficient to select task_manager."""
    intent = extract_intent(f"I need an app that helps me manage {keyword}s for my team.")
    assert intent.app_type == "task_manager", (
        f"Keyword '{keyword}' failed to select task_manager. Got: {intent.app_type}"
    )


@pytest.mark.parametrize("social_word,task_word", [
    ("comments", "tasks"),
    ("message", "project"),
    ("message", "deadline"),
    ("comment", "sprint"),
    ("post", "task"),
])
def test_task_manager_never_falls_through_to_social(social_word, task_word):
    """Prompts with incidental social words must not select the social blueprint
    when strong task-manager keywords are also present."""
    prompt = (
        f"Build a team app for managing {task_word}s with {social_word}s, "
        "roles, deadlines, and notifications."
    )
    intent = extract_intent(prompt)
    assert intent.app_type == "task_manager", (
        f"'{social_word}' caused fall-through to '{intent.app_type}' "
        f"even though '{task_word}' was present."
    )
    assert intent.app_type != "social"


def test_task_manager_app_name_teamflow():
    """Prompts mentioning 'team' should yield app_name=TeamFlow."""
    intent = extract_intent("Build a task manager for teams with projects and deadlines.")
    assert intent.app_type == "task_manager"
    assert intent.app_name == "TeamFlow"


def test_task_manager_app_name_sprintboard():
    """Prompts mentioning 'sprint' (without 'team') should yield SprintBoard."""
    intent = extract_intent("Build a sprint tracking app with backlog and kanban.")
    assert intent.app_type == "task_manager"
    assert intent.app_name == "SprintBoard"


def test_task_manager_entities_include_notifications():
    """When 'notifications' is mentioned the Notifications entity must appear."""
    intent = extract_intent(
        "Create a project management tool with tasks, deadlines, and notifications for the team."
    )
    assert intent.app_type == "task_manager"
    assert "Notifications" in intent.data_entities


def test_task_manager_roles_present():
    """task_manager domain must always have at least Admin, Manager, Member roles."""
    intent = extract_intent(
        "Build a task management app for teams with roles, projects, and deadlines."
    )
    assert intent.app_type == "task_manager"
    for role in ["Admin", "Manager", "Member"]:
        assert role in intent.user_roles, f"Missing role: {role}"


# ---------------------------------------------------------------------------
# NEW: Non-Functional Requirements tests
# ---------------------------------------------------------------------------

def test_nfr_generated_for_task_manager():
    """Task manager must produce NFRs with security, performance, reliability keys."""
    intent = extract_intent("Build a team task manager with roles, projects, and deadlines.")
    nfrs = intent.non_functional_requirements
    assert isinstance(nfrs, dict)
    assert "security" in nfrs
    assert "performance" in nfrs
    assert "reliability" in nfrs
    assert len(nfrs["security"]) > 0
    assert "JWT Authentication" in nfrs["security"]


def test_nfr_generated_for_hospital():
    """Hospital domain must produce HIPAA-style data protection NFRs."""
    intent = extract_intent("Build a hospital system with patients, doctors, and appointments.")
    nfrs = intent.non_functional_requirements
    assert isinstance(nfrs, dict)
    assert "security" in nfrs
    security_str = " ".join(nfrs["security"]).lower()
    assert "hipaa" in security_str or "data protection" in security_str or "encrypted" in security_str


def test_nfr_generated_for_ecommerce():
    """E-commerce domain must include payment security in NFRs."""
    intent = extract_intent("Create an online store with checkout and Stripe payments.")
    nfrs = intent.non_functional_requirements
    assert isinstance(nfrs, dict)
    assert "security" in nfrs
    security_str = " ".join(nfrs["security"]).lower()
    assert "payment" in security_str or "pci" in security_str or "encryption" in security_str


def test_nfr_generated_for_school():
    """School domain must include grade integrity or attendance in NFRs."""
    intent = extract_intent("Build a school system with students, grades, and attendance.")
    nfrs = intent.non_functional_requirements
    assert isinstance(nfrs, dict)
    all_nfr_text = " ".join(
        item for category_items in nfrs.values() for item in category_items
    ).lower()
    assert "grade" in all_nfr_text or "attendance" in all_nfr_text


# ---------------------------------------------------------------------------
# NEW: Architecture Recommendations tests
# ---------------------------------------------------------------------------

def test_arch_recommendations_present():
    """Architecture recommendations must be a non-empty dict."""
    intent = extract_intent("Build a task management app for teams.")
    arch = intent.architecture_recommendations
    assert isinstance(arch, dict)
    assert len(arch) > 0
    assert "database" in arch
    assert "authentication" in arch


def test_arch_recommendations_task_manager_uses_postgres():
    intent = extract_intent("Build a task manager for teams.")
    arch = intent.architecture_recommendations
    db = arch.get("database", "").lower()
    assert "postgresql" in db or "postgres" in db


def test_arch_recommendations_ecommerce_has_payment_gateway():
    intent = extract_intent("Build an ecommerce store with checkout and payments.")
    arch = intent.architecture_recommendations
    arch_str = " ".join(arch.values()).lower()
    assert "stripe" in arch_str or "payment" in arch_str


def test_arch_recommendations_social_has_realtime():
    intent = extract_intent("Build a social network with posts, feeds, and messaging.")
    arch = intent.architecture_recommendations
    arch_str = " ".join(arch.values()).lower()
    assert "websocket" in arch_str or "realtime" in arch_str or "socket" in arch_str


# ---------------------------------------------------------------------------
# NEW: Deployment Recommendations tests
# ---------------------------------------------------------------------------

def test_deployment_recommendations_present():
    """Deployment recommendations must be a non-empty dict."""
    intent = extract_intent("Build a task manager for teams.")
    deploy = intent.deployment_recommendations
    assert isinstance(deploy, dict)
    assert len(deploy) > 0
    assert "frontend" in deploy
    assert "database" in deploy


def test_deployment_recommendations_frontend_is_vercel():
    """All domains should default to Vercel for the frontend."""
    intent = extract_intent("Build a task manager for teams.")
    deploy = intent.deployment_recommendations
    assert "vercel" in deploy.get("frontend", "").lower()
