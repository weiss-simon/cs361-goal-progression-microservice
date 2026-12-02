import argparse
import json
from urllib import request, error


def request_progress(url, total, completed):
    data = {'total_amount': total, 'completed_amount': completed}
    print('\nSending:', json.dumps(data))
    body = json.dumps(data).encode('utf-8')
    message = request.Request(url, data=body,
                              headers={'Content-Type': 'application/json'}, method='POST')
    try:
        with request.urlopen(message, timeout=5) as response:
            result = json.loads(response.read().decode('utf-8'))
            print('HTTP status:', response.status)
    except error.HTTPError as response:
        result = json.loads(response.read().decode('utf-8'))
        print('HTTP status:', response.code)
    print('Received:', json.dumps(result))
    return result


def main():
    parser = argparse.ArgumentParser(description='Try the progress service')
    parser.add_argument('--port', type=int, default=5002)
    args = parser.parse_args()
    url = f'http://127.0.0.1:{args.port}/progress'
    print('Pomodoro example: total duration is 1500 seconds.')
    print('These are sample elapsed values, not a live timer.')
    try:
        for elapsed in (0, 600, 1500, 1510):
            result = request_progress(url, 1500, elapsed)
            print(f"Progress: {100 - result['percent_remaining']:.2f}% completed, "
                  f"{result['percent_remaining']}% remaining")
            print('Complete:', result['is_complete'])
        print('\nInvalid input example:')
        request_progress(url, 0, 10)
        print('\nAnother valid request after the error:')
        request_progress(url, 3, 1)
    except (error.URLError, TimeoutError, ConnectionError) as problem:
        print(f'Cannot reach the service: {problem}')
        print('Start service.py in another terminal using the same port.')


if __name__ == '__main__':
    main()
