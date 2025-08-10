"""
Appeals API Tests
Tests for user appeal submission and admin processing endpoints
"""

import pytest
from httpx import AsyncClient
from sqlalchemy.orm import Session

from backend.models.user_appeal import UserAppeal, AppealStatus, AppealType


class TestAppealSubmission:
    """Test user appeal submission functionality."""

    async def test_submit_appeal_success(
        self, 
        client: AsyncClient, 
        auth_headers: dict,
        test_user
    ):
        """Test successful appeal submission."""
        appeal_data = {
            "domain": "example.com",
            "appeal_type": "review_request",
            "reason": "This email appears to be legitimate business communication",
            "priority": "medium",
            "email_content": "Subject: Meeting Reminder\n\nDear colleague, please join our meeting tomorrow."
        }

        response = await client.post(
            "/api/v1/appeals/submit",
            json=appeal_data,
            headers=auth_headers
        )

        assert response.status_code == 201
        data = response.json()
        assert data["success"] is True
        assert data["appeal_id"] is not None
        assert data["message"] == "Appeal submitted successfully"

    async def test_submit_appeal_validation_error(
        self, 
        client: AsyncClient, 
        auth_headers: dict
    ):
        """Test appeal submission with validation errors."""
        # Missing required fields
        appeal_data = {
            "domain": "example.com",
            # Missing appeal_type and reason
        }

        response = await client.post(
            "/api/v1/appeals/submit",
            json=appeal_data,
            headers=auth_headers
        )

        assert response.status_code == 422
        data = response.json()
        assert "detail" in data

    async def test_submit_appeal_unauthorized(self, client: AsyncClient):
        """Test appeal submission without authentication."""
        appeal_data = {
            "domain": "example.com",
            "appeal_type": "review_request",
            "reason": "Test reason"
        }

        response = await client.post(
            "/api/v1/appeals/submit",
            json=appeal_data
        )

        assert response.status_code == 401

    async def test_submit_appeal_invalid_domain(
        self, 
        client: AsyncClient, 
        auth_headers: dict
    ):
        """Test appeal submission with invalid domain format."""
        appeal_data = {
            "domain": "invalid-domain",
            "appeal_type": "review_request",
            "reason": "Test reason"
        }

        response = await client.post(
            "/api/v1/appeals/submit",
            json=appeal_data,
            headers=auth_headers
        )

        assert response.status_code == 422

    async def test_submit_appeal_duplicate_pending(
        self, 
        client: AsyncClient, 
        auth_headers: dict,
        db_session: Session,
        test_user
    ):
        """Test prevention of duplicate pending appeals for same domain."""
        # Create existing pending appeal
        existing_appeal = UserAppeal(
            user_id=test_user.id,
            domain="example.com",
            appeal_type=AppealType.REVIEW_REQUEST,
            reason="Existing appeal",
            status=AppealStatus.PENDING
        )
        db_session.add(existing_appeal)
        db_session.commit()

        # Try to submit another appeal for same domain
        appeal_data = {
            "domain": "example.com",
            "appeal_type": "review_request",
            "reason": "Duplicate appeal attempt"
        }

        response = await client.post(
            "/api/v1/appeals/submit",
            json=appeal_data,
            headers=auth_headers
        )

        assert response.status_code == 409
        data = response.json()
        assert "already has a pending appeal" in data["detail"]


