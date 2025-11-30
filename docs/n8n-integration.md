# n8n Integration Guide

This guide explains how to integrate DroidFlow AI with n8n for powerful agentic workflow automation. DroidFlow AI combines GELab-Zero's vision capabilities with n8n's workflow orchestration for intelligent Android automation.

## Overview

n8n is a workflow automation platform that can trigger GELab-Zero tasks via its REST API. This enables:

- **Scheduled automation** - Run Android tasks on a schedule
- **Event-driven workflows** - Trigger automation from external events
- **Multi-step pipelines** - Chain Android tasks with other services
- **Monitoring & logging** - Track automation results in n8n

## Prerequisites

- GELab-Zero API server running
- n8n instance (self-hosted or cloud)
- Android device connected

## Quick Start

### 1. Start DroidFlow AI Server

```bash
# From source
python -m src.api.server

# Or with Docker
docker-compose up -d
```

### 2. Import Sample Workflow

1. Open n8n
2. Go to **Workflows** → **Import**
3. Select `n8n-workflows/android-automation.json`
4. Update API URL if needed

### 3. Test the Connection

In n8n, add an HTTP Request node:

```
Method: GET
URL: http://localhost:8080/health
```

Execute to verify connectivity with DroidFlow AI.

## Integration Methods

### Method 1: HTTP Request Node

**Create Task:**
```json
{
  "method": "POST",
  "url": "http://localhost:8080/api/v1/tasks",
  "body": {
    "description": "Open Settings and navigate to Wi-Fi",
    "device_id": "emulator-5554",
    "timeout": 120
  }
}
```

**Check Status:**
```json
{
  "method": "GET",
  "url": "http://localhost:8080/api/v1/tasks/{{ $json.task.id }}"
}
```

### Method 2: Quick Execute

For simple tasks, use the quick execute endpoint:

```json
{
  "method": "POST",
  "url": "http://localhost:8080/api/v1/execute",
  "body": {
    "task": "Open Chrome and search for weather"
  }
}
```

### Method 3: Webhook Callbacks

Have GELab-Zero notify n8n when tasks complete:

**In n8n:**
1. Create a Webhook node
2. Set path: `/gelab-callback`
3. Note the webhook URL

**In task creation:**
```json
{
  "description": "Your automation task",
  "webhook_url": "https://your-n8n.com/webhook/gelab-callback"
}
```

## Sample Workflows

### Basic Scheduled Task

```
Schedule Trigger → HTTP Request (Create Task) → Wait → HTTP Request (Get Status) → IF → Process Result
```

**Schedule Trigger:**
- Every hour, every day

**HTTP Request (Create Task):**
```json
POST http://localhost:8080/api/v1/execute
{
  "task": "Take a screenshot of the home screen"
}
```

**Wait:**
- 10 seconds

**HTTP Request (Get Status):**
```json
GET http://localhost:8080/api/v1/tasks/{{ $json.task.id }}
```

### Webhook-Triggered Automation

```
Webhook Trigger → HTTP Request (List Devices) → IF (Devices Available) → HTTP Request (Create Task) → Respond
```

**Webhook Trigger:**
- Method: POST
- Path: /android-task

**Sample Request:**
```bash
curl -X POST https://your-n8n.com/webhook/android-task \
  -H "Content-Type: application/json" \
  -d '{"task": "Open Instagram"}'
```

### Multi-Device Parallel Execution

```
Start → HTTP Request (List Devices) → Split In Batches → HTTP Request (Create Task) → Merge → Aggregate Results
```

### Error Handling Workflow

```
HTTP Request → IF (Success) → Process Success
                           ↘ Error Workflow → Send Alert
```

## API Reference for n8n

### Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/v1/devices` | GET | List connected devices |
| `/api/v1/devices/connect` | POST | Connect to a device |
| `/api/v1/tasks` | POST | Create a new task |
| `/api/v1/tasks` | GET | List all tasks |
| `/api/v1/tasks/{id}` | GET | Get task status |
| `/api/v1/tasks/{id}` | DELETE | Cancel a task |
| `/api/v1/execute` | POST | Quick task execution |

### Task Request Schema

```json
{
  "description": "string (required)",
  "device_id": "string (optional)",
  "timeout": "integer (default: 120)",
  "priority": "integer (1-4, default: 2)",
  "webhook_url": "string (optional)",
  "metadata": "object (optional)"
}
```

### Task Response Schema

```json
{
  "task": {
    "id": "uuid",
    "description": "string",
    "device_id": "string",
    "status": "pending|running|completed|failed",
    "created_at": "datetime",
    "started_at": "datetime",
    "completed_at": "datetime",
    "duration": "float",
    "result": {
      "success": "boolean",
      "steps": "array",
      "final_screenshot": "string",
      "error": "string"
    }
  }
}
```

## Advanced Patterns

### Polling with Loop

```javascript
// Function node to check if should continue polling
const task = $input.item.json.task;
const maxAttempts = 30;
const currentAttempt = $('Loop').item.json.attempt || 0;

if (task.status === 'completed' || task.status === 'failed') {
  return { json: { done: true, task } };
}

if (currentAttempt >= maxAttempts) {
  return { json: { done: true, task, timeout: true } };
}

return { json: { done: false, attempt: currentAttempt + 1 } };
```

### Conditional Task Creation

```javascript
// Function node to build task based on input
const input = $input.item.json;

let task = {
  description: input.action,
  timeout: 60
};

if (input.action.includes('screenshot')) {
  task.timeout = 30;
  task.priority = 3;
}

if (input.urgent) {
  task.priority = 4;
}

return { json: { body: task } };
```

### Result Processing

```javascript
// Function node to process task results
const task = $input.item.json.task;
const result = task.result || {};

const summary = {
  taskId: task.id,
  success: result.success,
  duration: result.duration_seconds,
  stepsCount: (result.steps || []).length,
  hasScreenshot: !!result.final_screenshot,
  timestamp: new Date().toISOString()
};

// Extract any errors
if (!result.success) {
  summary.error = result.error;
  summary.failedStep = result.steps?.find(s => !s.success);
}

return { json: summary };
```

## Environment Variables

Configure these in n8n for flexibility:

```
GELAB_API_URL=http://localhost:8080
GELAB_API_KEY=your-api-key
GELAB_DEFAULT_DEVICE=emulator-5554
GELAB_DEFAULT_TIMEOUT=120
```

Use in nodes: `{{$env.GELAB_API_URL}}`

## Troubleshooting

### Connection Refused

1. Verify GELab-Zero is running: `curl http://localhost:8080/health`
2. Check firewall settings
3. If using Docker, ensure network connectivity

### Task Timeout

1. Increase timeout in task request
2. Check device connectivity: `adb devices`
3. Verify task description is clear and achievable

### Webhook Not Received

1. Verify webhook URL is accessible from GELab-Zero
2. Check n8n webhook is activated
3. Look for errors in GELab-Zero logs

### Slow Performance

1. Enable GPU acceleration on emulator
2. Reduce screenshot quality in config
3. Use fixed resolution

## Best Practices

1. **Use appropriate timeouts** - Set realistic timeouts based on task complexity
2. **Handle errors gracefully** - Always have error handling in workflows
3. **Log everything** - Use n8n's execution history for debugging
4. **Test manually first** - Verify tasks work via API before automating
5. **Use webhooks for long tasks** - Avoid polling for tasks > 30 seconds
6. **Monitor device health** - Periodically check device status

## Next Steps

- [Multi-Agent Workflows](multi-agent.md)
- [API Reference](api-reference.md)
- [Troubleshooting](troubleshooting.md)

