import playwright_stealth
from playwright_stealth.stealth import Stealth
import pytest
import json
import os
import urllib.parse
import re
from playwright.sync_api import sync_playwright
# import playwright_stealth
from browserstack.local import Local
from pages.login_page import LoginPage
from pages.transfer_page import TransferPage
from pages.approval_page import ApprovalPage

# Credentials
BS_USER = "paulgoddeydike_N7Ulb9"
BS_KEY = "HdqEGZzyDPtzKqEDAhLp"

@pytest.fixture(scope="session")
def browser_config(request):
    """Fallback fixture for when pytest_generate_tests is bypassed by PyCharm UI"""
    return {"browser": "chrome", "os": "Windows", "os_v": "11"}

# --- 1. CLI OPTIONS & DYNAMIC PARAMETRIZATION ---

def pytest_addoption(parser):
    parser.addoption("--env", action="store", default="local", help="local or bstack")


# def pytest_generate_tests(metafunc):
#     if "browser_config" in metafunc.fixturenames:
#         env = metafunc.config.getoption("--env").lower()
#         if env == "bstack":
#             browsers = [
#                 {"browser": "chrome", "os": "Windows", "os_v": "11"},
#                 {"browser": "firefox", "os": "Windows", "os_v": "10"}
#             ]
#         else:
#             browsers = [{"browser": "chrome", "os": "local"}]
#         metafunc.parametrize("browser_config", browsers, scope="session")

@pytest.fixture(scope="session")
def browser(request, browser_type, browser_config):
    env = request.config.getoption("--env").lower()

    if env == "bstack":
        # 1. Simplified and verified capabilities
        caps = {
            "browser": browser_config["browser"],
            "browser_version": "latest",  # Using 'latest' is more stable
            "os": browser_config["os"],
            "os_version": browser_config["os_v"],
            "browserstack.user": BS_USER,
            "browserstack.key": BS_KEY,
            "browserstack.playwrightVersion": "1.42.0",
            "browserstack.connector": "playwright",  # Explicitly set the connector
        }

        # 2. Use the BrowserStack Playwright-specific endpoint
        # NOTE: We use the direct playwright endpoint instead of cdp for better stability
        # import urllib.parse
        encoded_caps = urllib.parse.quote(json.dumps(caps))
        bstack_url = f"wss://cdp.browserstack.com/playwright?caps={encoded_caps}"

        # 3. Connect
        browser = browser_type.connect_over_cdp(bstack_url)
        yield browser
        browser.close()
    else:
        browser = browser_type.launch(headless=False)
        yield browser
        browser.close()

# --- 2. DATA & TUNNEL FIXTURES ---

@pytest.fixture(scope="session")
def app_config():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_path = os.path.join(base_dir, "data", "app_data.json")
    with open(data_path) as f:
        return json.load(f)


@pytest.fixture(scope="session", autouse=True)
def manage_tunnel(request):
    if request.config.getoption("--env").lower() == "bstack":
        bs_local = Local()
        bs_local.start(**{"key": BS_KEY})
        yield
        bs_local.stop()
    else:
        yield


# @pytest.fixture(scope="session")
# def browser_type_launch_args(browser_type_launch_args):
#     return {
#         **browser_type_launch_args,
#         "slow_mo": 500,  # <-- slow_mo belongs HERE (Launch phase)
#         "args": ["--start-maximized"]
#     }

# --- 3. THE STEALTH ENGINE ---

@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    """
    Sets global browser arguments to look like a real user.
    """
    return {
        **browser_context_args,
        # "viewport": {"width": 1920, "height": 1080},
        "viewport": None,
        # "slow_mo": 500,
        "ignore_https_errors": True,  # Critical for banking port 6443
        "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
    }


@pytest.fixture(autouse=True)
def apply_stealth(page):
    """
    Manually overrides browser fingerprints BEFORE any page navigation occurs.
    """
    page.add_init_script("""
        # Remove the 'webdriver' flag
        Object.defineProperty(navigator, 'webdriver', { get: () => undefined });

        # Mock Chrome's runtime object
        window.chrome = { runtime: {} };

        # Ensure languages are set consistently
        Object.defineProperty(navigator, 'languages', { get: () => ['en-US', 'en'] });

        # Mock plugins length (empty lists are a bot signal)
        Object.defineProperty(navigator, 'plugins', { get: () => [1, 2, 3, 4, 5] });
    """)
    yield
# def apply_stealth(page):
#     # This manually removes the "I am a bot" flag that banks look for
#     page.add_init_script("""
#         Object.defineProperty(navigator, 'webdriver', {
#             get: () => undefined
#         });
#         window.chrome = { runtime: {} };
#         Object.defineProperty(navigator, 'languages', {
#             get: () => ['en-US', 'en']
#         });
#     """)
#     yield


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    if report.when == "call" and report.failed:
        page = item.funcargs.get("page")
        if page:
            # Save a picture of the failure
            page.screenshot(path="failure_screenshot.png")
            # Save the HTML to see if there's an iframe
            with open("failure_source.html", "w", encoding="utf-8") as f:
                f.write(page.content())
            print("\nDEBUG: Screenshot and HTML source saved for failure.")

# --- 4. PAGE OBJECT INJECTION ---

# @pytest.fixture
# def login_page(page, app_config):
#     # Set high timeouts for slow banking backends
#     page.set_default_navigation_timeout(90000)
#     page.set_default_timeout(45000)
#
#     lp = LoginPage(page)
#
#     # Use 'commit' or 'domcontentloaded' to bypass slow tracking scripts
#     # that often trigger bot-detection timeouts
#     page.goto(app_config["base_url"], wait_until="domcontentloaded")
#     page.wait_for_load_state("networkidle")
#     return lp


@pytest.fixture
def login_page(page, app_config):
    # Standard banking timeouts
    page.set_default_navigation_timeout(60000)
    page.set_default_timeout(30000)

    lp = LoginPage(page)
    url = app_config["base_url"]

    # 1. Attempt navigation
    try:
        # 'commit' is faster than 'load' - it triggers as soon as the HTML starts arriving
        page.goto(url, wait_until="commit")
    except Exception as e:
        print(f"Initial navigation timed out, forcing reload: {e}")
        page.reload(wait_until="domcontentloaded")

    # 2. Aggressive Element Check
    # We use a locator with a short timeout to see if the field is actually there
    username_field = page.locator("input[name='username'], #username, .login-input").first

    try:
        # Wait specifically for the element to be attached to DOM, even if not visible
        username_field.wait_for(state="attached", timeout=20000)
        print("Login field detected.")
    except:
        print("Field not found. Page might be blank or blocked. Check failure_screenshot.png")
        page.screenshot(path="debug_blank_page.png")
        # Optional: Force a cache-clearing reload if still not found
        page.keyboard.press("Control+F5")

    return lp

@pytest.fixture
def transfer_page(page):
    return TransferPage(page)


@pytest.fixture
def approval_page(page):
    return ApprovalPage(page)