class TestAppealRetrieval:
    """Test appeal retrieval functionality."""

    async def test_get_user_appeals(
        self, 
        client: AsyncClient, 
        auth_headers: dict,
        sample_user_appeals
    ):
        """Test retrieving user's own appeals."""
        response = await client.get(
            "/api/v1/appeals/my-appeals",
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert "appeals" in data
        assert "total_count" in data
        assert len(data["appeals"]) == 2

    async def test_get_user_appeals_with_pagination(
        self, 
        client: AsyncClient, 
        auth_headers: dict,
        sample_user_appeals
    ):
        """Test user appeals with pagination parameters."""
        response = await client.get(
            "/api/v1/appeals/my-appeals?page=1&page_size=1",
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert len(data["appeals"]) == 1
        assert data["total_count"] == 2

    async def test_get_user_appeals_with_status_filter(
        self, 
        client: AsyncClient, 
        auth_headers: dict,
        sample_user_appeals
    ):
        """Test filtering user appeals by status."""
        response = await client.get(
            "/api/v1/appeals/my-appeals?status=pending",
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert all(appeal["status"] == "pending" for appeal in data["appeals"])

    async def test_get_appeal_by_id(
        self, 
        client: AsyncClient, 
        auth_headers: dict,
        sample_user_appeals
    ):
        """Test retrieving specific appeal by ID."""
        appeal_id = sample_user_appeals[0].id

        response = await client.get(
            f"/api/v1/appeals/{appeal_id}",
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert data["id"] == appeal_id
        assert data["domain"] == "example.com"

    async def test_get_appeal_not_found(
        self, 
        client: AsyncClient, 
        auth_headers: dict
    ):
        """Test retrieving non-existent appeal."""
        response = await client.get(
            "/api/v1/appeals/99999",
            headers=auth_headers
        )

        assert response.status_code == 404

    async def test_get_appeal_unauthorized_access(
        self, 
        client: AsyncClient, 
        auth_headers: dict,
        db_session: Session
    ):
        """Test accessing another user's appeal."""
        # Create appeal for different user
        other_appeal = UserAppeal(
            user_id=999,  # Different user ID
            domain="other-user.com",
            appeal_type=AppealType.REVIEW_REQUEST,
            reason="Other user's appeal",
            status=AppealStatus.PENDING
        )
        db_session.add(other_appeal)
        db_session.commit()

        response = await client.get(
            f"/api/v1/appeals/{other_appeal.id}",
            headers=auth_headers
        )

        assert response.status_code == 403


class TestAdminAppealManagement:
    """Test admin appeal management functionality."""

    async def test_get_all_appeals_admin(
        self, 
        client: AsyncClient, 
        admin_headers: dict,
        sample_user_appeals
    ):
        """Test admin retrieving all appeals."""
        response = await client.get(
            "/api/v1/appeals/admin/all",
            headers=admin_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert "appeals" in data
        assert len(data["appeals"]) >= 2

    async def test_get_pending_appeals_admin(
        self, 
        client: AsyncClient, 
        admin_headers: dict,
        sample_user_appeals
    ):
        """Test admin retrieving pending appeals."""
        response = await client.get(
            "/api/v1/appeals/admin/pending",
            headers=admin_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert "appeals" in data
        assert all(appeal["status"] == "pending" for appeal in data["appeals"])

    async def test_process_appeal_approve(
        self, 
        client: AsyncClient, 
        admin_headers: dict,
        sample_user_appeals,
        test_admin
    ):
        """Test admin approving an appeal."""
        appeal_id = sample_user_appeals[0].id

        decision_data = {
            "decision": "approved",
            "admin_response": "Appeal approved after review. The email appears legitimate.",
            "resolution_notes": "False positive confirmed through manual analysis."
        }

        response = await client.post(
            f"/api/v1/appeals/admin/{appeal_id}/process",
            json=decision_data,
            headers=admin_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["message"] == "Appeal processed successfully"

    async def test_process_appeal_reject(
        self, 
        client: AsyncClient, 
        admin_headers: dict,
        sample_user_appeals
    ):
        """Test admin rejecting an appeal."""
        appeal_id = sample_user_appeals[0].id

        decision_data = {
            "decision": "rejected",
            "admin_response": "Appeal rejected. The original security assessment was correct.",
            "resolution_notes": "Email contains clear phishing indicators."
        }

        response = await client.post(
            f"/api/v1/appeals/admin/{appeal_id}/process",
            json=decision_data,
            headers=admin_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True

    async def test_process_appeal_invalid_decision(
        self, 
        client: AsyncClient, 
        admin_headers: dict,
        sample_user_appeals
    ):
        """Test processing appeal with invalid decision."""
        appeal_id = sample_user_appeals[0].id

        decision_data = {
            "decision": "invalid_status",
            "admin_response": "Test response"
        }

        response = await client.post(
            f"/api/v1/appeals/admin/{appeal_id}/process",
            json=decision_data,
            headers=admin_headers
        )

        assert response.status_code == 422

    async def test_process_appeal_non_admin(
        self, 
        client: AsyncClient, 
        auth_headers: dict,
        sample_user_appeals
    ):
        """Test non-admin user trying to process appeal."""
        appeal_id = sample_user_appeals[0].id

        decision_data = {
            "decision": "approved",
            "admin_response": "Unauthorized attempt"
        }

        response = await client.post(
            f"/api/v1/appeals/admin/{appeal_id}/process",
            json=decision_data,
            headers=auth_headers
        )

        assert response.status_code == 403

    async def test_get_appeal_stats_admin(
        self, 
        client: AsyncClient, 
        admin_headers: dict,
        sample_user_appeals
    ):
        """Test admin retrieving appeal statistics."""
        response = await client.get(
            "/api/v1/appeals/admin/stats",
            headers=admin_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert "total_appeals" in data
        assert "pending_appeals" in data
        assert "approved_appeals" in data
        assert "rejected_appeals" in data
        assert "average_processing_time_hours" in data

    async def test_search_appeals_admin(
        self, 
        client: AsyncClient, 
        admin_headers: dict,
        sample_user_appeals
    ):
        """Test admin searching appeals."""
        response = await client.get(
            "/api/v1/appeals/admin/all?search=example.com",
            headers=admin_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert all("example.com" in appeal["domain"] for appeal in data["appeals"])


class TestAppealWorkflow:
    """Test complete appeal workflow scenarios."""

    async def test_complete_appeal_workflow(
        self, 
        client: AsyncClient, 
        auth_headers: dict,
        admin_headers: dict,
        test_user,
        test_admin
    ):
        """Test complete appeal workflow from submission to resolution."""
        # Step 1: User submits appeal
        appeal_data = {
            "domain": "workflow-test.com",
            "appeal_type": "review_request",
            "reason": "This appears to be a legitimate business email",
            "priority": "high",
            "email_content": "Subject: Important Business Update"
        }

        submit_response = await client.post(
            "/api/v1/appeals/submit",
            json=appeal_data,
            headers=auth_headers
        )

        assert submit_response.status_code == 201
        appeal_id = submit_response.json()["appeal_id"]

        # Step 2: Admin retrieves pending appeals
        pending_response = await client.get(
            "/api/v1/appeals/admin/pending",
            headers=admin_headers
        )

        assert pending_response.status_code == 200
        pending_appeals = pending_response.json()["appeals"]
        assert any(appeal["id"] == appeal_id for appeal in pending_appeals)

        # Step 3: Admin processes the appeal
        decision_data = {
            "decision": "approved",
            "admin_response": "After review, this email is legitimate",
            "resolution_notes": "Business communication confirmed"
        }

        process_response = await client.post(
            f"/api/v1/appeals/admin/{appeal_id}/process",
            json=decision_data,
            headers=admin_headers
        )

        assert process_response.status_code == 200

        # Step 4: User checks appeal status
        status_response = await client.get(
            f"/api/v1/appeals/{appeal_id}",
            headers=auth_headers
        )

        assert status_response.status_code == 200
        appeal_data = status_response.json()
        assert appeal_data["status"] == "approved"
        assert appeal_data["admin_decision"] == "approved"
        assert appeal_data["processed_by"] == test_admin.id
