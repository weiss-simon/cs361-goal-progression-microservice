# Goal Progression Microservice

This service calculates how much of an activity remains. My Pomodoro app can send a session's duration and elapsed seconds. Other apps can send pages, tasks, or other numeric amounts instead. Both amounts must use the same unit.

The service does not run a timer or save sessions. Each request contains everything needed for one calculation. The calling app handles pauses, new sessions, and the display.

## Run

Python 3 is required. No extra packages are needed.

Open a terminal in this folder:

```text
python service.py
```

Keep it open. In a second terminal, run:

```text
python demo_client.py
```

On Windows, use `py` instead of `python` if needed. Stop the service with Ctrl+C. This is a local course demo server, bound to 127.0.0.1.

Default address: `http://127.0.0.1:5002/progress`.

The team plan also gives the profile service port 5002. If both run on the same computer, agree on separate ports. For this service, an alternate setup is:

```text
python service.py --port 5003
python demo_client.py --port 5003
python test_service.py --port 5003
```

Use the same agreed port in all clients. The endpoint and JSON fields do not change.

## Communication contract

### Request data

Send an HTTP POST to `/progress` with `Content-Type: application/json`.

Required fields:

- `total_amount`: a finite number greater than zero.
- `completed_amount`: a finite number greater than or equal to zero.

Integers and decimals are accepted. Strings, booleans, null, and non-finite numbers are rejected. Extra fields are ignored. Send a JSON object with a Content-Length header and a body no larger than 10000 bytes. Python's client below sets Content-Length automatically.

Example request:

```json
{
  "total_amount": 1500,
  "completed_amount": 600
}
```

Actual Python request code:

```python
import json
from urllib import request, error

body = json.dumps({"total_amount": 1500, "completed_amount": 600}).encode("utf-8")
message = request.Request(
    "http://127.0.0.1:5002/progress",
    data=body,
    headers={"Content-Type": "application/json"},
    method="POST"
)
```

### Receive data

Send the request and read its HTTP response. This continues the example above:

```python
try:
    with request.urlopen(message, timeout=5) as response:
        data = json.loads(response.read().decode("utf-8"))
        print(data["remaining_amount"])
        print(data["percent_remaining"])
        print(data["is_complete"])
except error.HTTPError as response:
    data = json.loads(response.read().decode("utf-8"))
    print(response.code, data["error"])
except (error.URLError, TimeoutError):
    print("The progress service is unavailable.")
```

Successful response: HTTP 200, Content-Type `application/json`.

```json
{
  "remaining_amount": 900,
  "percent_remaining": 60.0,
  "is_complete": false
}
```

- `remaining_amount`: total minus completed, with a minimum of zero.
- `percent_remaining`: remaining divided by total, multiplied by 100, rounded to two decimal places. JSON numbers may display as 60.0 rather than 60.00.
- `is_complete`: true when completed is at least total. Completion uses the input values, not the rounded percentage.

A value above the total is valid and returns zero remaining and true. Invalid input returns HTTP 400 with an `error` string, for example:

```json
{"error": "total_amount must be greater than zero."}
```

Missing fields, invalid numbers, invalid JSON, and a non-object body return HTTP 400. A wrong POST path returns HTTP 404. GET returns HTTP 405. These responses also contain JSON error messages. Clients should check the HTTP status and field names rather than depend on exact error wording.

### Sequence diagram

```mermaid
sequenceDiagram
    participant C as Calling program
    participant H as ProgressHandler
    participant P as calculate_progress
    C->>H: POST /progress with JSON amounts
    activate H
    H->>H: do_POST() reads and parses body
    alt Invalid JSON or request format
        H-->>C: send_json(400, error)
    else JSON parsed
        H->>P: calculate_progress(data)
        activate P
        P->>P: Validate amounts
        alt Invalid fields or values
            P-->>H: Raise ValueError
            H-->>C: send_json(400, error)
        else Valid amounts
            P->>P: Calculate remaining and completion
            P-->>H: Result dictionary
            H-->>C: send_json(200, result)
        end
        deactivate P
    end
    deactivate H
    C->>C: Parse JSON and display result or error
```

The handler and calculation function are parts of the same service process. The client is a separate process and communicates only through HTTP; it does not import the service code.

## Test the service

With the service running, use another terminal:

```text
python test_service.py
```

This checks the three main user stories, decimal inputs, rounding, invalid data, recovery after 10 bad requests, and 20 valid requests under two seconds each. Run these checks on your computer too.

The demo also shows the fourth planned story, Visual progress: it displays updated progress numbers for sample completed amounts. The samples are not a live countdown. In the Pomodoro app, the display belongs to the main app; it should request an update once per second using elapsed time that excludes pauses. Reset elapsed time to zero for each new study or break session. Main-app integration is a later step.

## Files

- `service.py`: HTTP server and calculation.
- `demo_client.py`: separate program that sends requests and displays responses.
- `test_service.py`: automated checks against the running server.

Keep this contract consistent with the team's agreed plan. Discuss any interface changes with teammates before changing them.
