
from flask import Flask, request, jsonify
import subprocess
import logging
from pathlib import Path
from threading import Lock

app = Flask(__name__)

PROJECT_DIR = Path(__file__).resolve().parent.parent
PLAYBOOK = PROJECT_DIR / "ansible" / "restart-nginx.yml"
INVENTORY = PROJECT_DIR / "ansible" / "inventory.ini"
LOG_FILE = PROJECT_DIR / "logs" / "healing.log"

LOG_FILE.parent.mkdir(exist_ok=True)

logging.basicConfig(
    filename=str(LOG_FILE),
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s"
)

recovery_lock = Lock()


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "webhook_running"}), 200


@app.route("/webhook", methods=["POST"])
def webhook():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON"}), 400

    alerts = data.get("alerts", [])

    for alert in alerts:

        labels = alert.get("labels", {})

        alert_name = labels.get("alertname")
        alert_status = alert.get("status")

        if alert_name != "NginxDown":
            logging.info("Ignoring alert: %s", alert_name)
            continue

        if alert_status != "firing":
            continue

        if not recovery_lock.acquire(blocking=False):
            logging.warning("Recovery already running.")
            return jsonify({
                "status": "recovery_in_progress"
            }), 200

        try:
            logging.warning(
                "NGINX failure detected. Starting Ansible recovery."
            )

            result = subprocess.run(
                [
                    "ansible-playbook",
                    "-i", str(INVENTORY),
                    str(PLAYBOOK)
                ],
                cwd=str(PROJECT_DIR),
                capture_output=True,
                text=True,
                timeout=90
            )

            logging.info(result.stdout)

            if result.returncode == 0:
                logging.info("NGINX recovery successful.")
                return jsonify({
                    "status": "recovery_successful"
                }), 200

            logging.error("Ansible failed: %s", result.stderr)

            return jsonify({
                "status": "recovery_failed"
            }), 500

        except subprocess.TimeoutExpired:
            logging.error("Ansible recovery timed out.")

            return jsonify({
                "status": "recovery_timeout"
            }), 500

        except Exception:
            logging.exception("Unexpected webhook error.")

            return jsonify({
                "status": "error"
            }), 500

        finally:
            recovery_lock.release()

    return jsonify({"status": "no_recovery_required"}), 200


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5001,
        debug=False
    )
