import pytest
import allure
from pages.OrangeHRMLoginPage import LoginPage
from pages.DashboardPage import DashboardPage
from utilities import configReader
from utilities import dataProvider
from testcases.BaseTest import BaseTest


@allure.feature("OrangeHRM Login")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.usefixtures("page", "log_on_failure")
class TestOrangeHRMLogin(BaseTest):

    @allure.story("Login with credentials from Excel (LoginTest sheet)")
    @pytest.mark.parametrize("username,password,expected", dataProvider.get_data("LoginTest"))
    def test_login(self, page, username, password, expected):
        base_url = configReader.readConfig("basic info", "url")
        login = LoginPage(page)
        dash = DashboardPage(page)

        with allure.step("Navigate to login page"):
            login.navigate(base_url)

        with allure.step("Perform login"):
            login.do_login(username, password)

        page.wait_for_timeout(1500)

        if expected == "success":
            assert dash.is_loaded(), "Dashboard was not visible after login"
        else:
            error_locator = page.locator(configReader.readConfig("locators", "login_error_XPATH"))
            assert error_locator.is_visible(), "Expected login error not visible"
