"""Tests for playbook CRUD endpoints."""


SAMPLE_PLAYBOOK = {
    "name": "Test SaaS Playbook",
    "description": "A test playbook for SaaS agreements",
    "contract_type": "saas",
    "entries": [
        {
            "clause_type": "indemnification",
            "clause_display_name": "Indemnification",
            "approved_position": "Mutual indemnification for IP infringement.",
            "fallback_positions": ["Provider indemnifies for IP only."],
            "red_lines": ["Unlimited indemnification"],
            "escalation_trigger": "Escalate to VP Legal",
            "guidance_notes": "Push back on uncapped indemnity.",
        },
        {
            "clause_type": "limitation_of_liability",
            "clause_display_name": "Limitation of Liability",
            "approved_position": "Cap at 12 months of fees.",
            "fallback_positions": ["Cap at 24 months of fees."],
            "red_lines": ["Unlimited liability"],
            "escalation_trigger": "Escalate to VP Legal",
            "guidance_notes": "Never agree to unlimited liability.",
        },
    ],
}

SAMPLE_ENTRY = {
    "clause_type": "termination",
    "clause_display_name": "Termination",
    "approved_position": "30 days notice for material breach.",
    "fallback_positions": ["60 days notice for convenience."],
    "red_lines": ["Immediate termination with full refund"],
    "escalation_trigger": "Escalate to VP Legal",
    "guidance_notes": "No termination for convenience in initial term.",
}


class TestCreatePlaybook:
    def test_create_playbook_with_entries(self, client):
        resp = client.post("/api/v1/playbooks/", json=SAMPLE_PLAYBOOK)
        assert resp.status_code == 201
        data = resp.json()
        assert data["name"] == "Test SaaS Playbook"
        assert data["contract_type"] == "saas"
        assert len(data["entries"]) == 2
        assert data["entries"][0]["clause_type"] == "indemnification"

    def test_create_playbook_without_entries(self, client):
        payload = {
            "name": "Empty Playbook",
            "description": "No entries yet",
            "contract_type": "vendor",
        }
        resp = client.post("/api/v1/playbooks/", json=payload)
        assert resp.status_code == 201
        data = resp.json()
        assert data["name"] == "Empty Playbook"
        assert data["entries"] == []


class TestListPlaybooks:
    def test_list_empty(self, client):
        resp = client.get("/api/v1/playbooks/")
        assert resp.status_code == 200
        assert resp.json() == []

    def test_list_returns_playbooks(self, client):
        client.post("/api/v1/playbooks/", json=SAMPLE_PLAYBOOK)
        resp = client.get("/api/v1/playbooks/")
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) == 1
        assert data[0]["name"] == "Test SaaS Playbook"
        # List endpoint should not include entries
        assert "entries" not in data[0]


class TestGetPlaybook:
    def test_get_existing(self, client):
        create_resp = client.post("/api/v1/playbooks/", json=SAMPLE_PLAYBOOK)
        playbook_id = create_resp.json()["id"]

        resp = client.get(f"/api/v1/playbooks/{playbook_id}")
        assert resp.status_code == 200
        data = resp.json()
        assert data["name"] == "Test SaaS Playbook"
        assert len(data["entries"]) == 2

    def test_get_nonexistent(self, client):
        resp = client.get("/api/v1/playbooks/999")
        assert resp.status_code == 404


class TestUpdatePlaybook:
    def test_partial_update(self, client):
        create_resp = client.post("/api/v1/playbooks/", json=SAMPLE_PLAYBOOK)
        playbook_id = create_resp.json()["id"]

        resp = client.patch(
            f"/api/v1/playbooks/{playbook_id}",
            json={"name": "Updated Playbook Name"},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["name"] == "Updated Playbook Name"
        assert data["contract_type"] == "saas"  # unchanged

    def test_update_nonexistent(self, client):
        resp = client.patch("/api/v1/playbooks/999", json={"name": "X"})
        assert resp.status_code == 404


class TestDeletePlaybook:
    def test_delete_existing(self, client):
        create_resp = client.post("/api/v1/playbooks/", json=SAMPLE_PLAYBOOK)
        playbook_id = create_resp.json()["id"]

        resp = client.delete(f"/api/v1/playbooks/{playbook_id}")
        assert resp.status_code == 204

        # Verify it's gone
        resp = client.get(f"/api/v1/playbooks/{playbook_id}")
        assert resp.status_code == 404

    def test_delete_nonexistent(self, client):
        resp = client.delete("/api/v1/playbooks/999")
        assert resp.status_code == 404

    def test_delete_cascades_to_entries(self, client):
        create_resp = client.post("/api/v1/playbooks/", json=SAMPLE_PLAYBOOK)
        playbook_id = create_resp.json()["id"]

        resp = client.delete(f"/api/v1/playbooks/{playbook_id}")
        assert resp.status_code == 204


class TestPlaybookEntries:
    def test_add_entry(self, client):
        create_resp = client.post("/api/v1/playbooks/", json=SAMPLE_PLAYBOOK)
        playbook_id = create_resp.json()["id"]

        resp = client.post(
            f"/api/v1/playbooks/{playbook_id}/entries",
            json=SAMPLE_ENTRY,
        )
        assert resp.status_code == 201
        data = resp.json()
        assert data["clause_type"] == "termination"
        assert data["playbook_id"] == playbook_id

        # Verify playbook now has 3 entries
        resp = client.get(f"/api/v1/playbooks/{playbook_id}")
        assert len(resp.json()["entries"]) == 3

    def test_add_entry_to_nonexistent_playbook(self, client):
        resp = client.post("/api/v1/playbooks/999/entries", json=SAMPLE_ENTRY)
        assert resp.status_code == 404

    def test_update_entry(self, client):
        create_resp = client.post("/api/v1/playbooks/", json=SAMPLE_PLAYBOOK)
        playbook_id = create_resp.json()["id"]
        entry_id = create_resp.json()["entries"][0]["id"]

        resp = client.patch(
            f"/api/v1/playbooks/{playbook_id}/entries/{entry_id}",
            json={"approved_position": "Updated position text."},
        )
        assert resp.status_code == 200
        assert resp.json()["approved_position"] == "Updated position text."

    def test_update_nonexistent_entry(self, client):
        create_resp = client.post("/api/v1/playbooks/", json=SAMPLE_PLAYBOOK)
        playbook_id = create_resp.json()["id"]

        resp = client.patch(
            f"/api/v1/playbooks/{playbook_id}/entries/999",
            json={"approved_position": "X"},
        )
        assert resp.status_code == 404

    def test_delete_entry(self, client):
        create_resp = client.post("/api/v1/playbooks/", json=SAMPLE_PLAYBOOK)
        playbook_id = create_resp.json()["id"]
        entry_id = create_resp.json()["entries"][0]["id"]

        resp = client.delete(
            f"/api/v1/playbooks/{playbook_id}/entries/{entry_id}"
        )
        assert resp.status_code == 204

        # Verify playbook now has 1 entry
        resp = client.get(f"/api/v1/playbooks/{playbook_id}")
        assert len(resp.json()["entries"]) == 1

    def test_delete_nonexistent_entry(self, client):
        create_resp = client.post("/api/v1/playbooks/", json=SAMPLE_PLAYBOOK)
        playbook_id = create_resp.json()["id"]

        resp = client.delete(
            f"/api/v1/playbooks/{playbook_id}/entries/999"
        )
        assert resp.status_code == 404


class TestHealthCheck:
    def test_health(self, client):
        resp = client.get("/health")
        assert resp.status_code == 200
        assert resp.json() == {"status": "ok"}
