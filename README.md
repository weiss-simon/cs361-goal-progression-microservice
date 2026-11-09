# cs361-goal-progression-microservice

This Python microservice will calculate progress toward a goal.

Other programs will send a target amount and a completed amount through an HTTP request. The service will return the percentage completed, the amount remaining, and whether the goal has been reached.

For example, a target of 120 and a completed amount of 75 will return 62.5% completed and 45 remaining.

The service can work with study minutes, pages read, completed tasks, or other numeric goals. Both amounts must use the same unit.

The planned endpoint is POST /progress, with JSON requests and responses.
