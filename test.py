events = [
    {"tool": "get_pod", "args": {"pod": "payments-1"}, "request_id": "r1"},
    {"tool": "get_pod", "args": {"pod": "payments-1"}, "request_id": "r2"},
    {"tool": "restart_pod", "args": {"pod": "payments-1"}, "request_id": "r3"},
    {"tool": "restart_pod", "args": {"pod": "payments-1"}, "request_id": "r4"},
    {"tool": "get_pod", "args": {"pod": "orders-1"}, "request_id": "r5"},
]

group = []
seen = set()
for event in events:
    tool = (event["tool"], event["args"]["pod"])

    if tool not in seen:
        seen.add(tool)
        group.append(event)

print(group)