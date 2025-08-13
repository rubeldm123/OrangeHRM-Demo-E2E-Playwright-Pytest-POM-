from pages.BasePage import BasePage
from utilities import configReader
from playwright.sync_api import expect


class LoginPage(BasePage):
    def __init__(self, page):
        super().__init__(page)

    def navigate(self, base_url: str):
        self.page.goto(base_url)

    def set_username(self, value: str):
        self.type("username_CSS", value)

    def set_password(self, value: str):
        self.type("password_CSS", value)

    def clear_username(self):
        self.page.locator(configReader.readConfig("locators", "username_CSS")).clear()

    def clear_password(self):
        self.page.locator(configReader.readConfig("locators", "password_CSS")).clear()

    def submit(self):
        self.click("login_BTN_CSS")

    def do_login(self, username: str, password: str):
        self.set_username(username)
        self.set_password(password)
        self.submit()

    def press_enter_to_submit(self):
        self.page.keyboard.press("Enter")

    def is_invalid_error_visible(self) -> bool:
        loc = self.page.locator(configReader.readConfig("locators", "login_error_XPATH"))
        return loc.is_visible()

    def required_messages_count(self) -> int:
        loc = self.page.locator(configReader.readConfig("locators", "required_msg_XPATH"))
        return loc.count()

    def is_password_masked(self) -> bool:
        # OrangeHRM uses <input type="password"> for password
        locator = self.page.locator(configReader.readConfig("locators", "password_CSS"))
        return locator.get_attribute("type") == "password"

    def click_forgot_password(self):
        self.page.locator(configReader.readConfig("locators", "forgot_password_LINK_XPATH")).click()

    def on_reset_password_page(self) -> bool:
        loc = self.page.locator(configReader.readConfig("locators", "reset_header_XPATH"))
        return loc.is_visible()
