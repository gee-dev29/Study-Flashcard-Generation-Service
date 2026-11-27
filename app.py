import json
import logging
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from flashcards import generate_cards


ROOT = Path(__file__).parent
MAX_LESSON_LENGTH = 40000
logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")


class FlashcardHandler(BaseHTTPRequestHandler):
    def _send(self, status, body, content_type):
        data = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/":
            self._send(200, (ROOT / "index.html").read_text(encoding="utf-8"), "text/html; charset=utf-8")
        elif path == "/api/sample":
            sample = (ROOT / "sample_lesson.txt").read_text(encoding="utf-8")
            self._send(200, json.dumps({"lesson": sample}), "application/json; charset=utf-8")
        else:
            self._send(404, json.dumps({"error": "Not found."}), "application/json; charset=utf-8")

    def do_POST(self):
        if urlparse(self.path).path != "/api/generate":
            self._send(404, json.dumps({"error": "Not found."}), "application/json; charset=utf-8")
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0 or length > MAX_LESSON_LENGTH:
                self._send(400, json.dumps({"error": "Lesson must be between 1 and 40,000 bytes."}), "application/json; charset=utf-8")
                return
            payload = json.loads(self.rfile.read(length))
            lesson = payload.get("lesson") if isinstance(payload, dict) else None
            if not isinstance(lesson, str) or not lesson.strip():
                self._send(400, json.dumps({"error": "Enter lesson text before generating cards."}), "application/json; charset=utf-8")
                return
            if len(lesson) > MAX_LESSON_LENGTH:
                self._send(400, json.dumps({"error": "Lesson must not exceed 40,000 characters."}), "application/json; charset=utf-8")
                return
            result = generate_cards(lesson)
            self._send(200, json.dumps(result), "application/json; charset=utf-8")
        except (json.JSONDecodeError, UnicodeDecodeError, ValueError) as error:
            logging.warning("Invalid generation request: %s", error)
            self._send(400, json.dumps({"error": "Request must contain valid JSON."}), "application/json; charset=utf-8")
        except Exception:
            logging.exception("Card generation failed")
            self._send(500, json.dumps({"error": "Card generation failed. Check the server log."}), "application/json; charset=utf-8")

    def log_message(self, format, *args):
        logging.info("%s - %s", self.address_string(), format % args)


def main():
    server = ThreadingHTTPServer(("127.0.0.1", 8000), FlashcardHandler)
    print("Flashcard tool running at http://127.0.0.1:8000")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping flashcard tool.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
