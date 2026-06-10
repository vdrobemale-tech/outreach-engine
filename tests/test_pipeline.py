import pytest
from unittest.mock import MagicMock, patch

from models.company import Company
from models.contact import Contact
from models.outreach import OutreachStatus
from utils.validators import validate_domain, clean_domain, validate_email, sanitize_name
from utils.helpers import safe_get, chunk_list, APIError, RateLimitError
from utils.file_handler import save_json, load_json


class TestValidators:
    def test_valid_domains(self):
        assert validate_domain("stripe.com") is True
        assert validate_domain("razorpay.com") is True

    def test_invalid_domains(self):
        assert validate_domain("not_a_domain") is False
        assert validate_domain("http://stripe.com") is False

    def test_clean_domain_strips_protocol(self):
        assert clean_domain("https://stripe.com/") == "stripe.com"
        assert clean_domain("http://www.paypal.com") == "paypal.com"

    def test_validate_email(self):
        assert validate_email("john@paypal.com") is True
        assert validate_email("invalid-email") is False

    def test_sanitize_name(self):
        assert sanitize_name("john doe") == "John"
        assert sanitize_name(None) == "there"


class TestHelpers:
    def test_safe_get_nested(self):
        d = {"a": {"b": {"c": 42}}}
        assert safe_get(d, "a", "b", "c") == 42
        assert safe_get(d, "a", "x", default="missing") == "missing"

    def test_chunk_list(self):
        assert chunk_list(list(range(10)), 3) == [[0,1,2],[3,4,5],[6,7,8],[9]]

    def test_rate_limit_error_is_api_error(self):
        err = RateLimitError("rate limited", status_code=429)
        assert isinstance(err, APIError)


class TestFileHandler:
    def test_save_and_load_json(self, tmp_path):
        path = str(tmp_path / "test.json")
        data = [{"name": "Alice", "email": "alice@example.com"}]
        save_json(data, path)
        assert load_json(path) == data

    def test_save_pydantic_models(self, tmp_path):
        path = str(tmp_path / "companies.json")
        save_json([Company(name="Stripe", domain="stripe.com")], path)
        assert load_json(path)[0]["name"] == "Stripe"

    def test_load_missing_file(self, tmp_path):
        assert load_json(str(tmp_path / "nonexistent.json")) == []


class TestModels:
    def test_company_model(self):
        c = Company(name="Razorpay", domain="razorpay.com")
        assert c.domain == "razorpay.com"

    def test_contact_defaults(self):
        c = Contact(name="John", title="CTO", company="paypal.com")
        assert c.email is None
        assert c.verified is None


class TestStage1:
    @patch("pipeline.stage1_find_companies.OceanService")
    def test_returns_companies(self, MockOcean):
        mock_service = MagicMock()
        mock_service.find_similar_companies.return_value = [Company(name="Razorpay", domain="razorpay.com")]
        from pipeline.stage1_find_companies import Stage1FindCompanies
        stage = Stage1FindCompanies()
        stage.service = mock_service
        with patch("pipeline.stage1_find_companies.save_json"):
            result = stage.run("stripe.com")
        assert len(result) == 1

    @patch("pipeline.stage1_find_companies.OceanService")
    def test_returns_empty_on_api_error(self, MockOcean):
        mock_service = MagicMock()
        mock_service.find_similar_companies.side_effect = APIError("error")
        from pipeline.stage1_find_companies import Stage1FindCompanies
        stage = Stage1FindCompanies()
        stage.service = mock_service
        assert stage.run("stripe.com") == []


class TestStage3:
    @patch("pipeline.stage3_verify_emails.EasyReachService")
    def test_filters_unverified(self, MockEasy):
        mock_service = MagicMock()
        def fake_resolve(contact):
            if contact.name == "Alice":
                contact.email = "alice@acme.com"
                contact.verified = True
            else:
                contact.verified = False
            return contact
        mock_service.resolve_email.side_effect = fake_resolve
        from pipeline.stage3_verify_emails import Stage3VerifyEmails
        stage = Stage3VerifyEmails()
        stage.service = mock_service
        contacts = [
            Contact(name="Alice", title="CEO", company="acme.com"),
            Contact(name="Bob", title="CTO", company="other.com"),
        ]
        with patch("pipeline.stage3_verify_emails.save_json"):
            result = stage.run(contacts)
        assert len(result) == 1 and result[0].name == "Alice"


class TestStage4:
    @patch("pipeline.stage4_send_emails.BrevoService")
    def test_sends_emails(self, MockBrevo):
        mock_service = MagicMock()
        mock_service.send_email.return_value = True
        from pipeline.stage4_send_emails import Stage4SendEmails
        stage = Stage4SendEmails()
        stage.service = mock_service
        contacts = [Contact(name="John Doe", title="CTO", company="paypal.com", email="john@paypal.com", verified=True)]
        with patch("pipeline.stage4_send_emails.save_json"):
            results = stage.run(contacts)
        assert results[0].status == OutreachStatus.SENT

    @patch("pipeline.stage4_send_emails.BrevoService")
    def test_marks_failed_on_error(self, MockBrevo):
        mock_service = MagicMock()
        mock_service.send_email.side_effect = APIError("SMTP error")
        from pipeline.stage4_send_emails import Stage4SendEmails
        stage = Stage4SendEmails()
        stage.service = mock_service
        contacts = [Contact(name="Alice", title="CEO", company="acme.com", email="alice@acme.com", verified=True)]
        with patch("pipeline.stage4_send_emails.save_json"):
            results = stage.run(contacts)
        assert results[0].status == OutreachStatus.FAILED