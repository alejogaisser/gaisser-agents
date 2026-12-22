# 0016. The architect gets the problem, not a method

- Date: 2026-12-22
- Status: accepted
- Decision: The architect's prompt says what it receives and what others read, not how to think. It inherits the session's model and tools, may run code outside the project, and may challenge the request. The `session` model tier renders `model: inherit`.
- Reason: The owner's priority is that the prompt must not limit the model's ability to solve problems; the cost is that the ban on editing project code is now only text.
