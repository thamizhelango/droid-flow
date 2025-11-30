# n8n Workflows for DroidFlow AI

This directory contains ready-to-import n8n workflows for Android automation with DroidFlow AI - combining GELab-Zero vision agent, n8n orchestration, and agentic AI capabilities.

## Workflows

### 1. `android-automation.json`

**Basic Android Automation Workflow**

A simple workflow that demonstrates:
- Scheduled task execution
- HTTP requests to GELab-Zero API
- Task status polling
- Success/failure handling

**Use case:** Automated scheduled tasks like taking screenshots, checking app states, or running maintenance tasks.

### 2. `multi-agent-pipeline.json`

**Advanced Multi-Agent Pipeline**

A webhook-triggered workflow for complex automation:
- Webhook endpoint for external triggers
- Device discovery and selection
- Dynamic task creation
- Polling loop for task completion
- Structured response handling

**Use case:** Integration with external systems, CI/CD pipelines, or other automation platforms.

## How to Import

1. Open your n8n instance
2. Click on **Workflows** → **Add Workflow**
3. Click the **⋮** menu → **Import from File**
4. Select the desired workflow JSON file
5. Update the GELab-Zero API URL if needed (default: `http://localhost:8080`)
6. Activate the workflow

## Configuration

### DroidFlow AI API URL

By default, workflows connect to `http://localhost:8080`. Update this in the HTTP Request nodes if your DroidFlow AI server is running elsewhere.

### Environment Variables (Optional)

Set these in n8n for flexibility:

```
DROIDFLOW_API_URL=http://localhost:8080
DROIDFLOW_API_KEY=your-api-key
```

Then use `{{$env.DROIDFLOW_API_URL}}` in HTTP Request nodes.

## Workflow Customization

### Adding Webhook Callbacks

DroidFlow AI can notify n8n when tasks complete:

```json
{
  "description": "Your task",
  "webhook_url": "https://your-n8n.com/webhook/gelab-callback"
}
```

Create a Webhook Trigger node in n8n to receive these callbacks.

### Error Handling

Add error handling with:
- **Error Trigger** node for workflow-level errors
- **IF** node to check task status
- **Set** node to format error responses

### Parallel Execution

For multiple devices:
1. Use **Split In Batches** to iterate over devices
2. Configure parallel execution in workflow settings
3. Use **Merge** node to combine results

## Example API Calls

### Quick Execute (Simple)

```json
POST /api/v1/execute
{
  "task": "Open Settings and navigate to Wi-Fi"
}
```

### Full Task (Advanced)

```json
POST /api/v1/tasks
{
  "description": "Open Chrome and search for weather",
  "device_id": "emulator-5554",
  "timeout": 120,
  "priority": 2,
  "webhook_url": "https://n8n.example.com/webhook/callback",
  "metadata": {
    "source": "n8n",
    "workflow": "daily-automation"
  }
}
```

### Check Status

```json
GET /api/v1/tasks/{task_id}
```

## Tips

1. **Use Wait nodes** between task creation and status checks
2. **Set appropriate timeouts** in HTTP Request nodes
3. **Enable workflow history** for debugging
4. **Use credentials** for API keys instead of hardcoding
5. **Test with manual execution** before enabling triggers

## Support

For issues or questions:
- Check DroidFlow AI logs: `docker logs droidflow-ai`
- Verify ADB connection: `adb devices`
- Test API directly: `curl http://localhost:8080/health`

