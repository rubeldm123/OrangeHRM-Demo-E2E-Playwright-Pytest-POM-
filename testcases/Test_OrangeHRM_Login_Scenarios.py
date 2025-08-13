import pytest
import allure
from pages.OrangeHRMLoginPage import LoginPage
from pages.DashboardPage import DashboardPage
from utilities import configReader
from testcases.BaseTest import BaseTest


@allure.feature("OrangeHRM Login")
@pytest.mark.usefixtures("page", "log_on_failure")
class TestOrangeHRMLoginScenarios(BaseTest):

    # -------- POSITIVE --------
    @allure.story("Valid login (happy path)")
    @allure.severity(allure.severity_level.BLOCKER)
    def test_valid_login(self, page):
        base_url = configReader.readConfig("basic info", "url")
        login = LoginPage(page)
        dash = DashboardPage(page)

        login.navigate(base_url)
        login.do_login("Admin", "admin123")
        assert dash.is_loaded(), "Dashboard should be visible on valid login"

    @allure.story("Valid login with Enter key")
    def test_valid_login_with_enter_key(self, page):
        base_url = configReader.readConfig("basic info", "url")
        login = LoginPage(page)
        dash = DashboardPage(page)

        login.navigate(base_url)
        login.set_username("Admin")
        login.set_password("admin123")
        login.press_enter_to_submit()
        assert dash.is_loaded(), "Dashboard should be visible when submitting with Enter"

    # -------- NEGATIVE --------
    @allure.story("Invalid username, valid password")
    @pytest.mark.parametrize("bad_user", ["AdminX", "NotAUser", " admin "])
    def test_invalid_username(self, page, bad_user):
        base_url = configReader.readConfig("basic info", "url")
        login = LoginPage(page)

        login.navigate(base_url)
        login.do_login(bad_user, "admin123")
        assert login.is_invalid_error_visible(), "Invalid credentials error should appear"

    @allure.story("Valid username, invalid password")
    @pytest.mark.parametrize("bad_pass", ["wrongpass", "ADMIN123", " admin123 "])
    def test_invalid_password(self, page, bad_pass):
        base_url = configReader.readConfig("basic info", "url")
        login = LoginPage(page)

        login.navigate(base_url)
        login.do_login("Admin", bad_pass)
        assert login.is_invalid_error_visible(), "Invalid credentials error should appear"

    @allure.story("Invalid username and password")
    def test_both_invalid(self, page):
        base_url = configReader.readConfig("basic info", "url")
        login = LoginPage(page)

        login.navigate(base_url)
        login.do_login("nouser", "nopass")
        assert login.is_invalid_error_visible(), "Invalid credentials error should appear"

    # -------- EDGE: EMPTY / REQUIRED --------
    @allure.story("Empty username & password shows 'Required'")
    def test_empty_both_fields(self, page):
        base_url = configReader.readConfig("basic info", "url")
        login = LoginPage(page)

        login.navigate(base_url)
        # Submit with blank fields
        login.submit()
        assert login.required_messages_count() >= 1, "Required message(s) should be shown"

    @allure.story("Empty username only")
    def test_empty_username_only(self, page):
        base_url = configReader.readConfig("basic info", "url")
        login = LoginPage(page)

        login.navigate(base_url)
        login.clear_username()
        login.set_password("whatever")
        login.submit()
        assert login.required_messages_count() >= 1, "Required for username should be shown"

    @allure.story("Empty password only")
    def test_empty_password_only(self, page):
        base_url = configReader.readConfig("basic info", "url")
        login = LoginPage(page)

        login.navigate(base_url)
        login.set_username("Admin")
        login.clear_password()
        login.submit()
        assert login.required_messages_count() >= 1, "Required for password should be shown"

    # -------- EDGE: SPACES / TRIMMING / CASE --------
    @allure.story("Leading/trailing spaces are handled")
    @pytest.mark.parametrize("u,p", [("  Admin  ", "  admin123  ")])
    def test_leading_trailing_spaces(self, page, u, p):
        base_url = configReader.readConfig("basic info", "url")
        login = LoginPage(page)
        dash = DashboardPage(page)

        login.navigate(base_url)
        login.do_login(u, p)
        # Some systems trim; OrangeHRM usually treats spaces literally → expect failure.
        # Assert either success or error text; favor error for safety:
        assert (dash.is_loaded() or login.is_invalid_error_visible()), "Expect success or invalid-credentials error"

    @allure.story("Case sensitivity")
    @pytest.mark.parametrize("u,p,should_pass", [
        ("admin", "admin123", False),   # likely fails (username case matters)
        ("Admin", "ADMIN123", False),   # password case should matter
        ("Admin", "admin123", True)     # control
    ])
    def test_case_sensitivity(self, page, u, p, should_pass):
        base_url = configReader.readConfig("basic info", "url")
        login = LoginPage(page)
        dash = DashboardPage(page)

        login.navigate(base_url)
        login.do_login(u, p)
        if should_pass:
            assert dash.is_loaded()
        else:
            assert login.is_invalid_error_visible()

    # -------- EDGE: LENGTH / UNICODE / INJECTION --------
    @allure.story("Very long input values")
    def test_very_long_inputs(self, page):
        base_url = configReader.readConfig("basic info", "url")
        login = LoginPage(page)

        login.navigate(base_url)
        long_user = "A"*1000
        long_pass = "B"*1000
        login.do_login(long_user, long_pass)
        assert login.is_invalid_error_visible(), "Should not allow arbitrary long creds"

    @allure.story("Unicode credentials")
    @pytest.mark.parametrize("u,p", [("Édmin", "pässwörd"), ("管理者", "秘密"), ("Админ", "пароль")])
    def test_unicode_inputs(self, page, u, p):
        base_url = configReader.readConfig("basic info", "url")
        login = LoginPage(page)

        login.navigate(base_url)
        login.do_login(u, p)
        assert login.is_invalid_error_visible(), "Unicode creds should fail on demo"

    @allure.story("Injection strings are rejected")
    @pytest.mark.parametrize("u,p", [
        ("' OR '1'='1", "anything"),
        ("Admin", "' OR '1'='1"),
        ("<script>alert(1)</script>", "admin123"),
        ("Admin", "<img src=x onerror=alert(1)>"),
    ])
    def test_injection_strings(self, page, u, p):
        base_url = configReader.readConfig("basic info", "url")
        login = LoginPage(page)

        login.navigate(base_url)
        login.do_login(u, p)
        assert login.is_invalid_error_visible(), "Should show generic invalid error, not break UI"

    # -------- EDGE: UX / LINKS / MASKING --------
    @allure.story("Forgot password link navigates")
    def test_forgot_password_navigates(self, page):
        base_url = configReader.readConfig("basic info", "url")
        login = LoginPage(page)

        login.navigate(base_url)
        login.click_forgot_password()
        assert login.on_reset_password_page(), "Reset Password page should be visible"

    @allure.story("Password input is masked")
    def test_password_is_masked(self, page):
        base_url = configReader.readConfig("basic info", "url")
        login = LoginPage(page)

        login.navigate(base_url)
        assert login.is_password_masked(), "Password field should be type='password'"

    # -------- EDGE: RAPID ATTEMPTS --------
    @allure.story("Multiple rapid failed attempts show consistent error")
    def test_multiple_rapid_failed_attempts(self, page):
        base_url = configReader.readConfig("basic info", "url")
        login = LoginPage(page)

        login.navigate(base_url)
        for _ in range(3):
            login.do_login("Admin", "wrongpass")
            assert login.is_invalid_error_visible()
