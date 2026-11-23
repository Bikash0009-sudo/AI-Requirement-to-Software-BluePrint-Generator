import pytest

from backend.pipeline.stage1_intent import extract_intent
from backend.pipeline.stage2_design import generate_design, BUSINESS_APIS


def _table_map(design):
    return {table.name: table for table in design.db_tables}


def _fields(table):
    return {field.name for field in table.fields}


@pytest.mark.parametrize(
    "prompt, expected_tables, expected_field_checks, expected_roles",
    [
        (
            "Build a team task manager with roles, kanban board, due dates, notifications, and project grouping.",
            ["users", "projects", "tasks", "comments", "teams"],
            {"tasks": {"status", "priority", "deadline", "assigned_user_id", "project_id"}, "projects": {"owner_id", "status"}},
            ["Admin", "Manager", "Member"],
        ),
        (
            "Create an online store for handmade goods with product listings, cart, checkout, and Stripe payments.",
            ["users", "categories", "products", "carts", "orders", "payments"],
            {"products": {"category_id", "price_cents", "stock_quantity"}, "orders": {"payment_status", "total_cents"}},
            ["Admin", "Customer", "Vendor"],
        ),
        (
            "Design a hospital management system with patients, appointments, secure records, doctors, and role-based access.",
            ["users", "patients", "doctors", "appointments", "medical_records", "prescriptions"],
            {"appointments": {"patient_id", "doctor_id", "scheduled_at"}, "medical_records": {"patient_id", "doctor_id"}},
            ["Admin", "Doctor", "Nurse", "Receptionist", "Patient"],
        ),
        (
            "Build a school management system with students, teachers, courses, attendance, grades, and role-based access.",
            ["users", "students", "teachers", "courses", "classes", "assignments", "grades"],
            {"enrollments": {"student_id", "course_id"}, "assignments": {"course_id", "due_date"}},
            ["Admin", "Teacher", "Student", "Parent"],
        ),
    ],
)
def test_design_generates_rich_domain_blueprints(prompt, expected_tables, expected_field_checks, expected_roles):
    intent = extract_intent(prompt)
    design = generate_design(intent)

    table_map = _table_map(design)

    assert design.auth_strategy == "jwt"
    assert len(design.api_endpoints) >= len(design.db_tables) * 3
    assert len(design.ui_components) >= len(design.db_tables)
    assert len(design.relationships) >= 3
    assert len(design.access_rules) >= len(expected_roles)

    for table_name in expected_tables:
        assert table_name in table_map

    for table_name, required_fields in expected_field_checks.items():
        assert required_fields.issubset(_fields(table_map[table_name]))

    assert all(any(rule.role == role for rule in design.access_rules) for role in expected_roles)


def test_design_builds_crud_endpoints_for_each_table(task_manager_prompt):
    intent = extract_intent(task_manager_prompt)
    design = generate_design(intent)
    table_names = {table.name for table in design.db_tables}
    for table_name in table_names:
        paths = {endpoint.path for endpoint in design.api_endpoints if endpoint.path.startswith(f"/api/{table_name}")}
        assert f"/api/{table_name}" in paths
        assert f"/api/{table_name}/{{id}}" in paths


def test_ui_generation_has_rich_components(school_prompt):
    intent = extract_intent(school_prompt)
    design = generate_design(intent)
    assert any(component.name == "Login Page" or component.name == "Student Dashboard" for component in design.ui_components)
    assert any(component.type == "form" for component in design.ui_components)
    assert any("submit" in component.actions for component in design.ui_components if component.type == "form")


# ---------------------------------------------------------------------------
# NEW: Business API endpoint tests
# ---------------------------------------------------------------------------

def test_business_apis_generated_for_task_manager(task_manager_prompt):
    """Task manager should include assignment and completion business endpoints."""
    intent = extract_intent(task_manager_prompt)
    design = generate_design(intent)
    paths = {ep.path for ep in design.api_endpoints}
    assert "/api/tasks/{id}/assign" in paths
    assert "/api/tasks/{id}/complete" in paths


def test_business_apis_generated_for_ecommerce(ecommerce_prompt):
    """E-commerce should include checkout and payment processing endpoints."""
    intent = extract_intent(ecommerce_prompt)
    design = generate_design(intent)
    paths = {ep.path for ep in design.api_endpoints}
    assert "/api/orders/checkout" in paths
    assert "/api/payments/process" in paths


