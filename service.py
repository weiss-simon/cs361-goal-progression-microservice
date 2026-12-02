import argparse
import json
import math
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


def calculate_progress(data):
    if not isinstance(data, dict):
        raise ValueError('Send a JSON object with total_amount and completed_amount.')

    for field in ('total_amount', 'completed_amount'):
        if field not in data:
            raise ValueError(f'Missing field: {field}.')
        value = data[field]
        if type(value) not in (int, float):
            raise ValueError(f'{field} must be a finite number.')
        try:
            valid = math.isfinite(value)
        except OverflowError:
            valid = False
        if not valid:
            raise ValueError(f'{field} must be a finite number.')

    total = data['total_amount']
    completed = data['completed_amount']
    if total <= 0:
        raise ValueError('total_amount must be greater than zero.')
    if completed < 0:
        raise ValueError('completed_amount cannot be negative.')

    remaining = max(0, total - completed)
    return {
        'remaining_amount': remaining,
        'percent_remaining': round((remaining / total) * 100, 2),
        'is_complete': completed >= total
    }


class ProgressHandler(BaseHTTPRequestHandler):
    def send_json(self, status, data):
        body = json.dumps(data, allow_nan=False).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)
        print(f'Response {status}: {body.decode()}', flush=True)

    def do_POST(self):
        if self.path != '/progress':
            self.send_json(404, {'error': 'Use /progress.'})
            return
        if self.headers.get_content_type() != 'application/json':
            self.send_json(400, {'error': 'Use Content-Type: application/json.'})
            return
        try:
            size = int(self.headers.get('Content-Length', '0'))
            if not 1 <= size <= 10000:
                raise ValueError('Send a JSON body between 1 and 10000 bytes.')
            body = self.rfile.read(size).decode('utf-8')
            print(f'Request POST /progress: {body}', flush=True)
            data = json.loads(body)
            result = calculate_progress(data)
        except (json.JSONDecodeError, UnicodeDecodeError):
            self.send_json(400, {'error': 'Send valid JSON with total_amount and completed_amount.'})
            return
        except ValueError as error:
            self.send_json(400, {'error': str(error)})
            return
        self.send_json(200, result)

    def do_GET(self):
        self.send_json(405, {'error': 'Use POST /progress with a JSON body.'})

    def log_message(self, format, *args):
        # Request and response details are printed above.
        pass


def main():
    parser = argparse.ArgumentParser(description='Goal Progression microservice')
    parser.add_argument('--port', type=int, default=5002)
    args = parser.parse_args()
    try:
        server = ThreadingHTTPServer(('127.0.0.1', args.port), ProgressHandler)
    except OSError as error:
        print(f'Could not start the service: {error}')
        print('Close the other program using this port or choose --port 5003.')
        return
    print(f'Service running at http://127.0.0.1:{args.port}/progress', flush=True)
    print('Press Ctrl+C to stop.', flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print('\nService stopped.')
    finally:
        server.server_close()


if __name__ == '__main__':
    main()
