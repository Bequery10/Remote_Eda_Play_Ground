from genericpath import isfile
import os
import platform
from time import sleep
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select
from selenium.common.exceptions import NoSuchElementException
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service
import pickle
from selenium.webdriver.common.keys import Keys
import json


def initialize_driver(user_data_dir, profile_dir):
    options = webdriver.ChromeOptions()
    options.add_argument(f"user-data-dir={user_data_dir}")
    options.add_argument(f"profile-directory={profile_dir}")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option("useAutomationExtension", False)
    if first_time == "False":
        options.add_argument("--headless")
    options.add_argument("--disable-gpu")  # Disable GPU acceleration (optional)
    options.add_argument("--window-size=1920,1080")  # Set window size (optional)

    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)
    return driver


def login_to_google(driver):
    try:
        google_login_button = driver.find_element(By.ID, "google_login")
        google_login_button.click()
    except Exception as e:
        print(f"Google login button not found: {e}")


def select_simulator_and_language(driver, language, simulator):
    driver.execute_script("""
        var divs = document.querySelectorAll('.col-md-12');
        divs.forEach(function(div) {
            div.style.display = 'block';
        });
    """)

    testbench_language_dropdown = Select(
        driver.find_element(By.ID, "testbenchLanguage")
    )
    testbench_language_dropdown.select_by_visible_text(language)
    simulator_dropdown = Select(driver.find_element(By.ID, "simulator"))
    simulator_dropdown.select_by_visible_text(simulator)


def input_code(driver, tab_id, file_path):
    link = driver.find_element(By.XPATH, f'//*[@href="#{tab_id}"]')
    link.click()

    code = open(file_path, "r").read()

    driver.execute_script(
        f"""
        var codeMirror = document.querySelector('#{tab_id} .CodeMirror').CodeMirror;
        codeMirror.setValue(arguments[0]);
    """,
        code,
    )


def run_simulation(driver):
    run_button = driver.find_element(By.ID, "runButton")
    run_button.click()
    WebDriverWait(driver, 60).until(
        EC.presence_of_element_located((By.CLASS_NAME, "EXIT"))
    )


def create_new_tab(driver, filename, file_path):
    tab = driver.find_element(By.ID, "testbenchTabsAdd")
    tab.click()

    WebDriverWait(driver, 10).until(
        EC.visibility_of_element_located((By.ID, "testbenchAddTabDialog"))
    )

    # Enter the filename
    filename_input = driver.find_element(By.ID, "testbenchTabName")
    filename_input.send_keys(filename)

    # Click the "Create file" button
    create_button = driver.find_element(By.ID, "testbenchAddButton")
    create_button.click()
    WebDriverWait(driver, 60).until(
        EC.presence_of_element_located((By.XPATH, f'//*[@href="#testbench1"]'))
    )

    input_code(driver, "testbench1", file_path)


def print_results(driver):
    stdout_elements = driver.find_elements(By.CLASS_NAME, "STDOUT")
    command_elements = driver.find_elements(By.CLASS_NAME, "COMMAND")
    stdout_text = "\n".join([element.text for element in stdout_elements])
    command_text = "\n".join([element.text for element in command_elements])

    print("STDOUT:")
    print(stdout_text)

    print("\nCOMMAND:")
    print(command_text)


def get_chrome_dir():
    system = platform.system()
    if system == "Windows":
        chrome_dir = os.path.join(
            os.getenv("LOCALAPPDATA"), "Google", "Chrome", "User Data"
        )
    elif system == "Darwin":  # macOS
        chrome_dir = os.path.expanduser("~/Library/Application Support/Google/Chrome")
    elif system == "Linux":
        chrome_dir = os.path.expanduser("~/.config/google-chrome")
    else:
        raise Exception("Unsupported operating system")

    return chrome_dir


def main():

    user_data_dir = get_chrome_dir()

    # Change these variables according to your system
    # --------------------------------------------------
    with open("config.json", "r", encoding="utf-8") as f:
        config = json.load(f)

    profile_dir = config["profile_dir"]
    language = config["language"]
    simulator = config["simulator"]

    testbench_path = config["testbench_path"]
    design_path = config["design_path"]
    hexfile_path = config["hexfile_path"]
    global first_time  # To run headless mode only for the first time so you can log in with gmail, set first_time = False after that
    first_time = config["first_time"]

    # --------------------------------------------------

    driver = initialize_driver(user_data_dir, profile_dir)
    driver.get("https://www.edaplayground.com")

    login_to_google(driver)
    WebDriverWait(driver, 60).until(
        EC.presence_of_element_located((By.ID, "testbenchLanguage"))
    )
    select_simulator_and_language(driver, language, simulator)

    while True:
        input_code(driver, "testbench0", testbench_path)
        input_code(driver, "design0", design_path)

        if os.path.isfile(hexfile_path):
            create_new_tab(driver, "hexfile.dat", hexfile_path)

            WebDriverWait(driver, 60).until(
                EC.presence_of_element_located((By.XPATH, f'//*[@href="#testbench1"]'))
            )

        run_simulation(driver)
        print_results(driver)

        key = input("Press q to quit, any other key to re-run: ")
        if key == "q":
            break

    driver.quit()


if __name__ == "__main__":
    main()