def test_business_apis_generated_for_hospital(hospital_prompt):
    """Hospital should include appointment booking and patient history endpoints."""
    intent = extract_intent(hospital_prompt)
    design = generate_design(intent)
    paths = {ep.path for ep in design.api_endpoints}
    assert "/api/appointments/book" in paths
    assert "/api/patients/{id}/history" in paths


def test_business_apis_generated_for_school(school_prompt):
    """School should include attendance marking and grade report endpoints."""
    intent = extract_intent(school_prompt)
    design = generate_design(intent)
    paths = {ep.path for ep in design.api_endpoints}
    assert "/api/attendance/mark" in paths
    assert "/api/grades/report" in paths


def test_business_apis_count_exceeds_crud(task_manager_prompt):
    """Total endpoint count should be more than just CRUD (5 per table)."""
    intent = extract_intent(task_manager_prompt)
    design = generate_design(intent)
    crud_count = len(design.db_tables) * 5
    assert len(design.api_endpoints) > crud_count


# ---------------------------------------------------------------------------
# NEW: Domain UI screen tests
# ---------------------------------------------------------------------------

def test_domain_screens_task_manager(task_manager_prompt):
    """Task manager should include named screens like Dashboard and Kanban Board."""
    intent = extract_intent(task_manager_prompt)
    design = generate_design(intent)
    screen_names = {c.name for c in design.ui_components}
    assert "Dashboard" in screen_names
    assert "Kanban Board" in screen_names
    assert "Task Details" in screen_names


def test_domain_screens_hospital(hospital_prompt):
    """Hospital should include Patient Dashboard and Appointments screen."""
    intent = extract_intent(hospital_prompt)
    design = generate_design(intent)
    screen_names = {c.name for c in design.ui_components}
    assert "Patient Dashboard" in screen_names
    assert "Appointments" in screen_names


def test_domain_screens_school(school_prompt):
    """School should include Student Dashboard and Attendance screen."""
    intent = extract_intent(school_prompt)
    design = generate_design(intent)
    screen_names = {c.name for c in design.ui_components}
    assert "Student Dashboard" in screen_names
    assert "Attendance" in screen_names


def test_domain_screens_ecommerce(ecommerce_prompt):
    """E-commerce should include Cart and Checkout screens."""
    intent = extract_intent(ecommerce_prompt)
    design = generate_design(intent)
    screen_names = {c.name for c in design.ui_components}
    assert "Shopping Cart" in screen_names
    assert "Checkout" in screen_names


# ---------------------------------------------------------------------------
# NEW: Workflow tests
# ---------------------------------------------------------------------------

def test_workflows_generated_for_task_manager(task_manager_prompt):
    """Task manager should produce at least one domain workflow."""
    intent = extract_intent(task_manager_prompt)
    design = generate_design(intent)
    assert len(design.workflows) >= 1
    wf = design.workflows[0]
    assert wf.name
    assert len(wf.steps) >= 3
    # Each step has step number, name, description, actor
    for step in wf.steps:
        assert step.step >= 1
        assert step.name
        assert step.actor
        assert step.description


def test_workflows_generated_for_hospital(hospital_prompt):
    """Hospital should produce a workflow with appointment flow steps."""
    intent = extract_intent(hospital_prompt)
    design = generate_design(intent)
    assert len(design.workflows) >= 1
    step_names_lower = " ".join(s.name.lower() for wf in design.workflows for s in wf.steps)
    assert "appointment" in step_names_lower or "patient" in step_names_lower


def test_api_response_schemas_are_realistic(task_manager_prompt):
    """CRUD response schemas should be realistic example objects (not flat name lists)."""
    intent = extract_intent(task_manager_prompt)
    design = generate_design(intent)
    # Find the GET /api/tasks/{id} endpoint
    task_ep = next(
        (ep for ep in design.api_endpoints if ep.method == "GET" and ep.path == "/api/tasks/{id}"),
        None,
    )
    assert task_ep is not None, "Expected GET /api/tasks/{id} endpoint"
    schema = task_ep.response_schema
    # Should have realistic keys like "id", "title", "status" — not just {"items": [...]}
    assert "items" not in schema, f"Response schema should not be a flat items list: {schema}"
    assert "id" in schema
    assert "status" in schema
