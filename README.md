# CRM API

A small web API, built in n8n, that lets a sales dashboard list leads, open one lead and update its status. In the live system, a Lovable dashboard uses an API like this one.

**Recording of the live workflows (57 seconds):** https://drive.google.com/file/d/1QkWl4fH8sqKmU0Cq-NaUB4GLeeg2d5Y2/view

## How it works

```mermaid
flowchart LR
    A[Dashboard request] --> B[Check the access key]
    B -->|wrong key| C[401 error]
    B -->|right key| D{Action}
    D --> E[list]
    D --> F[get]
    D --> G[update]
    D -->|anything else| H[400 error]
```

The workflow stores only a hash of the access key, never the key itself. A status is saved only if it is on the allowed list.

## Results

The live system was built at Neovra AI for a property agency in Pune. It was set up as separate n8n workflows from 8 December 2026. On 16 December the n8n dashboard showed **1,338 production runs with no failures**, 2.15 seconds on average, across the whole workspace. The CRM dashboard showed **36 leads scored** and 2 site visits.

The demo passed seven web requests in a local n8n:

| Request | Response |
| --- | --- |
| List leads | 200, two leads |
| Update a status | 200, saved |
| Get the same lead again | 200, new status shown |
| Get an unknown lead | 404 |
| Update to a status that is not allowed | 400 |
| Wrong key | 401 |
| Unknown action | 400 |

## Code

| File | What it does |
| --- | --- |
| [workflow.json](workflow.json) | The n8n workflow, ready to import |
| [crm_api.py](crm_api.py) | The same API as a small Python server |
| [test_crm_api.py](test_crm_api.py) | Tests |

```bash
python crm_api.py
python -m unittest
```

## Try it

1. In n8n, choose **Import from file** and select `workflow.json`.
2. Activate the workflow.
3. Send a request, using your own n8n address:

```bash
curl -X POST http://localhost:5678/webhook/crm-demo \
  -H "Content-Type: application/json" \
  -d '{"key": "demo-key", "action": "list"}'
```

**Change the demo key before real use.** Anyone can read it here.

## My role

I co-founded Neovra AI and work on n8n workflows, API connections, output testing and client scoping. The live system is team work.

## Limits

- The two leads are made up and kept in the workflow's own storage. A real system should use a sheet or database.
- One shared key gives full access. There are no separate users.
- This is a public rebuild with made-up data. The client's workflow and customer data stay private.
- The demo files were written with help from Claude and tested in n8n 1.123 in December 2026.
