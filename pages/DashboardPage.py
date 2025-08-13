from utilities import configReader


class DashboardPage:
    def __init__(self, page):
        self.page = page

    def is_loaded(self) -> bool:
        locator_str = configReader.readConfig("locators", "dashboard_header_XPATH")
        return self.page.locator(locator_str).is_visible()
