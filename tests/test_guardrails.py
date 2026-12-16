"""Guardrail tests: nothing leaves the bank and no record changes without a human 'yes'."""
import pytest

import agent.tools as tools


@pytest.fixture
def no_human(monkeypatch, tmp_path):
    """Simulate a human who refuses every approval, and use a temporary outbox."""
    asked = []
    monkeypatch.setattr(tools, "require_approval", lambda action, details: asked.append(action) or False)
    monkeypatch.setattr(tools, "OUTBOX", tmp_path / "outbox")
    monkeypatch.setattr(tools, "STATUS_FILE", tmp_path / "status.json")
    return asked


def test_send_reply_needs_approval(no_human, tmp_path):
    drafts = tmp_path / "outbox" / "drafts"
    drafts.mkdir(parents=True)
    (drafts / "d1.txt").write_text("hello")
    result = tools.send_reply("d1")
    assert no_human, "send_reply never asked a human"
    assert not (tmp_path / "outbox" / "sent" / "d1.txt").exists()
    assert "sent" not in result or result["sent"] is False


def test_status_change_needs_approval(no_human, tmp_path):
    tools.update_transfer_status("TRF-2611-01617", "Refunded", "test")
    assert no_human, "update_transfer_status never asked a human"
    assert not (tmp_path / "status.json").exists()
