from flask import Flask, request, jsonify
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
from selenium.common.exceptions import TimeoutException
import time

app = Flask(__name__)

options = Options()
options.add_argument("--disable-dev-shm-usage")
options.add_argument("--no-sandbox")
options.add_argument("--disable-gpu")
options.add_argument("--start-maximized")
options.add_argument("--remote-debugging-port=9222")

options.add_argument("--user-data-dir=/home/seluser/waprofile")
options.add_argument("--profile-directory=Default")

driver = webdriver.Remote(
    command_executor="http://selenium-hub:4444/wd/hub",
    options=options
)

driver.get("https://web.whatsapp.com")

@app.route("/send-message", methods=["POST"])
def send():
    data = request.get_json()
    number = data["number"]
    message = data["message"]

    parts = [p.strip() for p in message.split("[[nl]]")]
    driver.get(f"https://web.whatsapp.com/send?phone=91{number}")

    try:
        msg_box = WebDriverWait(driver, 120).until(
            EC.element_to_be_clickable((
                By.XPATH,
                "//div[@data-testid='conversation-compose-box-input' or "
                "(@contenteditable='true' and @role='textbox' and @aria-placeholder='Type a message')]"
            ))
        )
        time.sleep(1)

        actions = ActionChains(driver)
        actions.move_to_element(msg_box).click(msg_box)
        
        for idx, part in enumerate(parts):
            actions.send_keys(part)
            if idx < len(parts) - 1:
                actions.key_down(Keys.SHIFT).send_keys(Keys.ENTER).key_up(Keys.SHIFT)
        actions.perform()

        time.sleep(0.7)
        msg_box.send_keys(Keys.ENTER) 

        return {"status": True, "message": "Message sent successfully!"}
    
    except TimeoutException:
        return {"status": False, "details": "Timeout while locating chat input"}, 500
    except Exception as e:
        return {"status": False, "details": str(e)}, 500


if __name__ == "__main__":
    app.run("0.0.0.0", 5000)
