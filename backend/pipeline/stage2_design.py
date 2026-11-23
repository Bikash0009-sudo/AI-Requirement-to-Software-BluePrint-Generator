from __future__ import annotations

from typing import Any, Dict, List, Optional

from backend.models.schemas import (
    AccessRule,
    APIEndpoint,
    DBField,
    DBTable,
    DomainWorkflow,
    IntentOutput,
    Relationship,
    SystemDesignOutput,
    UIComponent,
    WorkflowStep,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def _field(name: str, type_: str, required: bool = True, unique: bool = False) -> DBField:
    return DBField(name=name, type=type_, required=required, unique=unique)


def _table(name: str, fields: List[DBField]) -> DBTable:
    return DBTable(name=name, fields=fields)


# ---------------------------------------------------------------------------
# Realistic sample values used in response schemas
# ---------------------------------------------------------------------------
_SAMPLE_VALUES: Dict[str, Any] = {
    "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
    "created_at": "2026-06-01T10:00:00Z",
    "updated_at": "2026-06-15T14:30:00Z",
    "joined_at": "2026-06-01T10:00:00Z",
    "enrolled_at": "2026-06-01T10:00:00Z",
    "paid_at": "2026-06-01T10:00:00Z",
    "scheduled_at": "2026-06-20T09:00:00Z",
    "submitted_at": "2026-06-18T16:45:00Z",
    "graded_at": "2026-06-19T11:00:00Z",
    "recorded_at": "2026-06-20T08:00:00Z",
    "generated_at": "2026-06-20T12:00:00Z",
    "due_date": "2026-06-30T00:00:00Z",
    "start_date": "2026-06-01T00:00:00Z",
    "deadline": "2026-06-30T00:00:00Z",
    "date_of_birth": "1990-01-15T00:00:00Z",
    "full_name": "John Doe",
    "name": "TeamFlow",
    "email": "john.doe@example.com",
    "title": "Design Dashboard",
    "description": "A detailed description of this item.",
    "slug": "my-category",
    "status": "active",
    "priority": "high",
    "role": "Manager",
    "membership_role": "member",
    "type": "general",
    "record_type": "consultation",
    "room_type": "ward",
    "relation_type": "one_to_many",
    "body": "This is a comment body.",
    "message": "You have a new notification.",
    "gender": "Male",
    "blood_group": "O+",
    "specialty": "Cardiology",
    "license_no": "LIC-2024-001",
    "reason": "Routine check-up",
    "notes": "Patient is stable.",
    "summary": "Patient presented with mild symptoms.",
    "medication_name": "Amoxicillin",
    "dosage": "500mg",
    "frequency": "Twice daily",
    "instructions": "Take with food.",
    "test_name": "Blood Count",
    "result": "Normal",
    "mrn": "MRN-2024-001234",
    "admission_no": "ADM-2024-5678",
    "class_level": "Grade 10",
    "department": "Science",
    "specialization": "Mathematics",
    "phone": "+1-555-000-1234",
    "credits": 3,
    "room": "Lab A-101",
    "schedule": "Mon/Wed/Fri 09:00-10:00",
    "day_of_week": "Monday",
    "start_time": "09:00",
    "end_time": "10:00",
    "location": "Building A, Room 101",
    "store_name": "My Handcraft Shop",
    "price_cents": 2499,
    "stock_quantity": 150,
    "quantity": 2,
    "unit_price_cents": 2499,
    "total_cents": 4998,
    "amount_cents": 4998,
    "payment_status": "paid",
    "shipping_address": "123 Main St, Springfield, USA",
    "provider": "stripe",
    "rating": 5,
    "comment": "Excellent product, highly recommend!",
    "warehouse_location": "Zone A, Shelf 3",
    "quantity_on_hand": 200,
    "reorder_level": 20,
    "order_index": 1,
    "score": 92,
    "remarks": "Excellent work.",
    "points": 100,
    "file_url": "https://cdn.example.com/submissions/file.pdf",
    "head_doctor_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
    "owner_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
    "user_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
    "team_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
    "project_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
    "assigned_user_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
    "created_by_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
    "patient_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
    "doctor_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
    "department_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
    "room_number": "201",
    "task_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
    "vendor_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
    "category_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
    "cart_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
    "product_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
    "order_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
    "appointment_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
    "course_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
    "class_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
    "teacher_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
    "student_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
    "assignment_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
    "submission_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
    "is_read": False,
    "auth_required": True,
    "password_hash": "[hashed]",
}

_FALLBACK_SAMPLE: Dict[str, Any] = {"type": "string", "example": "value"}


def _sample_value(field: DBField) -> Any:
    """Return a realistic sample value for a DB field."""
    name = field.name
    if name in _SAMPLE_VALUES:
        return _SAMPLE_VALUES[name]
    if field.type == "uuid":
        return "a1b2c3d4-e5f6-7890-abcd-ef1234567890"
    if field.type == "boolean":
        return True
    if field.type == "integer":
        return 1
    if field.type == "timestamp":
        return "2026-06-01T00:00:00Z"
    return f"sample_{name}"


def _response_schema(fields: List[DBField]) -> Dict[str, Any]:
    """Generate a realistic example response object (not a flat list of names)."""
    return {
        f.name: _sample_value(f)
        for f in fields
        if f.name not in {"password_hash"}
    }


def _request_schema(fields: List[DBField]) -> Dict[str, Any]:
    return {
        "type": "object",
        "required": [f.name for f in fields if f.required and f.name not in {"id", "created_at", "updated_at"}],
        "properties": {f.name: {"type": f.type, "unique": f.unique} for f in fields if f.name not in {"id", "created_at", "updated_at"}},
    }


# ---------------------------------------------------------------------------
# Domain blueprints (tables + relationships + access roles)
# ---------------------------------------------------------------------------
DOMAIN_BLUEPRINTS: Dict[str, Dict[str, Any]] = {
    "task_manager": {
        "tables": [
            _table("users", [_field("id", "uuid"), _field("full_name", "string"), _field("email", "string", unique=True), _field("password_hash", "string"), _field("role", "string"), _field("status", "string"), _field("created_at", "timestamp"), _field("updated_at", "timestamp")]),
            _table("teams", [_field("id", "uuid"), _field("name", "string"), _field("description", "string", required=False), _field("owner_id", "uuid"), _field("created_at", "timestamp"), _field("updated_at", "timestamp")]),
            _table("team_members", [_field("id", "uuid"), _field("team_id", "uuid"), _field("user_id", "uuid"), _field("membership_role", "string"), _field("joined_at", "timestamp")]),
            _table("projects", [_field("id", "uuid"), _field("name", "string"), _field("description", "string", required=False), _field("owner_id", "uuid"), _field("status", "string"), _field("priority", "string"), _field("start_date", "timestamp", required=False), _field("due_date", "timestamp", required=False), _field("created_at", "timestamp"), _field("updated_at", "timestamp")]),
            _table("tasks", [_field("id", "uuid"), _field("title", "string"), _field("description", "string", required=False), _field("status", "string"), _field("priority", "string"), _field("deadline", "timestamp", required=False), _field("assigned_user_id", "uuid", required=False), _field("project_id", "uuid"), _field("created_by_id", "uuid"), _field("order_index", "integer", required=False), _field("created_at", "timestamp"), _field("updated_at", "timestamp")]),
            _table("comments", [_field("id", "uuid"), _field("task_id", "uuid"), _field("user_id", "uuid"), _field("body", "string"), _field("created_at", "timestamp")]),
            _table("notifications", [_field("id", "uuid"), _field("user_id", "uuid"), _field("type", "string"), _field("title", "string"), _field("message", "string"), _field("is_read", "boolean"), _field("created_at", "timestamp")]),
        ],
        "relationships": [
            ("team_members", "team_id", "teams", "many_to_many"),
            ("team_members", "user_id", "users", "many_to_many"),
            ("projects", "owner_id", "users", "one_to_many"),
            ("tasks", "project_id", "projects", "one_to_many"),
            ("tasks", "assigned_user_id", "users", "one_to_many"),
            ("comments", "task_id", "tasks", "one_to_many"),
            ("comments", "user_id", "users", "one_to_many"),
            ("notifications", "user_id", "users", "one_to_many"),
        ],
        "roles": {
            "Admin": {"all": ["create", "read", "update", "delete"]},
            "Manager": {"projects": ["create", "read", "update", "delete"], "tasks": ["create", "read", "update", "delete"], "teams": ["read", "update"]},
            "Member": {"projects": ["read"], "tasks": ["create", "read", "update"], "comments": ["create", "read", "delete"]},
        },
    },
    "ecommerce": {
        "tables": [
            _table("users", [_field("id", "uuid"), _field("full_name", "string"), _field("email", "string", unique=True), _field("password_hash", "string"), _field("role", "string"), _field("created_at", "timestamp")]),
            _table("vendors", [_field("id", "uuid"), _field("user_id", "uuid"), _field("store_name", "string"), _field("status", "string"), _field("created_at", "timestamp")]),
            _table("categories", [_field("id", "uuid"), _field("name", "string"), _field("slug", "string", unique=True), _field("created_at", "timestamp")]),
            _table("products", [_field("id", "uuid"), _field("vendor_id", "uuid", required=False), _field("category_id", "uuid"), _field("name", "string"), _field("description", "string", required=False), _field("price_cents", "integer"), _field("stock_quantity", "integer"), _field("status", "string"), _field("created_at", "timestamp"), _field("updated_at", "timestamp")]),
            _table("carts", [_field("id", "uuid"), _field("user_id", "uuid"), _field("status", "string"), _field("created_at", "timestamp"), _field("updated_at", "timestamp")]),
            _table("cart_items", [_field("id", "uuid"), _field("cart_id", "uuid"), _field("product_id", "uuid"), _field("quantity", "integer"), _field("unit_price_cents", "integer"), _field("created_at", "timestamp")]),
            _table("orders", [_field("id", "uuid"), _field("user_id", "uuid"), _field("status", "string"), _field("payment_status", "string"), _field("total_cents", "integer"), _field("shipping_address", "string"), _field("created_at", "timestamp")]),
            _table("order_items", [_field("id", "uuid"), _field("order_id", "uuid"), _field("product_id", "uuid"), _field("quantity", "integer"), _field("unit_price_cents", "integer"), _field("created_at", "timestamp")]),
            _table("payments", [_field("id", "uuid"), _field("order_id", "uuid"), _field("provider", "string"), _field("amount_cents", "integer"), _field("status", "string"), _field("paid_at", "timestamp", required=False)]),
            _table("reviews", [_field("id", "uuid"), _field("product_id", "uuid"), _field("user_id", "uuid"), _field("rating", "integer"), _field("comment", "string", required=False), _field("created_at", "timestamp")]),
            _table("inventory_items", [_field("id", "uuid"), _field("product_id", "uuid"), _field("warehouse_location", "string"), _field("quantity_on_hand", "integer"), _field("reorder_level", "integer"), _field("updated_at", "timestamp")]),
        ],
        "relationships": [
            ("vendors", "user_id", "users", "one_to_one"),
            ("products", "vendor_id", "vendors", "one_to_many"),
            ("products", "category_id", "categories", "one_to_many"),
            ("carts", "user_id", "users", "one_to_one"),
            ("cart_items", "cart_id", "carts", "one_to_many"),
            ("cart_items", "product_id", "products", "one_to_many"),
            ("orders", "user_id", "users", "one_to_many"),
            ("order_items", "order_id", "orders", "one_to_many"),
            ("order_items", "product_id", "products", "one_to_many"),
            ("payments", "order_id", "orders", "one_to_one"),
            ("reviews", "product_id", "products", "one_to_many"),
        ],
        "roles": {
            "Admin": {"all": ["create", "read", "update", "delete"]},
            "Vendor": {"products": ["create", "read", "update", "delete"], "inventory_items": ["read", "update"], "orders": ["read", "update"]},
            "Customer": {"products": ["read"], "carts": ["create", "read", "update"], "orders": ["create", "read"], "reviews": ["create", "read", "delete"]},
        },
    },
    "hospital_management": {
        "tables": [
            _table("users", [_field("id", "uuid"), _field("full_name", "string"), _field("email", "string", unique=True), _field("password_hash", "string"), _field("role", "string"), _field("created_at", "timestamp")]),
            _table("patients", [_field("id", "uuid"), _field("user_id", "uuid", required=False), _field("mrn", "string", unique=True), _field("date_of_birth", "timestamp", required=False), _field("gender", "string", required=False), _field("blood_group", "string", required=False), _field("status", "string"), _field("created_at", "timestamp")]),
            _table("doctors", [_field("id", "uuid"), _field("user_id", "uuid"), _field("department_id", "uuid"), _field("specialty", "string"), _field("license_no", "string", unique=True), _field("status", "string")]),
            _table("departments", [_field("id", "uuid"), _field("name", "string"), _field("head_doctor_id", "uuid", required=False), _field("location", "string", required=False)]),
            _table("rooms", [_field("id", "uuid"), _field("department_id", "uuid"), _field("room_number", "string"), _field("room_type", "string"), _field("status", "string")]),
            _table("appointments", [_field("id", "uuid"), _field("patient_id", "uuid"), _field("doctor_id", "uuid"), _field("scheduled_at", "timestamp"), _field("status", "string"), _field("reason", "string", required=False), _field("notes", "string", required=False)]),
            _table("medical_records", [_field("id", "uuid"), _field("patient_id", "uuid"), _field("doctor_id", "uuid", required=False), _field("record_type", "string"), _field("summary", "string"), _field("created_at", "timestamp")]),
            _table("prescriptions", [_field("id", "uuid"), _field("appointment_id", "uuid"), _field("patient_id", "uuid"), _field("doctor_id", "uuid"), _field("medication_name", "string"), _field("dosage", "string"), _field("frequency", "string"), _field("instructions", "string", required=False), _field("created_at", "timestamp")]),
            _table("lab_results", [_field("id", "uuid"), _field("patient_id", "uuid"), _field("appointment_id", "uuid", required=False), _field("test_name", "string"), _field("result", "string"), _field("status", "string"), _field("created_at", "timestamp")]),
            _table("billing_records", [_field("id", "uuid"), _field("patient_id", "uuid"), _field("appointment_id", "uuid", required=False), _field("amount_cents", "integer"), _field("status", "string"), _field("due_date", "timestamp", required=False), _field("created_at", "timestamp")]),
        ],
        "relationships": [
            ("patients", "user_id", "users", "one_to_one"),
            ("doctors", "user_id", "users", "one_to_one"),
            ("doctors", "department_id", "departments", "one_to_many"),
            ("rooms", "department_id", "departments", "one_to_many"),
            ("appointments", "patient_id", "patients", "one_to_many"),
            ("appointments", "doctor_id", "doctors", "one_to_many"),
            ("medical_records", "patient_id", "patients", "one_to_many"),
            ("prescriptions", "appointment_id", "appointments", "one_to_one"),
            ("lab_results", "patient_id", "patients", "one_to_many"),
            ("billing_records", "patient_id", "patients", "one_to_many"),
        ],
        "roles": {
            "Admin": {"all": ["create", "read", "update", "delete"]},
            "Doctor": {"appointments": ["read", "update"], "medical_records": ["create", "read", "update"], "prescriptions": ["create", "read", "update"], "patients": ["read"]},
            "Nurse": {"appointments": ["read", "update"], "patients": ["read"], "medical_records": ["read", "update"]},
            "Receptionist": {"appointments": ["create", "read", "update"], "patients": ["create", "read", "update"]},
            "Patient": {"appointments": ["read", "create"], "medical_records": ["read"], "billing_records": ["read"]},
        },
    },
    "school_management": {
        "tables": [
            _table("users", [_field("id", "uuid"), _field("full_name", "string"), _field("email", "string", unique=True), _field("password_hash", "string"), _field("role", "string"), _field("created_at", "timestamp")]),
            _table("students", [_field("id", "uuid"), _field("user_id", "uuid", required=False), _field("admission_no", "string", unique=True), _field("class_level", "string"), _field("status", "string")]),
            _table("teachers", [_field("id", "uuid"), _field("user_id", "uuid"), _field("department", "string", required=False), _field("specialization", "string", required=False)]),
            _table("parents", [_field("id", "uuid"), _field("user_id", "uuid"), _field("phone", "string"), _field("status", "string")]),
            _table("courses", [_field("id", "uuid"), _field("name", "string"), _field("teacher_id", "uuid"), _field("credits", "integer", required=False), _field("status", "string")]),
            _table("classes", [_field("id", "uuid"), _field("course_id", "uuid"), _field("teacher_id", "uuid"), _field("room", "string", required=False), _field("schedule", "string", required=False)]),
            _table("enrollments", [_field("id", "uuid"), _field("student_id", "uuid"), _field("course_id", "uuid"), _field("status", "string"), _field("enrolled_at", "timestamp")]),
            _table("assignments", [_field("id", "uuid"), _field("course_id", "uuid"), _field("title", "string"), _field("description", "string", required=False), _field("due_date", "timestamp"), _field("points", "integer", required=False)]),
            _table("submissions", [_field("id", "uuid"), _field("assignment_id", "uuid"), _field("student_id", "uuid"), _field("submitted_at", "timestamp"), _field("file_url", "string", required=False), _field("status", "string")]),
            _table("grades", [_field("id", "uuid"), _field("submission_id", "uuid"), _field("score", "integer"), _field("remarks", "string", required=False), _field("graded_at", "timestamp")]),
            _table("attendance_records", [_field("id", "uuid"), _field("student_id", "uuid"), _field("class_id", "uuid"), _field("status", "string"), _field("recorded_at", "timestamp")]),
            _table("timetables", [_field("id", "uuid"), _field("class_id", "uuid"), _field("day_of_week", "string"), _field("start_time", "string"), _field("end_time", "string"), _field("location", "string", required=False)]),
        ],
        "relationships": [
            ("students", "user_id", "users", "one_to_one"),
            ("teachers", "user_id", "users", "one_to_one"),
            ("parents", "user_id", "users", "one_to_one"),
            ("courses", "teacher_id", "teachers", "one_to_many"),
            ("classes", "course_id", "courses", "one_to_many"),
            ("classes", "teacher_id", "teachers", "one_to_many"),
            ("enrollments", "student_id", "students", "many_to_many"),
            ("enrollments", "course_id", "courses", "many_to_many"),
            ("assignments", "course_id", "courses", "one_to_many"),
            ("submissions", "assignment_id", "assignments", "one_to_many"),
            ("submissions", "student_id", "students", "one_to_many"),
            ("grades", "submission_id", "submissions", "one_to_one"),
            ("attendance_records", "student_id", "students", "one_to_many"),
            ("attendance_records", "class_id", "classes", "one_to_many"),
            ("timetables", "class_id", "classes", "one_to_one"),
        ],
        "roles": {
            "Admin": {"all": ["create", "read", "update", "delete"]},
            "Teacher": {"courses": ["create", "read", "update"], "classes": ["create", "read", "update"], "assignments": ["create", "read", "update", "delete"], "grades": ["create", "read", "update"], "attendance_records": ["create", "read", "update"]},
            "Student": {"courses": ["read"], "classes": ["read"], "assignments": ["read", "submit"], "grades": ["read"], "attendance_records": ["read"]},
            "Parent": {"students": ["read"], "grades": ["read"], "attendance_records": ["read"], "timetables": ["read"]},
        },
    },
}


# ---------------------------------------------------------------------------
# Domain-specific business (non-CRUD) API endpoints
# ---------------------------------------------------------------------------
BUSINESS_APIS: Dict[str, List[tuple]] = {
    "task_manager": [
        ("POST", "/api/tasks/{id}/assign", "Assign a task to a team member"),
        ("POST", "/api/tasks/{id}/complete", "Mark a task as completed"),
        ("POST", "/api/tasks/{id}/move", "Move task to a different status column"),
        ("GET", "/api/projects/{id}/dashboard", "Get project dashboard summary"),
        ("GET", "/api/users/{id}/tasks", "Get all tasks assigned to a specific user"),
        ("GET", "/api/projects/{id}/progress", "Get progress statistics for a project"),
        ("POST", "/api/notifications/mark-all-read", "Mark all notifications as read"),
    ],
    "ecommerce": [
        ("POST", "/api/orders/checkout", "Process checkout and create an order from cart"),
        ("POST", "/api/payments/process", "Initiate payment processing for an order"),
        ("GET", "/api/products/search", "Search products by keyword, category, and price range"),
        ("GET", "/api/inventory/status", "Get inventory status across all products"),
        ("GET", "/api/orders/{id}/track", "Track the current status of an order"),
        ("POST", "/api/cart/add", "Add a product to the shopping cart"),
        ("DELETE", "/api/cart/clear", "Clear all items from the cart"),
        ("GET", "/api/products/featured", "Get featured and promoted products"),
    ],
    "hospital_management": [
        ("POST", "/api/appointments/book", "Book a new appointment for a patient"),
        ("POST", "/api/appointments/{id}/cancel", "Cancel an existing appointment"),
        ("GET", "/api/patients/{id}/history", "Get full medical history of a patient"),
        ("GET", "/api/doctors/{id}/schedule", "Get availability schedule of a doctor"),
        ("POST", "/api/lab-results/upload", "Upload lab results for a patient"),
        ("GET", "/api/billing/{id}/invoice", "Generate billing invoice for an appointment"),
        ("GET", "/api/rooms/availability", "Check room availability status"),
    ],
    "school_management": [
        ("POST", "/api/attendance/mark", "Mark attendance for a class session"),
        ("GET", "/api/grades/report", "Get grade report for a student or class"),
        ("POST", "/api/assignments/{id}/submit", "Submit an assignment for grading"),
        ("GET", "/api/students/{id}/performance", "Get academic performance summary"),
        ("GET", "/api/courses/{id}/timetable", "Get timetable for a course"),
        ("POST", "/api/grades/{id}/publish", "Publish grades for a submission"),
        ("GET", "/api/attendance/summary", "Get attendance summary report"),
    ],
    "social": [
        ("POST", "/api/posts/{id}/like", "Like or unlike a post"),
        ("POST", "/api/users/{id}/follow", "Follow or unfollow a user"),
        ("POST", "/api/messages/send", "Send a direct message to a user"),
        ("GET", "/api/feed", "Get personalized activity feed for the current user"),
        ("GET", "/api/users/{id}/followers", "Get list of followers for a user"),
        ("GET", "/api/users/{id}/following", "Get list of users being followed"),
        ("POST", "/api/posts/{id}/share", "Share a post to the feed"),
    ],
    "crm": [
        ("POST", "/api/leads/{id}/convert", "Convert a lead to a deal"),
        ("GET", "/api/pipeline/overview", "Get pipeline stage summary with deal counts"),
        ("POST", "/api/activities/log", "Log a sales activity against a contact"),
        ("GET", "/api/reports/sales", "Generate sales performance report"),
        ("POST", "/api/contacts/{id}/note", "Add a note to a contact record"),
    ],
    "booking": [
        ("POST", "/api/bookings/reserve", "Create a new booking reservation"),
        ("POST", "/api/bookings/{id}/cancel", "Cancel an existing booking"),
        ("GET", "/api/services/{id}/availability", "Check availability for a service"),
        ("POST", "/api/payments/process", "Process payment for a booking"),
        ("GET", "/api/bookings/upcoming", "Get all upcoming bookings for the current user"),
    ],
    "finance": [
        ("POST", "/api/transactions/record", "Record a new financial transaction"),
        ("GET", "/api/reports/balance-sheet", "Generate balance sheet report"),
        ("GET", "/api/reports/cash-flow", "Generate cash flow report"),
        ("POST", "/api/invoices/{id}/send", "Send an invoice to a client"),
        ("GET", "/api/budgets/variance", "Get budget vs actual variance report"),
    ],
    "default": [],
}


# ---------------------------------------------------------------------------
# Domain-specific UI screens
# ---------------------------------------------------------------------------
def _screen(name: str, fields: List[str], actions: List[str]) -> UIComponent:
    return UIComponent(name=name, type="page", fields=fields, actions=actions)


DOMAIN_SCREENS: Dict[str, List[UIComponent]] = {
    "task_manager": [
        _screen("Login Page", ["email", "password"], ["login", "forgot_password"]),
        _screen("Dashboard", ["summary_metrics", "recent_tasks", "notifications"], ["view_metrics", "navigate", "create_task"]),
        _screen("Kanban Board", ["task_columns", "task_cards", "filters"], ["drag_drop", "create_task", "filter", "search"]),
        _screen("Task Details", ["title", "description", "assignee", "status", "priority", "deadline", "comments"], ["edit", "assign", "complete", "comment", "delete"]),
        _screen("Project Overview", ["project_name", "progress", "tasks", "team_members"], ["edit_project", "add_task", "manage_team"]),
        _screen("Notifications Center", ["notifications_list", "read_status"], ["mark_read", "mark_all_read", "filter"]),
        _screen("Profile Page", ["avatar", "full_name", "email", "role", "stats"], ["edit_profile", "change_password"]),
    ],
    "ecommerce": [
        _screen("Home Page", ["hero_banner", "featured_products", "categories"], ["browse", "search", "navigate"]),
        _screen("Product Catalog", ["product_grid", "filters", "sort", "search"], ["filter", "sort", "add_to_cart", "view_product"]),
        _screen("Product Detail", ["images", "name", "price", "description", "reviews"], ["add_to_cart", "wishlist", "review"]),
        _screen("Shopping Cart", ["cart_items", "quantities", "subtotal"], ["update_quantity", "remove_item", "checkout"]),
        _screen("Checkout", ["shipping_address", "payment_method", "order_summary"], ["submit_order", "apply_coupon"]),
        _screen("Orders", ["order_list", "order_status", "tracking"], ["view_order", "track_order", "reorder"]),
        _screen("Profile", ["personal_info", "addresses", "payment_methods"], ["edit_profile", "manage_addresses"]),
    ],
    "hospital_management": [
        _screen("Login Page", ["email", "password"], ["login", "forgot_password"]),
        _screen("Patient Dashboard", ["appointments", "medical_records", "billing", "prescriptions"], ["view_appointment", "view_record", "pay_bill"]),
        _screen("Doctor Dashboard", ["todays_appointments", "patient_queue", "recent_prescriptions"], ["view_patient", "write_prescription", "update_appointment"]),
        _screen("Appointments", ["calendar", "appointment_list", "filters"], ["book", "cancel", "reschedule", "view_details"]),
        _screen("Medical Records", ["records_list", "record_detail", "search"], ["view", "create", "filter"]),
        _screen("Billing", ["invoice_list", "payment_status"], ["view_invoice", "make_payment", "download"]),
        _screen("Admin Panel", ["staff_list", "room_status", "reports"], ["manage_staff", "assign_room", "generate_report"]),
    ],
    "school_management": [
        _screen("Login Page", ["email", "password"], ["login", "forgot_password"]),
        _screen("Student Dashboard", ["enrolled_courses", "upcoming_assignments", "attendance_summary", "grades"], ["view_course", "submit_assignment", "view_grades"]),
        _screen("Teacher Dashboard", ["my_courses", "pending_submissions", "class_schedule"], ["grade_submission", "create_assignment", "mark_attendance"]),
        _screen("Attendance", ["class_list", "student_checklist", "date_picker"], ["mark_present", "mark_absent", "save_attendance"]),
        _screen("Assignments", ["assignment_list", "submissions", "due_dates"], ["create", "submit", "grade", "view_details"]),
        _screen("Grades", ["grade_table", "course_filter", "student_filter"], ["view_grades", "publish_grades", "export_report"]),
        _screen("Timetable", ["weekly_schedule", "course_slots"], ["view", "navigate_week"]),
    ],
    "social": [
        _screen("Feed", ["posts", "stories", "suggested_users"], ["like", "comment", "share", "follow"]),
        _screen("Profile", ["avatar", "bio", "posts_grid", "followers", "following"], ["edit_profile", "follow", "message"]),
        _screen("Messages", ["conversation_list", "chat_window", "message_input"], ["send_message", "search_user", "view_conversation"]),
        _screen("Notifications", ["notification_list", "read_status"], ["mark_read", "follow_back", "view_post"]),
        _screen("Settings", ["account_settings", "privacy", "notifications_prefs"], ["save_settings", "change_password", "delete_account"]),
        _screen("Explore", ["trending_posts", "suggested_users", "search"], ["search", "follow", "view_post"]),
    ],
    "crm": [
        _screen("Login Page", ["email", "password"], ["login"]),
        _screen("Dashboard", ["pipeline_summary", "activity_feed", "kpis"], ["view_pipeline", "log_activity", "view_leads"]),
        _screen("Contacts", ["contact_list", "search", "filters"], ["create", "view", "edit", "log_activity"]),
        _screen("Leads", ["lead_list", "stage_filter"], ["create", "convert", "assign", "view"]),
        _screen("Pipeline", ["pipeline_board", "deal_cards"], ["move_deal", "view_deal", "create_deal"]),
        _screen("Reports", ["sales_report", "activity_report", "date_range"], ["generate", "export", "filter"]),
    ],
    "default": [
        _screen("Login Page", ["email", "password"], ["login", "forgot_password"]),
        _screen("Dashboard", ["summary_metrics", "recent_activity"], ["view_metrics", "navigate"]),
        _screen("Profile Page", ["full_name", "email", "role"], ["edit_profile", "change_password"]),
    ],
}


# ---------------------------------------------------------------------------
# Domain-specific workflows
# ---------------------------------------------------------------------------
DOMAIN_WORKFLOWS: Dict[str, List[DomainWorkflow]] = {
    "task_manager": [
        DomainWorkflow(
            name="Create and Assign Task",
            description="End-to-end flow for creating and assigning a task to a team member",
            steps=[
                WorkflowStep(step=1, name="Create Project", description="Manager creates a new project and sets priority", actor="Manager"),
                WorkflowStep(step=2, name="Create Task", description="Manager creates a task within the project with title, description, and deadline", actor="Manager"),
                WorkflowStep(step=3, name="Assign Task", description="Manager assigns the task to a team member", actor="Manager"),
                WorkflowStep(step=4, name="Receive Notification", description="Team member receives a notification about the new assignment", actor="Member"),
                WorkflowStep(step=5, name="Move to In Progress", description="Member moves task to In Progress on the Kanban board", actor="Member"),
                WorkflowStep(step=6, name="Complete Task", description="Member marks task as completed", actor="Member"),
                WorkflowStep(step=7, name="Review Completion", description="Manager reviews and accepts the completed task", actor="Manager"),
            ],
        ),
        DomainWorkflow(
            name="Project Progress Tracking",
            description="Monitor project progress and team performance",
            steps=[
                WorkflowStep(step=1, name="View Dashboard", description="Manager opens project dashboard", actor="Manager"),
                WorkflowStep(step=2, name="Check Progress", description="System shows task completion percentage per member", actor="Manager"),
                WorkflowStep(step=3, name="Filter Tasks", description="Manager filters tasks by status or assignee", actor="Manager"),
                WorkflowStep(step=4, name="Adjust Deadlines", description="Manager updates deadlines for delayed tasks", actor="Manager"),
            ],
        ),
    ],
    "ecommerce": [
        DomainWorkflow(
            name="Purchase Flow",
            description="Complete customer purchase journey from browsing to payment",
            steps=[
                WorkflowStep(step=1, name="Browse Products", description="Customer browses the product catalog and searches by category", actor="Customer"),
                WorkflowStep(step=2, name="View Product", description="Customer views product details, images, and reviews", actor="Customer"),
                WorkflowStep(step=3, name="Add to Cart", description="Customer adds items to the shopping cart", actor="Customer"),
                WorkflowStep(step=4, name="Review Cart", description="Customer reviews cart contents and quantities", actor="Customer"),
                WorkflowStep(step=5, name="Checkout", description="Customer enters shipping address and selects payment method", actor="Customer"),
                WorkflowStep(step=6, name="Process Payment", description="System processes payment via payment gateway", actor="System"),
                WorkflowStep(step=7, name="Order Confirmation", description="Order is confirmed and confirmation email is sent", actor="System"),
                WorkflowStep(step=8, name="Order Fulfillment", description="Vendor picks, packs, and ships the order", actor="Vendor"),
            ],
        ),
    ],
    "hospital_management": [
        DomainWorkflow(
            name="Patient Appointment Flow",
            description="Complete flow from booking to post-consultation",
            steps=[
                WorkflowStep(step=1, name="Register Patient", description="Receptionist registers a new patient in the system", actor="Receptionist"),
                WorkflowStep(step=2, name="Book Appointment", description="Patient or receptionist books an appointment with a doctor", actor="Receptionist"),
                WorkflowStep(step=3, name="Check-in", description="Patient arrives and is checked in", actor="Receptionist"),
                WorkflowStep(step=4, name="Consultation", description="Doctor reviews patient history and conducts consultation", actor="Doctor"),
                WorkflowStep(step=5, name="Write Prescription", description="Doctor writes prescription and adds notes to medical record", actor="Doctor"),
                WorkflowStep(step=6, name="Lab Tests", description="Doctor orders lab tests if required", actor="Doctor"),
                WorkflowStep(step=7, name="Billing", description="System generates billing record for the appointment", actor="System"),
                WorkflowStep(step=8, name="Follow-up", description="Receptionist schedules follow-up appointment if needed", actor="Receptionist"),
            ],
        ),
    ],
    "school_management": [
        DomainWorkflow(
            name="Assignment Lifecycle",
            description="End-to-end assignment creation, submission, and grading process",
            steps=[
                WorkflowStep(step=1, name="Create Assignment", description="Teacher creates assignment with title, description, deadline, and points", actor="Teacher"),
                WorkflowStep(step=2, name="Notify Students", description="System notifies enrolled students of new assignment", actor="System"),
                WorkflowStep(step=3, name="Submit Assignment", description="Student uploads their submission before the deadline", actor="Student"),
                WorkflowStep(step=4, name="Grade Submission", description="Teacher reviews and grades the submission with remarks", actor="Teacher"),
                WorkflowStep(step=5, name="Publish Grades", description="Teacher publishes grades for all students", actor="Teacher"),
                WorkflowStep(step=6, name="View Results", description="Student views their grade and teacher remarks", actor="Student"),
            ],
        ),
    ],
    "social": [
        DomainWorkflow(
            name="Content Engagement Flow",
            description="User creates, interacts with, and engages on social content",
            steps=[
                WorkflowStep(step=1, name="Create Post", description="User creates a new post with text and/or media", actor="User"),
                WorkflowStep(step=2, name="Publish to Feed", description="Post appears in followers' feeds in real time", actor="System"),
                WorkflowStep(step=3, name="Receive Interaction", description="Other users like, comment, or share the post", actor="User"),
                WorkflowStep(step=4, name="Send Notification", description="Post owner receives notifications for interactions", actor="System"),
                WorkflowStep(step=5, name="Reply to Comment", description="Post owner engages back with commenters", actor="User"),
                WorkflowStep(step=6, name="Follow User", description="Interested user follows the post owner", actor="User"),
            ],
        ),
    ],
    "default": [],
}


# ---------------------------------------------------------------------------
# Domain resolution helper
# ---------------------------------------------------------------------------
def _domain(intent: IntentOutput) -> str:
    domain = (intent.app_type or "").lower()
    if domain in DOMAIN_BLUEPRINTS:
        return domain
    if domain in {"hospital", "healthcare"}:
        return "hospital_management"
    if domain in {"school", "education"}:
        return "school_management"
    return "task_manager" if "task" in intent.app_name.lower() else "task_manager"


def _ensure_tables(intent: IntentOutput) -> List[DBTable]:
    blueprint = DOMAIN_BLUEPRINTS[_domain(intent)]
    table_map = {table.name: table for table in blueprint["tables"]}
    for entity in intent.data_entities:
        name = entity.lower()
        if name not in table_map:
            table_map[name] = _table(name, [_field("id", "uuid"), _field("name", "string"), _field("created_at", "timestamp")])
    return list(table_map.values())


def _table_fields_map(tables: List[DBTable]) -> Dict[str, List[DBField]]:
    return {table.name: table.fields for table in tables}


def _build_crud_endpoints(tables: List[DBTable]) -> List[APIEndpoint]:
    """Build standard CRUD endpoints with realistic response schemas."""
    endpoints: List[APIEndpoint] = []
    for table in tables:
        collection_path = f"/api/{table.name}"
        item_path = f"/api/{table.name}/{{id}}"
        list_fields = [field for field in table.fields if field.name not in {"password_hash"}]
        response = _response_schema(list_fields)
        endpoints.extend([
            APIEndpoint(method="GET", path=collection_path, description=f"List all {table.name}", request_body=None, response_schema={"data": [response], "total": 42, "page": 1, "per_page": 20}),
            APIEndpoint(method="POST", path=collection_path, description=f"Create a new {table.name[:-1] if table.name.endswith('s') else table.name}", request_body=_request_schema(table.fields), response_schema=response),
            APIEndpoint(method="GET", path=item_path, description=f"Get {table.name} by ID", request_body=None, response_schema=response),
            APIEndpoint(method="PUT", path=item_path, description=f"Update {table.name} by ID", request_body=_request_schema(table.fields), response_schema=response),
            APIEndpoint(method="DELETE", path=item_path, description=f"Delete {table.name} by ID", request_body=None, response_schema={"success": True, "message": f"{table.name} deleted successfully"}),
        ])
    return endpoints


def _build_business_api_endpoints(intent: IntentOutput) -> List[APIEndpoint]:
    """Build domain-specific business API endpoints."""
    domain = _domain(intent)
    apis = BUSINESS_APIS.get(domain, [])
    endpoints: List[APIEndpoint] = []
    for method, path, description in apis:
        # Infer a realistic response schema based on the path
        if method == "GET":
            resp: Dict[str, Any] = {"success": True, "data": {}, "message": description}
        else:
            resp = {"success": True, "message": description, "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890"}
        endpoints.append(APIEndpoint(method=method, path=path, description=description, request_body={"type": "object"} if method in {"POST", "PUT", "PATCH"} else None, response_schema=resp))
    return endpoints


def _build_ui_components(intent: IntentOutput, tables: List[DBTable]) -> List[UIComponent]:
    """Build domain-specific screen pages + table-level list/form/detail components."""
    domain = _domain(intent)
    # Start with named domain screens
    components: List[UIComponent] = list(DOMAIN_SCREENS.get(domain, DOMAIN_SCREENS["default"]))

    # Append table-level components (skip junction tables and already-screened entities)
    screen_names_lower = {c.name.lower() for c in components}
    primary_tables = [
        table for table in tables
        if table.name not in {"team_members", "cart_items", "order_items"}
    ]
    for table in primary_tables:
        form_fields = [field.name for field in table.fields if field.name not in {"id", "created_at", "updated_at", "password_hash"}]
        actions = ["create", "view", "edit", "delete"]
        if table.name in {"tasks", "orders", "appointments", "assignments", "submissions", "products", "patients", "students"}:
            actions += ["filter", "search"]
        list_name = f"{table.name.title().replace('_', '')}List"
        if list_name.lower() not in screen_names_lower:
            components.extend([
                UIComponent(name=list_name, type="list", fields=form_fields, actions=actions),
                UIComponent(name=f"{table.name.title().replace('_', '')}Form", type="form", fields=form_fields, actions=["submit", "validate"]),
                UIComponent(name=f"{table.name.title().replace('_', '')}Detail", type="card", fields=form_fields, actions=["view", "edit", "delete"]),
            ])
    return components


def _build_relationships(intent: IntentOutput, tables: List[DBTable]) -> List[Relationship]:
    blueprint = DOMAIN_BLUEPRINTS[_domain(intent)]
    relationships = [
        Relationship(source_table=source, source_field=field, target_table=target, relation_type=relation)
        for source, field, target, relation in blueprint["relationships"]
    ]
    # Add inferred FK relationships not already listed
    table_names = {table.name for table in tables}
    for table in tables:
        for field in table.fields:
            if field.name.endswith("_id"):
                target = field.name[:-3] + "s"
                if target in table_names and not any(
                    r.source_table == table.name and r.source_field == field.name for r in relationships
                ):
                    relationships.append(Relationship(source_table=table.name, source_field=field.name, target_table=target, relation_type="one_to_many"))
    return relationships


def _build_access_rules(intent: IntentOutput) -> List[AccessRule]:
    blueprint = DOMAIN_BLUEPRINTS[_domain(intent)]
    rules: List[AccessRule] = []
    for role, permissions in blueprint["roles"].items():
        for resource, actions in permissions.items():
            rules.append(AccessRule(role=role, resource=resource, actions=list(actions)))
    return rules


def _build_workflows(intent: IntentOutput) -> List[DomainWorkflow]:
    """Return domain-specific application workflows."""
    domain = _domain(intent)
    return list(DOMAIN_WORKFLOWS.get(domain, DOMAIN_WORKFLOWS.get("default", [])))


def generate_design(intent: IntentOutput, llm_client: Optional[object] = None) -> SystemDesignOutput:
    """Generate a realistic system design from intent.

    If the LLM client is available, it is used first. Otherwise a deterministic
    domain blueprint is used to generate tables, CRUD + business APIs, relationships,
    domain UI screens, domain workflows, and role-based access rules.
    """
    if llm_client is not None:
        try:
            prompt = f"Generate a complete SystemDesignOutput JSON for this intent: {intent.model_dump_json() if hasattr(intent, 'model_dump_json') else intent.__dict__}. Return strict JSON only."
            parsed = llm_client.generate_json(prompt, timeout=60)
            return SystemDesignOutput(**parsed)
        except Exception:
            pass

    tables = _ensure_tables(intent)
    crud_endpoints = _build_crud_endpoints(tables)
    business_endpoints = _build_business_api_endpoints(intent)
    all_endpoints = crud_endpoints + business_endpoints
    ui_components = _build_ui_components(intent, tables)
    relationships = _build_relationships(intent, tables)
    access_rules = _build_access_rules(intent)
    workflows = _build_workflows(intent)

    auth_strategy = "jwt" if intent.auth_required else "none"

    return SystemDesignOutput(
        ui_components=ui_components,
        api_endpoints=all_endpoints,
        db_tables=tables,
        relationships=relationships,
        access_rules=access_rules,
        auth_strategy=auth_strategy,
        workflows=workflows,
    )